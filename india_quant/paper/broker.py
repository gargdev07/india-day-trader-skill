"""The paper broker: orders, conservative fills, costs, margin, P&L and square-off on an event ledger.

PAPER ONLY. This module has no network code and no live broker integration, and refuses to start
unless india_quant.safety says live trading is off. An order can reach nothing outside this process.

How state works: every change is an event written to the ledger first and then applied by
State.apply. State is never edited any other way, so opening a ledger replays to exactly the same
cash, positions and orders. Quotes are not part of that state: after a restart there are no marks,
equity is unknown, and new risk is rejected until fresh quotes arrive.

Failure stance:
  - ledger write fails: the broker halts until restarted; nothing further is accepted or filled.
  - quote malformed, duplicate, out of order, from the future or too old: no mark, no fill.
  - no liquidity information: nothing fills. No fresh quote: nothing fills, a square-off included.
  - an input the risk engine needs is unknown: the order is rejected.
"""

import datetime as _dt
import sqlite3
from dataclasses import dataclass, field
from typing import List

from .. import calendar as cal
from .. import config, costs, safety
from ..options import greeks as G
from ..risk import engine as RE
from . import matching as M
from .ledger import Ledger
from .models import ORDER_TYPES, PRODUCTS, SIDES, Instrument, InvalidContract, OrderRequest, Quote

WORKING = ("OPEN", "PARTIAL")
MANUAL = "manual"


class LedgerUnavailable(RuntimeError):
    pass


@dataclass
class Result:
    status: str                    # ACCEPTED, REJECTED or DUPLICATE
    client_order_id: str
    reasons: List[str] = field(default_factory=list)


def _segment(instrument, product):
    if instrument.kind == "cash":
        return "cash_delivery" if product == "CNC" else "cash_intraday"
    return instrument.kind


def _ts(x):
    return _dt.datetime.fromisoformat(x)


class State:
    """Everything that follows from the ledger. apply() is the only writer."""

    def __init__(self):
        self.capital = None
        self.cash = 0.0
        self.instruments = {}
        self.orders = {}
        self.rejected = {}
        self.positions = {}
        self.kill_reason = None
        self.suspended = {}
        self.day_net = {}          # date -> realized P&L net of costs
        self.peak = None
        self.total_costs = 0.0
        self.total_realized = 0.0
        self.streak = 0            # losing round trips in a row, all strategies
        self.streaks = {}          # per strategy
        self.closed = []
        self.squared = set()
        self.closed_days = set()
        self.closing_equity = {}
        self.cash_share_actions = set()

    def apply(self, e):
        k, p = e["kind"], e["payload"]
        fn = getattr(self, "_on_" + k, None)
        if fn:
            fn(p, e["at"])

    def _on_capital_set(self, p, at):
        self.capital = p["amount"]
        self.cash = p["amount"]
        self.peak = p["amount"]

    def _on_order_accepted(self, p, at):
        inst = Instrument.from_dict(p["instrument"])
        self.instruments[inst.id] = inst
        self.orders[p["client_order_id"]] = dict(
            p, instrument=inst, filled=0, value=0.0, costs=0.0, status="OPEN", triggered=False, rested=False,
            active_from=_ts(p["active_from"]))

    def _on_order_rejected(self, p, at):
        self.rejected[p["client_order_id"]] = p["reasons"]
        o = self.orders.get(p["client_order_id"])
        if o:
            o["status"] = "REJECTED"

    def _on_order_modified(self, p, at):
        o = self.orders[p["client_order_id"]]
        o.update(qty=p["qty"], price=p["price"], trigger=p["trigger"], active_from=_ts(p["active_from"]), rested=False,
                 triggered=False, notional=p["notional"], order_risk=p["order_risk"], cash_needed=p["cash_needed"])

    def _on_order_cancelled(self, p, at):
        self.orders[p["client_order_id"]]["status"] = "CANCELLED"

    def _on_order_expired(self, p, at):
        self.orders[p["client_order_id"]]["status"] = "EXPIRED"

    def _on_order_triggered(self, p, at):
        self.orders[p["client_order_id"]]["triggered"] = True

    def _on_order_rested(self, p, at):
        self.orders[p["client_order_id"]]["rested"] = True

    def _book(self, inst, signed, px, strategy, stop, cost, day):
        """Apply a position change at px. Cash follows the premium for cash and options, the realized P&L
        for futures (margin is blocked, not paid)."""
        pos = self.positions.setdefault(inst.id, {"instrument": inst, "qty": 0, "avg": 0.0, "stop": None, "strategy": None,
                                                  "rt_net": 0.0, "product": None})
        q, avg = pos["qty"], pos["avg"]
        realized = 0.0
        if q and (q > 0) != (signed > 0):
            closing = min(abs(q), abs(signed))
            realized = (px - avg) * closing * (1 if q > 0 else -1)
        new = q + signed
        if new == 0:
            pos["avg"] = 0.0
        elif q == 0 or (q > 0) != (new > 0):            # opened, or flipped through zero
            pos["avg"] = px
            pos["stop"] = stop
            pos["strategy"] = strategy
        elif (q > 0) == (signed > 0):                   # added
            pos["avg"] = (avg * abs(q) + px * abs(signed)) / abs(new)
            pos["stop"] = stop if stop is not None else pos["stop"]
        pos["qty"] = new
        if inst.kind == "futures":
            self.cash += realized
        else:
            self.cash -= signed * px
        self.cash -= cost
        self.total_costs += cost
        self.total_realized += realized
        pos["rt_net"] += realized - cost
        self.day_net[day] = self.day_net.get(day, 0.0) + realized - cost
        if new == 0 and q != 0:
            net = pos["rt_net"]
            pos["rt_net"] = 0.0
            who = pos["strategy"] or strategy
            self.closed.append({"instrument": inst.id, "strategy": who, "net": round(net, 2), "day": day})
            if net < 0:
                self.streak += 1
                self.streaks[who] = self.streaks.get(who, 0) + 1
            else:
                self.streak = 0
                self.streaks[who] = 0

    def _on_fill(self, p, at):
        o = self.orders[p["client_order_id"]]
        o["filled"] += p["qty"]
        o["value"] += p["qty"] * p["price"]
        o["costs"] += p["costs"]
        o["status"] = "FILLED" if o["filled"] >= o["qty"] else "PARTIAL"
        signed = p["qty"] if o["side"] == "BUY" else -p["qty"]
        if p.get("stop_loss") is not None:              # the protective level decided at the fill (daily-bar entries)
            o["stop_loss"] = p["stop_loss"]
        self._book(o["instrument"], signed, p["price"], o["strategy"], o.get("stop_loss"), p["costs"], at[:10])
        self.positions[o["instrument"].id]["product"] = o["product"]

    def _on_cash_share_adjustment(self, p, at):
        pos = self.positions[p["symbol"]]
        old_qty = pos["qty"]
        pos["qty"] += p["additional_qty"]
        pos["avg"] *= old_qty / pos["qty"]
        pos["bonus_pending"] = p["additional_qty"] if p["action"].get("kind") == "bonus" else 0
        pos["bonus_tradable_from"] = p["action"]["tradable_from"]
        self.cash_share_actions.add((p["symbol"], p["action"]["ex_date"]))

    def _on_settlement(self, p, at):
        pos = self.positions[p["instrument_id"]]
        self._book(pos["instrument"], -pos["qty"], p["price"], pos["strategy"], None, 0.0, at[:10])

    def _on_kill_engaged(self, p, at):
        self.kill_reason = p["reason"]

    def _on_kill_reset(self, p, at):
        self.kill_reason = None

    def _on_strategy_suspended(self, p, at):
        self.suspended[p["strategy"]] = p["reason"]

    def _on_strategy_resumed(self, p, at):
        self.suspended.pop(p["strategy"], None)
        self.streaks[p["strategy"]] = 0

    def _on_streak_reset(self, p, at):
        self.streak = 0

    def _on_squared_off(self, p, at):
        self.squared.add(p["date"])

    def _on_eod_snapshot(self, p, at):
        self.closed_days.add(p["date"])
        self.closing_equity[p["date"]] = p.get("equity")
        if p.get("equity") is not None:
            self.peak = max(self.peak or p["equity"], p["equity"])

    def _on_equity_peak(self, p, at):
        self.peak = max(self.peak or p["equity"], p["equity"])

    def open_positions(self):
        return {k: v for k, v in self.positions.items() if v["qty"]}


class PaperBroker:
    def __init__(self, db_path, limits=None, execution=None, strategy_status=None, session_provider=cal.session):
        """strategy_status(id) -> lifecycle status; defaults to the strategy registry."""
        safety.assert_paper(True)
        if safety.LIVE_TRADING_ENABLED:
            raise safety.LiveTradingDisabled("the paper broker does not run beside live trading")
        self.limits = limits or RE.load_limits()
        self.exec = execution or config.load("paper/execution.json")
        self.status_fn = strategy_status or self._registry_status
        self.session_provider = session_provider
        self.ledger = Ledger(db_path)
        self.state = State()
        for e in self.ledger.events():
            self.state.apply(e)
        self.quotes = {}
        self.last_quote_at = None
        self.halted = None
        self._replacing = ()           # exit_problems only: working orders counted as already cancelled
        self.ignored_quotes = {"duplicate": 0, "out_of_order": 0, "invalid": 0, "future": 0, "too_old": 0}

    @staticmethod
    def _registry_status(sid):
        from ..strategy import registry
        return registry.execution_status(sid)

    # ---------------------------------------------------------------- ledger

    def _emit(self, now, kind, **payload):
        if self.halted:
            raise LedgerUnavailable(self.halted)
        try:
            e = self.ledger.append(cal.to_ist(now).isoformat(), kind, payload)
        except sqlite3.Error as err:
            self.halted = "the ledger cannot be written: %s" % err
            raise LedgerUnavailable(self.halted) from err
        self.state.apply(e)
        return e

    def record(self, now, kind, **payload):
        """An engine record (india_quant.engine) on this ledger, so engine and broker state replay from one chain. Only
        kinds starting with "engine_" are accepted, and the broker's state ignores them. -> the event; raises LedgerUnavailable."""
        if not kind.startswith("engine_"):
            raise ValueError("only engine_ records can be written through record(): %r" % (kind,))
        return self._emit(now, kind, **payload)

    def set_capital(self, amount, now):
        if self.state.capital is not None:
            raise ValueError("capital is already on record: start a new ledger for a new account")
        if amount <= 0:
            raise ValueError("capital must be positive")
        self._emit(now, "capital_set", amount=float(amount))

    # ---------------------------------------------------------------- valuation

    def mark(self, instrument_id):
        q = self.quotes.get(instrument_id)
        return q.last if q else None

    def equity(self, now=None):
        """Cash plus open positions at fresh marks. None when any open position has no usable mark."""
        s = self.state
        if s.capital is None:
            return None
        eq = s.cash
        for iid, pos in s.open_positions().items():
            q = self.quotes.get(iid)
            if q is None:
                return None
            if now is not None and (now - q.ts).total_seconds() > self.limits["max_feed_silence_seconds"]:
                return None
            eq += pos["qty"] * (q.last - pos["avg"]) if pos["instrument"].kind == "futures" else pos["qty"] * q.last
        return eq

    def unrealized(self):
        out = 0.0
        for iid, pos in self.state.open_positions().items():
            m = self.mark(iid)
            if m is None:
                return None
            out += pos["qty"] * (m - pos["avg"])
        return out

    def _loss_since(self, day, now):
        """Loss since the cutoff. Portfolio books measure it from the preceding closing NAV."""
        if self.limits.get("session_equity_loss"):
            equity = self.equity(now)
            closes = self.state.closing_equity
            preceding = max((d for d in closes if d < day.isoformat()), default=None)
            baseline = closes[preceding] if preceding else self.state.capital
            return None if equity is None or baseline is None else max(0.0, baseline - equity)
        u = self.unrealized()
        if u is None:
            return None
        net = sum(v for d, v in self.state.day_net.items() if d >= day.isoformat())
        return max(0.0, -(net + min(u, 0.0)))

    def _margin_of(self, inst, qty, mark, covered_width=None):
        """Cash blocked for a position of signed qty. Long cash and long options are paid for: nothing."""
        m = self.exec["margin_pct"]
        if inst.kind == "futures":
            return abs(qty) * mark * m["futures"] / 100.0
        if qty >= 0:
            return 0.0
        if inst.kind == "cash":                          # the sale proceeds sit in cash: block them too
            return abs(qty) * mark * (1 + m["cash_short"] / 100.0)
        if covered_width is not None:
            return abs(qty) * (mark + covered_width)
        return abs(qty) * (mark + (self._underlying(inst) or mark) * m["options_short_naked"] / 100.0)

    def _underlying(self, inst):
        q = self.quotes.get(inst.id)
        return q.underlying if q else None

    def _cover(self, inst, qty_short, exclude=None):
        """The strike width covering a short option by a long option of the same underlying, type and
        expiry, or None. A long must already be held: buy the wing first."""
        best = None
        for iid, pos in self.state.open_positions().items():
            i = pos["instrument"]
            if (i.kind == "options" and i.symbol == inst.symbol and i.expiry == inst.expiry and
                    i.option_type == inst.option_type and pos["qty"] >= qty_short and iid != exclude):
                w = abs(i.strike - inst.strike)
                best = w if best is None else min(best, w)
        return best

    def blocked(self):
        total = 0.0
        for iid, pos in self.state.open_positions().items():
            m = self.mark(iid)
            if m is None:
                m = pos["avg"]
            inst = pos["instrument"]
            w = self._cover(inst, -pos["qty"], iid) if inst.kind == "options" and pos["qty"] < 0 else None
            total += self._margin_of(inst, pos["qty"], m, w)
        return total

    def _working_entries(self, exclude=None):
        return [o for c, o in self.state.orders.items() if o["status"] in WORKING and not o.get("reducing") and c != exclude]

    def _reserved(self):
        return sum(o.get("cash_needed", 0.0) * (o["qty"] - o["filled"]) / o["qty"] for o in self._working_entries())

    def available(self):
        return self.state.cash - self.blocked() - self._reserved()

    # ---------------------------------------------------------------- risk view

    def limits_for(self, strategy):
        """The limits one order is checked against: the account-wide ones plus its strategy's SLEEVE (india_quant.limits).
        A sleeve without stop-based caps (no open-risk cap) has no correlated-group risk cap either; its sector cap holds."""
        from .. import limits as L
        if not self.limits.get("active_sleeves") or "limits" not in self.limits:   # one pool, as before sleeves
            return self.limits
        s, lim, _ = L.broker_limits(self.limits, strategy)
        lim["sleeve_drawdown_pause_pct"] = s["drawdown_pause_pct"]
        if s["max_open_risk_pct"] is None:
            lim["max_group_risk_pct"] = None
        return lim

    def _sleeve_of(self, strategy):
        from .. import limits as L
        if not self.limits.get("active_sleeves") or "limits" not in self.limits:
            return None
        return L.sleeve_of(strategy, self.limits["limits"])

    def _sleeve_drawdown(self, name, share, now):
        """A sleeve's fall from the peak of its realized equity (its closed round trips, in order) to its equity now
        (realized plus the unrealized P&L of its open positions). None when an open position has no mark."""
        s = self.state
        base = s.capital * share
        eq, peak = base, base
        for c in s.closed:
            if self._sleeve_of(c["strategy"]) == name:
                eq += c["net"]
                peak = max(peak, eq)
        for iid, pos in s.open_positions().items():
            if self._sleeve_of(pos["strategy"]) != name:
                continue
            m = self.mark(iid)
            if m is None:
                return None
            eq += pos["qty"] * (m - pos["avg"]) + pos.get("rt_net", 0.0)
        return max(0.0, peak - eq)

    def _position_risk(self, pos, price=None):
        inst, q = pos["instrument"], pos["qty"]
        m = price if price is not None else (self.mark(inst.id) or pos["avg"])
        if inst.kind == "options" and q > 0:
            if pos["stop"] is not None:
                return abs(q) * min(max(m - pos["stop"], 0.0), m)
            return abs(q) * m
        if inst.kind == "options":
            w = self._cover(inst, -q, inst.id)
            return abs(q) * (w if w is not None else m * 10)
        if pos["stop"] is None:
            return abs(q) * m
        return abs(q) * abs(m - pos["stop"])

    def _delta_vega(self, inst, qty, q, now):
        """(rupee delta, rupee vega per vol point) of qty units, or (None, None) when it cannot be computed."""
        if q is None:
            return None, None
        if inst.kind != "options":
            return qty * q.last, 0.0
        if not q.underlying or q.underlying <= 0:
            return None, None
        close = _dt.datetime.combine(inst.expiry, _dt.time(15, 30), cal.ist())
        t = (close - now).total_seconds() / (365.0 * 86400)
        vol = G.implied_vol(inst.option_type, q.underlying, inst.strike, t, q.last)
        if vol is None:
            return None, None
        g = G.greeks(inst.option_type, q.underlying, inst.strike, t, vol)
        return qty * g["delta"] * q.underlying, qty * g["vega"]

    def _pending(self, instrument_id, side, exclude=None):
        """Unfilled units of working orders on one side of an instrument."""
        return sum(o["qty"] - o["filled"] for c, o in self.state.orders.items()
                   if o["status"] in WORKING and o["instrument"].id == instrument_id and o["side"] == side
                   and c != exclude and c not in self._replacing)

    def _reducing(self, req):
        pos = self.state.positions.get(req.instrument.id)
        if not pos or not pos["qty"]:
            return False
        if (pos["qty"] > 0) == (req.side == "BUY"):
            return False
        return req.qty + self._pending(req.instrument.id, req.side) <= abs(pos["qty"])

    def _strands_a_short(self, req):
        """Selling a long option that is the only cover of a short one: the shorts it covers would become naked.
        That adds risk, whatever the position's own quantity says, so it is not treated as getting out."""
        inst = req.instrument
        pos = self.state.positions.get(inst.id)
        if inst.kind != "options" or req.side != "SELL" or not pos or pos["qty"] <= 0:
            return None
        left = {iid: p["qty"] for iid, p in self.state.open_positions().items()}
        left[inst.id] -= req.qty
        for iid, p in self.state.open_positions().items():
            i = p["instrument"]
            if (p["qty"] < 0 and i.kind == "options" and i.symbol == inst.symbol and i.expiry == inst.expiry and
                    i.option_type == inst.option_type):
                longs = sum(q for j, q in left.items() if q > 0 and self.state.positions[j]["instrument"].kind == "options"
                            and self.state.positions[j]["instrument"].symbol == inst.symbol
                            and self.state.positions[j]["instrument"].expiry == inst.expiry
                            and self.state.positions[j]["instrument"].option_type == inst.option_type)
                if longs < -p["qty"]:
                    return iid
        return None

    def _view(self, req, now, exclude=None):
        """exclude: a working order being modified, whose old self must not count against its new self."""
        s, inst = self.state, req.instrument
        reducing = self._reducing(req)
        q = self.quotes.get(inst.id)
        v = RE.View(capital=s.capital, reducing=reducing, kill_engaged=s.kill_reason is not None, kind=inst.kind,
                    sector=inst.sector, consecutive_losses=s.streak)
        sleeve = self._sleeve_of(req.strategy)
        if sleeve is not None and s.capital is not None:
            from .. import limits as L
            share = L.active_share(self.limits["limits"], sleeve, self.limits["active_sleeves"])
            v.sleeve, v.sleeve_capital = sleeve, s.capital * share
            v.sleeve_drawdown = self._sleeve_drawdown(sleeve, share, now)
        status = None if req.strategy == MANUAL else self.status_fn(req.strategy)
        v.strategy_allowed = req.strategy == MANUAL or status in self.limits["allowed_strategy_statuses"]
        v.strategy_suspended = req.strategy in s.suspended
        v.equity = self.equity(now)
        if v.equity is None:
            v.extras["equity"] = "an open position has no fresh quote"
        v.available = self.available() if s.capital is not None else None
        v.feed_silence = (now - self.last_quote_at).total_seconds() if self.last_quote_at else None
        if v.feed_silence is None:
            v.extras["feed_silence"] = "no quote received since start"
        if q is None:
            v.extras["quote_age"] = v.extras["price"] = "no quote for %s" % inst.id
            return v
        v.quote_age = (now - q.ts).total_seconds()
        bid, ask, _ = M.book(inst, q, self.exec)
        if req.order_type == "LIMIT":
            price = req.price
        elif req.order_type == "STOP":
            price = req.trigger
        else:
            price = ask if req.side == "BUY" else bid
        v.price = price
        v.notional = price * req.qty
        seg = _segment(inst, req.product)
        side = req.side.lower()
        try:
            cost = costs.order_costs(seg, cal.to_ist(now).date(), side, v.notional).total
        except costs.CostError as err:
            v.extras["cash_needed"] = v.extras["order_risk"] = str(err)
            return v
        # what this order risks and what it needs in cash
        cover = None
        short_opt = inst.kind == "options" and req.side == "SELL"
        if short_opt:
            cover = self._cover(inst, req.qty)
            v.naked_short_option = cover is None
        signed = req.qty if req.side == "BUY" else -req.qty
        if inst.kind == "options" and req.side == "BUY":
            v.order_risk = (req.qty * min(price, abs(price - req.stop_loss)) if req.stop_loss is not None
                            else v.notional) + 2 * cost
        elif short_opt:
            v.order_risk = (req.qty * cover + 2 * cost) if cover is not None else None
            if cover is None:
                v.extras["order_risk"] = "a naked short option has no limit to its loss"
        elif (req.stop_loss is None and inst.kind == "cash" and req.product == "CNC"
              and req.side == "BUY" and sleeve is not None
              and self.limits["limits"]["sleeves"][sleeve]["sizing"] == "equal_weight"):
            # Fully funded portfolio positions can lose their entire value.
            v.order_risk = v.notional + 2 * cost
        elif req.stop_loss is None:
            v.extras["order_risk"] = "an entry needs a stop_loss so its risk can be measured"
        elif (req.side == "BUY") != (req.stop_loss < price):
            v.extras["order_risk"] = "stop_loss %s is on the wrong side of %s" % (req.stop_loss, price)
        else:
            v.order_risk = req.qty * abs(price - req.stop_loss) + 2 * cost
        if inst.kind == "cash" and req.side == "BUY":
            v.cash_needed = v.notional + cost
        elif inst.kind == "options" and req.side == "BUY":
            v.cash_needed = v.notional + cost
        else:
            v.cash_needed = self._margin_of(inst, signed, price, cover) + cost
        # liquidity
        base = q.volume if q.volume is not None else (q.ask_size if req.side == "BUY" else q.bid_size)
        if base:
            v.participation = 100.0 * req.qty / base
        else:
            v.extras["participation"] = "no volume or book size in the quote"
        # losses so far
        d = cal.to_ist(now).date()
        v.day_loss = self._loss_since(d, now)
        v.week_loss = self._loss_since(d - _dt.timedelta(days=d.weekday()), now)
        v.drawdown = None if v.equity is None else max(0.0, (s.peak or s.capital) - v.equity)
        # the portfolio after this order: open positions plus working entries plus this one
        # each sleeve has its own limits: only this order's sleeve counts here (cash, losses, drawdown: the account's)
        def mine(strategy):
            return v.sleeve is None or self._sleeve_of(strategy) == v.sleeve
        rows = []
        for iid, pos in s.open_positions().items():
            m = self.mark(iid)
            if m is None:
                return v
            if not mine(pos["strategy"]):
                continue
            rows.append({"inst": pos["instrument"], "qty": pos["qty"], "value": abs(pos["qty"]) * m,
                         "risk": self._position_risk(pos)})
        for o in self._working_entries(exclude):
            if not mine(o["strategy"]):
                continue
            left = o["qty"] - o["filled"]
            rows.append({"inst": o["instrument"], "qty": left if o["side"] == "BUY" else -left,
                         "value": o.get("notional", 0.0) * left / o["qty"],
                         "risk": o.get("order_risk", 0.0) * left / o["qty"]})
        rows.append({"inst": inst, "qty": signed, "value": v.notional, "risk": v.order_risk or 0.0})
        held = {iid for iid, p in s.open_positions().items() if mine(p["strategy"])}
        v.positions_after = len(held | {o["instrument"].id for o in self._working_entries(exclude) if mine(o["strategy"])}
                                | {inst.id})
        v.gross_after = sum(r["value"] for r in rows)
        v.open_risk_after = sum(r["risk"] for r in rows)
        if inst.sector:
            same = [r for r in rows if r["inst"].sector == inst.sector]
            v.group_risk_after = sum(r["risk"] for r in same)
            v.sector_after = sum(r["value"] for r in same)
        else:
            v.extras["sector_after"] = v.extras["group_risk_after"] = "the instrument has no sector"
        v.futures_after = sum(r["value"] for r in rows if r["inst"].kind == "futures")
        delta, vega = 0.0, 0.0
        for r in rows:
            d_, v_ = self._delta_vega(r["inst"], r["qty"], self.quotes.get(r["inst"].id), now)
            if d_ is None:
                delta = vega = None
                v.extras["delta_after"] = v.extras["vega_after"] = "no underlying or implied volatility for %s" % r["inst"].id
                break
            delta += d_
            vega += v_
        v.delta_after, v.vega_after = delta, vega
        return v

    # ---------------------------------------------------------------- orders

    def sellable_cash(self, symbol, day):
        pos = self.state.positions.get(symbol)
        if not pos:
            return 0
        pending = pos.get("bonus_pending", 0) if day.isoformat() < pos.get("bonus_tradable_from", "") else 0
        return max(0, pos["qty"] - pending)

    def record_cash_share_adjustment(self, symbol, additional_qty, action, now):
        key = symbol, action["ex_date"]
        if key in self.state.cash_share_actions:
            return
        position = self.state.open_positions().get(symbol)
        if (cal.to_ist(now).date().isoformat() != action["ex_date"] or not position
                or position["product"] != "CNC" or position["stop"] is not None
                or position["qty"] <= 0 or additional_qty <= 0
                or self.sellable_cash(symbol, cal.to_ist(now).date()) != position["qty"]
                or any(o["instrument"].id == symbol and o["status"] in WORKING for o in self.state.orders.values())):
            raise ValueError("share adjustment requires a reconciled long, no protective stop and no working orders")
        self._emit(now, "cash_share_adjustment", symbol=symbol, additional_qty=additional_qty, action=action)
        self.quotes.pop(symbol, None)

    def _static_problems(self, req, now):
        out = []
        inst = req.instrument
        d = cal.to_ist(now).date()
        try:
            inst.validate(d)
        except InvalidContract as err:
            return [str(err)]
        if req.side not in SIDES:
            out.append("side %r" % (req.side,))
        if req.order_type not in ORDER_TYPES:
            out.append("order type %r" % (req.order_type,))
        if req.product not in PRODUCTS:
            out.append("product %r" % (req.product,))
        if inst.kind == "cash" and req.product == "NRML":
            out.append("NRML is for derivatives")
        if inst.kind != "cash" and req.product == "CNC":
            out.append("CNC is for cash stocks")
        if not isinstance(req.qty, int) or req.qty <= 0:
            out.append("quantity %r" % (req.qty,))
        elif req.qty % inst.lot:
            out.append("quantity %d is not a multiple of the lot %d" % (req.qty, inst.lot))
        if req.order_type == "LIMIT" and (not req.price or req.price <= 0):
            out.append("a limit order needs a price")
        if req.order_type == "STOP" and (not req.trigger or req.trigger <= 0):
            out.append("a stop order needs a trigger")
        for name, px in (("price", req.price), ("trigger", req.trigger)):
            if px and req.order_type in ("LIMIT", "STOP") and not M.on_tick(px, M.tick_of(inst, px, self.exec)):
                out.append("%s %s is not on the tick" % (name, px))
        stranded = self._strands_a_short(req)
        if stranded:
            out.append("closing this long would leave the short %s naked: close the short first" % stranded)
        if req.product == "CNC" and req.side == "SELL":
            pos = self.state.positions.get(inst.id)
            working = self._pending(inst.id, "SELL")
            if not pos or pos["qty"] < req.qty:
                out.append("CNC cannot sell what is not held")
            elif pos["qty"] < req.qty + working:        # with the sells already working this would sell more than is held
                out.append("CNC: %d already working to sell, %d more would exceed the %d held" % (working, req.qty, pos["qty"]))
            elif req.qty + working > self.sellable_cash(inst.id, d):
                out.append("CNC: bonus shares are not yet available to sell")
        try:
            sess = self.session_provider(d, "cash" if inst.kind == "cash" else "fo")
        except cal.CalendarError as err:
            # No holiday list for this date. It is never assumed to be a session, so new risk is refused; an order that
            # only gets out of a held position is not made impossible by an incomplete static calendar.
            if not self._reducing(req):
                return out + [str(err)]
            return out
        if sess is None:
            out.append("NSE is closed on %s" % d)
        elif sess.open is None:                         # a special session whose hours are not verified
            if not self._reducing(req):
                out.append("special session on %s (%s): its hours are not verified, so no new risk" % (d, sess.special))
        elif not sess.open <= cal.to_ist(now) < sess.close:
            out.append("outside the session")
        elif req.product == "MIS" and not self._reducing(req):
            hh, mm = map(int, self.exec["squareoff"].split(":"))
            if cal.to_ist(now).time() >= _dt.time(hh, mm):
                pos = self.state.positions.get(inst.id)
                if pos and pos["qty"] and (pos["qty"] > 0) != (req.side == "BUY"):
                    out.append("the position is already being closed by the %s square-off (%d pending)" % (
                        self.exec["squareoff"], self._pending(inst.id, req.side)))
                else:
                    out.append("no new intraday entries after the %s square-off" % self.exec["squareoff"])
        q = self.quotes.get(inst.id)
        if q and req.order_type == "LIMIT" and req.price:
            if q.upper_band is not None and req.price > q.upper_band:
                out.append("limit above the upper price band")
            if q.lower_band is not None and req.price < q.lower_band:
                out.append("limit below the lower price band")
        return out

    def submit(self, req: OrderRequest, now) -> Result:
        """Validate, risk-check and record an order. Fills come only from later quotes."""
        coid = req.client_order_id
        if not coid:
            return Result("REJECTED", coid, ["no client_order_id"])
        s = self.state
        try:
            if coid in s.orders or coid in s.rejected:
                self._emit(now, "risk_event", event="duplicate_order", client_order_id=coid)
                return Result("DUPLICATE", coid, ["this client_order_id was already used: nothing was done"])
            reasons = self._static_problems(req, now)
            if s.capital is None:
                reasons.append("no capital on record")
            v = None
            if not reasons:
                v = self._view(req, now)
                reasons = RE.check(v, self.limits_for(req.strategy))
            if reasons:
                self._emit(now, "order_rejected", client_order_id=coid, reasons=reasons, side=req.side, qty=req.qty,
                           instrument=req.instrument.id if isinstance(req.instrument, Instrument) else str(req.instrument),
                           strategy=req.strategy)
                return Result("REJECTED", coid, reasons)
            extra = {}
            if req.order_type == "MARKET" and not v.reducing and req.strategy and req.strategy != "manual":
                # SEBI's algo rules: an algo MARKET entry is a LIMIT at the last price plus the broker's band (fix plan
                # B6); a market that has run past it leaves the order resting, never filled at any price
                from .. import protection as PR
                lim = PR.limit(req.instrument.kind, req.side, self.mark(req.instrument.id), self.exec)
                if lim is not None:
                    extra["protection_limit"] = round(lim, 4)
            self._emit(now, "order_accepted", client_order_id=coid, instrument=req.instrument.to_dict(), side=req.side,
                       qty=req.qty, order_type=req.order_type, product=req.product, price=req.price, trigger=req.trigger,
                       stop_loss=req.stop_loss, strategy=req.strategy, reason=req.reason, reducing=v.reducing,
                       notional=v.notional or 0.0, order_risk=v.order_risk or 0.0,
                       cash_needed=0.0 if v.reducing else (v.cash_needed or 0.0),
                       active_from=M.eligible_from(now, self.exec).isoformat(), **extra)
            return Result("ACCEPTED", coid)
        except LedgerUnavailable as err:
            return Result("REJECTED", coid, [str(err)])

    def exit_problems(self, req, now, replacing=()):
        """Would this order, which must only reduce a held position, be accepted once the working orders in `replacing`
        (the protective stop it takes the place of) are cancelled? -> reasons, empty when it would. Writes nothing: the
        exit manager asks BEFORE it touches the stop, so a refused exit leaves the stop resting."""
        if self.halted:
            return [self.halted]
        if req.client_order_id in self.state.orders or req.client_order_id in self.state.rejected:
            return ["this client_order_id was already used"]
        self._replacing = tuple(replacing)
        try:
            out = self._static_problems(req, now)
            if not out and not self._reducing(req):
                out.append("not a reducing order: %d with %d already working against %d held" % (
                    req.qty, self._pending(req.instrument.id, req.side),
                    abs(self.state.positions.get(req.instrument.id, {}).get("qty", 0))))
            return out
        finally:
            self._replacing = ()

    def entry_fill_problems(self, coid, qty, price, stop_loss, now):
        """The portfolio limits for filling `qty` of a working entry at `price` with its protective stop at `stop_loss`:
        what submit checked at the signal's price, asked again at the price it really fills at. -> reasons. Writes nothing."""
        o = self.state.orders.get(coid)
        if o is None or o["status"] not in WORKING:
            return ["no working order %s" % coid]
        req = OrderRequest(coid, o["instrument"], o["side"], qty, "LIMIT", o["product"], price, None, stop_loss, o["strategy"])
        # size against liquidity was judged when the order was accepted; at the fill it is the bar's own budget (bars.py)
        return [r for r in RE.check(self._view(req, now, exclude=coid), self.limits_for(req.strategy)) if not r.startswith("order size against liquidity")]

    def mark_peak(self, now):
        """Record a new equity peak (the high-water mark drawdown is measured from) when every open position has a fresh
        mark and equity is above the last one. -> the event or None."""
        s = self.state
        eq = self.equity(now)
        if s.capital is None or eq is None or eq <= (s.peak or s.capital):
            return None
        return self._emit(now, "equity_peak", equity=round(eq, 2), previous=s.peak)

    def cancel(self, coid, now, reason="by request"):
        o = self.state.orders.get(coid)
        if not o or o["status"] not in WORKING:
            return False
        self._emit(now, "order_cancelled", client_order_id=coid, reason=reason)
        return True

    def modify(self, coid, now, qty=None, price=None, trigger=None):
        """Change a working order; it loses its place (the latency applies again). -> reasons, empty when done."""
        o = self.state.orders.get(coid)
        if not o or o["status"] not in WORKING:
            return ["no working order %s" % coid]
        new_qty = o["qty"] if qty is None else qty
        new_price, new_trigger = o["price"] if price is None else price, o["trigger"] if trigger is None else trigger
        inst = o["instrument"]
        if not isinstance(new_qty, int) or new_qty <= o["filled"] or new_qty % inst.lot:
            return ["quantity %r: at least what is filled (%d), in whole lots" % (new_qty, o["filled"])]
        for px in (new_price, new_trigger):
            if px and not M.on_tick(px, M.tick_of(inst, px, self.exec)):
                return ["%s is not on the tick" % px]
        if o["product"] == "CNC" and o["side"] == "SELL":
            held = self.state.positions.get(inst.id, {}).get("qty", 0)
            other = self._pending(inst.id, "SELL", exclude=coid)
            if new_qty - o["filled"] + other > held:
                return ["CNC: %d to sell with %d already working would exceed the %d held" % (new_qty - o["filled"], other, held)]
        notional, risk, needed = o.get("notional", 0.0), o.get("order_risk", 0.0), o.get("cash_needed", 0.0)
        if not o.get("reducing"):
            req = OrderRequest(coid, inst, o["side"], new_qty - o["filled"], o["order_type"], o["product"], new_price,
                               new_trigger, o.get("stop_loss"), o["strategy"])
            v = self._view(req, now, exclude=coid)
            if new_qty > o["qty"] or new_price != o["price"] or new_trigger != o["trigger"]:
                reasons = RE.check(v, self.limits_for(req.strategy))
                if reasons:
                    return reasons
            scale = new_qty / float(new_qty - o["filled"])      # stored for the whole order, as at acceptance
            notional, risk = (v.notional or 0.0) * scale, (v.order_risk or 0.0) * scale
            needed = (v.cash_needed or 0.0) * scale
        self._emit(now, "order_modified", client_order_id=coid, qty=new_qty, price=new_price, trigger=new_trigger,
                   notional=notional, order_risk=risk, cash_needed=needed,
                   active_from=M.eligible_from(now, self.exec).isoformat())
        return []

    def exchange_reject(self, coid, reason, now):
        """A rejection after acceptance (exchange or broker RMS): whatever was unfilled will not fill."""
        o = self.state.orders.get(coid)
        if not o or o["status"] not in WORKING:
            return False
        self._emit(now, "order_rejected", client_order_id=coid, reasons=[reason], stage="after acceptance",
                   side=o["side"], qty=o["qty"], instrument=o["instrument"].id, strategy=o["strategy"])
        return True

    # ---------------------------------------------------------------- market data

    def fill_at(self, coid, qty, price, now, note="", model="daily_bar", stop_loss=None, bar_event=None):
        """A fill decided by an execution model outside this broker's quote matching (india_quant.engine.ohlc, daily bars).
        Same bookkeeping as a matched fill: one fill event, the cost engine's charges, positions and cash from State.apply.
        -> the fill event. Raises ValueError for a fill the order cannot take."""
        o = self.state.orders.get(coid)
        if o is None or o["status"] not in WORKING:
            raise ValueError("no working order %s" % coid)
        left = o["qty"] - o["filled"]
        if not isinstance(qty, int) or qty <= 0 or qty > left or qty % o["instrument"].lot:
            raise ValueError("fill of %r for %s: %d left, lot %d" % (qty, coid, left, o["instrument"].lot))
        if not price or price <= 0:
            raise ValueError("fill price %r" % (price,))
        if o["product"] == "CNC" and o["side"] == "SELL" and qty > self.state.positions.get(o["instrument"].id, {}).get("qty", 0):
            raise ValueError("fill of %d for %s would sell more than the %d held" % (
                qty, coid, self.state.positions.get(o["instrument"].id, {}).get("qty", 0)))
        if o["order_type"] == "STOP" and not o.get("triggered"):
            self._emit(now, "order_triggered", client_order_id=coid, last=price)
        seg = _segment(o["instrument"], o["product"])
        value_after = o["value"] + qty * price
        cost = costs.order_costs(seg, cal.to_ist(now).date(), o["side"].lower(), value_after).total - o["costs"]
        extra = {}
        if stop_loss is not None:
            extra["stop_loss"] = stop_loss
        if bar_event is not None:
            extra["bar_event"] = bar_event              # the market event this fill belongs to (one liquidity budget per bar)
        e = self._emit(now, "fill", client_order_id=coid, qty=qty, price=price, costs=round(cost, 4), modelled_spread=True,
                       quote_ts=cal.to_ist(now).isoformat(), instrument=o["instrument"].id, side=o["side"], model=model, note=note,
                       **extra)
        self._after_fill(o, now)
        return e

    def on_quote(self, q: Quote, now=None, match=True):
        """One quote: validate it, mark to it, fill what it allows (match=False: mark only, for daily-bar execution, where
        the engine's model decides fills), run the automatic stops. -> fill events."""
        now = now or q.ts
        if self.halted:
            return []
        bad = q.problem()
        if bad:
            self.ignored_quotes["invalid"] += 1
            self._safe_emit(now, "data_quality", instrument=q.instrument_id, problem=bad)
            return []
        if q.ts > now:
            self.ignored_quotes["future"] += 1
            self._safe_emit(now, "data_quality", instrument=q.instrument_id, problem="quote from the future: %s" % q.ts)
            return []
        prev = self.quotes.get(q.instrument_id)
        if prev is not None:
            if q.ts == prev.ts:
                self.ignored_quotes["duplicate"] += 1
                return []
            if q.ts < prev.ts:
                self.ignored_quotes["out_of_order"] += 1
                return []
        if (now - q.ts).total_seconds() > self.limits["max_quote_age_seconds"]:
            self.ignored_quotes["too_old"] += 1
            self._safe_emit(now, "data_quality", instrument=q.instrument_id, problem="stale on arrival: %s" % q.ts)
            return []
        self.last_quote_at = now                 # only a usable quote shows that the feed is alive
        self.quotes[q.instrument_id] = q
        traded = None
        if prev is not None and prev.volume is not None and q.volume is not None:
            traded = max(q.volume - prev.volume, 0)
        fills = []
        try:
            self._squareoff_if_due(now)
            fills = self._match(q, now, traded) if match else []
            self._auto_stops(now)
        except LedgerUnavailable:
            return fills
        return fills

    def restore_quote(self, q: Quote, now=None):
        """A quote this broker already saw before a restart (its event is on the ledger, so it is not processed again):
        it only becomes the current quote again, as the restarted process's view. Nothing is matched, stopped, squared off
        or written. Quotes are not ledger records, so without this a restarted broker would know no price at all."""
        if q.problem():
            return False
        prev = self.quotes.get(q.instrument_id)
        if prev is not None and q.ts <= prev.ts:
            return False
        self.quotes[q.instrument_id] = q
        t = now or q.ts
        if self.last_quote_at is None or t > self.last_quote_at:
            self.last_quote_at = t
        return True

    def _safe_emit(self, now, kind, **payload):
        try:
            self._emit(now, kind, **payload)
        except LedgerUnavailable:
            pass

    def on_time(self, now):
        """A clock tick with no quote: square-off timing and the outage check still run."""
        try:
            self._squareoff_if_due(now)
        except LedgerUnavailable:
            pass

    def _in_session(self, inst, now):
        try:
            sess = self.session_provider(cal.to_ist(now).date(), "cash" if inst.kind == "cash" else "fo")
        except cal.CalendarError:
            return False
        return bool(sess) and sess.open is not None and sess.open <= cal.to_ist(now) < sess.close

    def _match(self, q, now, traded=None):
        fills = []
        for coid, o in list(self.state.orders.items()):
            if o["status"] not in WORKING or o["instrument"].id != q.instrument_id:
                continue
            if not self._in_session(o["instrument"], now):
                continue
            r = M.match(o, q, self.exec, now, traded)
            if r["triggered"]:
                self._emit(now, "order_triggered", client_order_id=coid, last=q.last)
            if r["qty"] <= 0:
                if (o["order_type"] == "LIMIT" or o.get("protection_limit")) and not o["rested"]                         and r["note"] == "limit not traded through":
                    self._emit(now, "order_rested", client_order_id=coid)
                continue
            seg = _segment(o["instrument"], o["product"])
            d = cal.to_ist(now).date()
            value_after = o["value"] + r["qty"] * r["price"]
            # brokerage is per executed order: charge the order's cost so far, less what it has paid
            cost = costs.order_costs(seg, d, o["side"].lower(), value_after).total - o["costs"]
            fills.append(self._emit(now, "fill", client_order_id=coid, qty=r["qty"], price=r["price"],
                                    costs=round(cost, 4), modelled_spread=r["modelled_spread"], quote_ts=q.ts.isoformat(),
                                    instrument=o["instrument"].id, side=o["side"]))
            self._after_fill(o, now)
        return fills

    def _after_fill(self, o, now):
        lim, s = self.limits, self.state
        who = o["strategy"]
        if (who != MANUAL and who not in s.suspended and
                s.streaks.get(who, 0) >= lim["strategy_max_consecutive_losses"]):
            self._emit(now, "strategy_suspended", strategy=who, reason="%d losses in a row" % s.streaks[who])

    def _auto_stops(self, now):
        s, lim = self.state, self.limits
        if s.kill_reason or s.capital is None:
            return
        eq = self.equity(now)
        if eq is None:
            return
        d = cal.to_ist(now).date()
        day = self._loss_since(d, now)
        dd = max(0.0, (s.peak or s.capital) - eq)
        if day is not None and 100 * day / s.capital >= lim["daily_loss_pct"]:
            self.kill("today's loss %.2f reached the limit %s%%" % (day, lim["daily_loss_pct"]), now)
        elif 100 * dd / s.capital >= lim["max_drawdown_pct"]:
            peak = s.peak or s.capital
            self.kill("drawdown %.2f from the equity peak %.2f (%.2f%% of the peak, %.2f%% of capital) reached the limit %s%% of capital"
                      % (dd, peak, 100 * dd / peak, 100 * dd / s.capital, lim["max_drawdown_pct"]), now)
        elif s.streak >= lim["max_consecutive_losses"]:
            self.kill("%d losses in a row reached the limit" % s.streak, now)

    # ---------------------------------------------------------------- end of day and expiry

    def _squareoff_if_due(self, now):
        t = cal.to_ist(now)
        d = t.date().isoformat()
        if d in self.state.squared or not self.state.capital:
            return
        hh, mm = map(int, self.exec["squareoff"].split(":"))
        if t.time() < _dt.time(hh, mm):
            return
        try:
            if not cal.is_trading_day(t.date()):
                return
        except cal.CalendarError:
            return
        for coid, o in list(self.state.orders.items()):
            if o["status"] in WORKING and o["product"] == "MIS":
                self._emit(now, "order_cancelled", client_order_id=coid, reason="intraday square-off")
        for iid, pos in list(self.state.open_positions().items()):
            if pos["product"] == "MIS":
                side = "SELL" if pos["qty"] > 0 else "BUY"
                self._emit(now, "order_accepted", client_order_id="SQ-%s-%s" % (d, iid), instrument=pos["instrument"].to_dict(),
                           side=side, qty=abs(pos["qty"]), order_type="MARKET", product="MIS", price=None, trigger=None,
                           stop_loss=None, strategy=pos["strategy"] or MANUAL, reason="intraday square-off", reducing=True,
                           notional=0.0, order_risk=0.0, cash_needed=0.0,
                           active_from=M.eligible_from(now, self.exec).isoformat())
        self._emit(now, "squared_off", date=d)

    def close_day(self, now, *, marks_complete=True):
        """After the close: working DAY orders expire and the day's numbers go on record. Safe to repeat."""
        d = cal.to_ist(now).date().isoformat()
        for coid, o in list(self.state.orders.items()):
            if o["status"] in WORKING:
                self._emit(now, "order_expired", client_order_id=coid)
        if d in self.state.closed_days:
            return None
        s = self.state
        stuck = [i for i, p in s.open_positions().items() if p["product"] == "MIS"]
        if stuck:
            self._emit(now, "system_error", error="intraday positions still open at the close: no fresh quote to "
                                                  "square them off", instruments=stuck)
        marks = {i: self.mark(i) for i in s.open_positions()}
        return self._emit(now, "eod_snapshot", date=d, equity=self.equity() if marks_complete else None,
                          cash=round(s.cash, 2), marks=marks,
                          realized_net_today=round(s.day_net.get(d, 0.0), 2), positions=len(marks),
                          total_costs=round(s.total_costs, 2))

    def settle_expiry(self, instrument_id, price, now):
        """A cash-settled derivative at its expiry: closed at the final price, no brokerage. (Exercise STT is not
        modelled: strategies here exit before expiry.)"""
        pos = self.state.positions.get(instrument_id)
        for coid, o in list(self.state.orders.items()):
            if o["status"] in WORKING and o["instrument"].id == instrument_id:
                self._emit(now, "order_expired", client_order_id=coid)
        if pos and pos["qty"]:
            self._emit(now, "settlement", instrument_id=instrument_id, price=float(price))

    # ---------------------------------------------------------------- the kill switch and suspensions

    def kill(self, reason, now):
        """Stop all new risk. Stays on across restarts until reset_kill with a reason. Working entries are
        cancelled; working exits stay."""
        if self.state.kill_reason:
            return
        self._emit(now, "kill_engaged", reason=reason)
        for coid, o in list(self.state.orders.items()):
            if o["status"] in WORKING and not o.get("reducing"):
                self._emit(now, "order_cancelled", client_order_id=coid, reason="kill switch")

    def reset_kill(self, reason, now):
        if not reason:
            raise ValueError("resetting the kill switch needs a written reason")
        if self.state.kill_reason:
            self._emit(now, "kill_reset", reason=reason)
            self._emit(now, "streak_reset", reason=reason)

    def flatten(self, now):
        """Market orders to close every open position. -> their ids. They fill only on fresh quotes."""
        out = []
        for iid, pos in list(self.state.open_positions().items()):
            pending = sum(o["qty"] - o["filled"] for o in self.state.orders.values()
                          if o["status"] in WORKING and o["instrument"].id == iid and o.get("reducing"))
            qty = abs(pos["qty"]) - pending
            if pos["product"] == "CNC":
                qty = self.sellable_cash(iid, cal.to_ist(now).date()) - pending
            if qty <= 0:
                continue
            coid = "FLAT-%s-%s-%d" % (cal.to_ist(now).isoformat(), iid, self.ledger.seq)
            self._emit(now, "order_accepted", client_order_id=coid, instrument=pos["instrument"].to_dict(),
                       side="SELL" if pos["qty"] > 0 else "BUY", qty=qty, order_type="MARKET",
                       product=pos["product"] or "MIS", price=None, trigger=None, stop_loss=None,
                       strategy=pos["strategy"] or MANUAL, reason="flatten", reducing=True, notional=0.0, order_risk=0.0,
                       cash_needed=0.0, active_from=M.eligible_from(now, self.exec).isoformat())
            out.append(coid)
        return out

    def resume_strategy(self, strategy, reason, now):
        if not reason:
            raise ValueError("resuming a strategy needs a written reason")
        if strategy in self.state.suspended:
            self._emit(now, "strategy_resumed", strategy=strategy, reason=reason)

    # ---------------------------------------------------------------- reports

    def status(self, now=None):
        s = self.state
        return {"capital": s.capital, "cash": round(s.cash, 2) if s.capital is not None else None,
                "equity": self.equity(now), "available": round(self.available(), 2) if s.capital is not None else None,
                "realized": round(s.total_realized, 2), "costs": round(s.total_costs, 2), "unrealized": self.unrealized(),
                "kill_switch": s.kill_reason, "suspended": dict(s.suspended), "losses_in_a_row": s.streak,
                "open_positions": {i: {"qty": p["qty"], "avg": round(p["avg"], 4), "stop": p["stop"], "product": p["product"]}
                                   for i, p in s.open_positions().items()},
                "working_orders": [c for c, o in s.orders.items() if o["status"] in WORKING],
                "ledger_events": self.ledger.seq, "halted": self.halted, "ignored_quotes": dict(self.ignored_quotes)}


__all__ = ["PaperBroker", "Result", "State", "LedgerUnavailable", "Quote"]
