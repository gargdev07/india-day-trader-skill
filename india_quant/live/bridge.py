"""Approved strategies -> the paper broker, one end-of-day session at a time.

Only a strategy whose status is PAPER_APPROVED or PAPER_ACTIVE trades here: the broker's risk engine refuses any other.
Long cash strategies only (the daily per-stock and monthly cross-sectional kinds). For each new session d, with that
session's bar now known:

  At the open the opening print sets the reference for orders planned on prior bars. A modelled follow-up
  observation tests fills. Session volume is estimated from completed sessions.
  At 11:00 and 13:00 the daily low and high form a synthetic path for stop and target sensitivity.
  At the close the official closing price marks equity. Any timed or unfilled exit is queued for the next open.

then decides, from the bars up to d, the next session's exits and entries. Plans live in a JSON file beside the ledger.
Fills, costs, risk checks and the ledger are all the paper broker's: this module only decides and replays.
"""

import datetime as _dt
import json
from pathlib import Path

from .. import calendar as cal
from .. import liquidity as L
from ..data.atomic import publish_text
from ..paper.broker import WORKING
from ..paper.models import Instrument, OrderRequest, Quote
from ..risk import engine as RE
from ..strategy import sim
from ..strategy.library import first_sessions_of_month

APPROVED = ("PAPER_APPROVED", "PAPER_ACTIVE")
RISK_PCT = 0.5                 # of capital per trade, inside the risk engine's 1 % limit
MAX_POSITION_PCT = 20.0        # of capital per position


def _at(d, h, m):
    return _dt.datetime(d.year, d.month, d.day, h, m, tzinfo=cal.ist())


def entry_liquidity_cap(full_bars, d, price):
    """The execution-liquidity policy's entry cap, through the same function the backtest uses: sessions completed before d."""
    bl = _upto(full_bars, d)
    k = len(bl) - 1 if bl and bl[-1]["d"] < d else len(bl) - 2      # the decision session: the last one before d
    return L.stock_entry_cap(bl, k, price, L.policy())[0]


def _upto(bars, d):
    """The bars up to and including session d: decisions never see a later bar."""
    k = len(bars)
    while k and bars[k - 1]["d"] > d:
        k -= 1
    return bars[:k]


def _tick_down(x, ref):
    return sim.to_tick(x, sim.tick_size(ref), sim.ROUND_FLOOR)


class Bridge:
    def __init__(self, broker, plan_path, strategies, status_fn):
        """strategies: [Strategy instances]; status_fn(id) -> lifecycle status."""
        self.b, self.path = broker, Path(plan_path)
        self.strategies = {s.definition.id: s for s in strategies}
        self.status_fn = status_fn
        self.plans = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {
            "positions": {}, "entries": [], "exits_open": [], "exits_close": [], "last_session": None, "log": []}

    def save(self):
        publish_text(self.path, json.dumps(self.plans, indent=1, sort_keys=True, default=str))

    def _instrument(self, sym, ds):
        return Instrument(sym, "cash", sector=(ds.context.get("industry") or {}).get(sym) or "UNKNOWN")

    def _log(self, d, what, **kw):
        self.plans["log"].append(dict({"date": str(d), "what": what}, **kw))

    def _submit(self, coid, ds, sym, side, qty, now, **kw):
        res = self.b.submit(OrderRequest(coid, self._instrument(sym, ds), side, qty, product="CNC", **kw), now)
        if res.status == "REJECTED":
            self._log(now.date(), "rejected", order=coid, reasons=res.reasons)
        return res

    def _quotes(self, bars, volumes, now, field, share):
        for sym, b in bars.items():
            self.b.on_quote(Quote(sym, now, round(b[field], 2), volume=int(volumes[sym] * share)), now)
        return now          # orders placed now go live after the broker's 500 ms latency, so the next quote (1 s later) tests them

    def session(self, ds, d):
        """Replay a regular NSE session from daily bars, then plan the next session."""
        session = cal.session(d)
        if session is None or session.special:
            return
        bars, volumes = {}, {}
        lookback = L.policy()["lookback_sessions"]
        for sym, full in ds.bars.items():
            history = _upto(full, d)
            if history and history[-1]["d"] == d:
                bars[sym] = history[-1]
                volumes[sym] = L.trailing(history, len(history) - 2, lookback)[0]
        P = self.plans
        pos = P["positions"]
        pending_exits = list(P["exits_open"])
        deferred = list(P["exits_close"])  # legacy plans may still contain a planned closing fill
        now = self._quotes(bars, volumes, session.open, "o", 0.05)
        for sym in pending_exits:
            if sym in pos and sym in bars and self._held(sym):
                self._cancel_sells(sym, now)
                self._submit("%s-%s-XO" % (d, sym), ds, sym, "SELL", self._held(sym), now, strategy=pos[sym]["strategy"], reason="planned exit at the open")
        for sym, p in pos.items():
            if sym in bars and sym not in pending_exits and self._held(sym):
                self._arm(ds, d, sym, p, now, "")
        entries = []
        for e in P["entries"]:
            if e["symbol"] in bars and e["symbol"] not in pos and bars[e["symbol"]].get("series", "EQ") == "EQ":   # BE/BZ: trade-for-trade
                eq = self.b.equity(now) or self.b.state.capital
                est_stop = bars[e["symbol"]]["o"] - e["stop_distance"]
                qty = RE.size_by_risk(eq, RISK_PCT, bars[e["symbol"]]["o"], est_stop, max_notional=eq * MAX_POSITION_PCT / 100)
                qty = min(qty, entry_liquidity_cap(ds.bars[e["symbol"]], d, bars[e["symbol"]]["o"]))   # the backtest's own rule
                if qty > 0:
                    coid = "%s-%s-B" % (d, e["symbol"])
                    res = self._submit(coid, ds, e["symbol"], "BUY", qty, now, stop_loss=round(est_stop, 2), strategy=e["strategy"], reason=e["reason"])
                    if res.status != "REJECTED":
                        entries.append((coid, e))
        now = self._quotes(bars, volumes, session.open + _dt.timedelta(seconds=1), "o", 0.10)
        for coid, e in entries:
            o = self.b.state.orders.get(coid)
            self.b.cancel(coid, now, "opening entry window ended")
            if o and o["filled"]:
                o0 = bars[e["symbol"]]["o"]
                stop = _tick_down(o0 - e["stop_distance"], o0)
                p = pos[e["symbol"]] = {"strategy": e["strategy"], "qty": o["filled"], "entry_date": str(d), "entry": o["value"] / o["filled"],
                                        "stop": stop, "target": round(o0 + e["target_r"] * (o0 - stop), 2) if e.get("target_r") else None,
                                        "max_bars": e.get("max_bars"), "bars_held": 0, "hard_exit": e.get("hard_exit")}
                self._arm(ds, d, e["symbol"], p, now, "0")
        now = self._quotes(bars, volumes, session.open + _dt.timedelta(seconds=2), "o", 0.12)
        for sym in pending_exits:
            if sym in pos and sym in bars and self._held(sym):
                self.b.cancel("%s-%s-XO" % (d, sym), now, "opening exit window ended")
                self._arm(ds, d, sym, dict(pos[sym], qty=self._held(sym)), now, "X")
        self._cancel_orphans(d, now)
        now = self._quotes(bars, volumes, _at(d, 11, 0), "l", 0.4)
        self._cancel_orphans(d, now)
        with_target = [sym for sym, p in pos.items() if sym in bars and p.get("target") and self._held(sym)]
        for sym in with_target:                     # the stop was tested at the low; now the target, at the high
            self._cancel_sells(sym, now)
            self._submit("%s-%s-TGT" % (d, sym), ds, sym, "SELL", self._held(sym), now, order_type="LIMIT", price=pos[sym]["target"],
                         strategy=pos[sym]["strategy"], reason="target")
        self._quotes(bars, volumes, now + _dt.timedelta(seconds=1), "l", 0.41)
        now = self._quotes(bars, volumes, _at(d, 13, 0), "h", 0.7)
        now = self._quotes(bars, volumes, now + _dt.timedelta(seconds=1), "h", 0.71)
        self._cancel_orphans(d, now)
        for sym in with_target:
            if self._held(sym):
                self._cancel_sells(sym, now)
                self._arm(ds, d, sym, dict(pos[sym], qty=self._held(sym), target=None), now, "2")
        marks_complete = True
        final_close = cal.cash_final_close(session)
        for sym in self.b.state.open_positions():
            bar = bars.get(sym)
            marked = bar is not None and self.b.restore_quote(Quote(sym, final_close, round(bar["c"], 2)))
            marks_complete = marks_complete and marked
        self.b.close_day(final_close, marks_complete=marks_complete)
        for sym in list(pos):                       # whatever the broker no longer holds is closed
            if not self._held(sym):
                self._log(d, "closed", symbol=sym, strategy=pos[sym]["strategy"])
                del pos[sym]
            elif sym in bars:
                pos[sym]["qty"] = self._held(sym)
                pos[sym]["bars_held"] += 1
        self._plan_next(ds, d)
        P["exits_open"] = list(dict.fromkeys(P["exits_open"] + [sym for sym in pending_exits + deferred if self._held(sym)]))
        P["last_session"] = str(d)
        self.save()

    def _arm(self, ds, d, sym, p, now, tag):
        """The protective stop, and the target if there is one, as DAY orders."""
        if p.get("stop") and p["stop"] < p["entry"]:
            self._submit("%s-%s-STOP%s" % (d, sym, tag), ds, sym, "SELL", p["qty"], now, order_type="STOP", trigger=p["stop"],
                         strategy=p["strategy"], reason="protective stop")

    def _cancel_sells(self, sym, now):
        for coid, o in list(self.b.state.orders.items()):
            if o["instrument"].id == sym and o.get("side") == "SELL" and o.get("status") in WORKING:
                self.b.cancel(coid, now, "replaced by the next exit order")

    def _cancel_orphans(self, d, now):
        """A sell still working for a position the broker no longer holds would open a short: cancel it."""
        for coid, o in list(self.b.state.orders.items()):
            sym = o["instrument"].id
            if coid.startswith(str(d)) and o.get("side") == "SELL" and o.get("status") in WORKING and not self._held(sym):
                self.b.cancel(coid, now, "position already closed")

    def _held(self, sym):
        p = self.b.state.positions.get(sym)
        return p["qty"] if p and p["qty"] > 0 else 0

    def _plan_next(self, ds, d):
        P = self.plans
        P["entries"], P["exits_open"], P["exits_close"] = [], [], []
        nxt = next((x for x in (d + _dt.timedelta(days=k) for k in range(1, 15)) if cal.is_trading_day(x)), None)
        for sym, p in P["positions"].items():
            s = self.strategies.get(p["strategy"])
            bl = _upto(ds.bars.get(sym) or [], d)
            if s is None or not bl or bl[-1]["d"] != d:
                continue
            i = len(bl) - 1
            if p.get("hard_exit") and nxt and str(nxt) >= p["hard_exit"]:
                P["exits_open"].append(sym)
                continue
            plan = s.exit_plan(i, bl, s.prepare(bl, ds.context), ds.context)
            if plan.exit_fn is not None and plan.exit_fn(i):
                P["exits_open"].append(sym)
            elif p.get("max_bars") and p["bars_held"] >= p["max_bars"]:
                P["exits_open"].append(sym)
        for sid, s in self.strategies.items():
            if self.status_fn(sid) not in APPROVED:
                continue
            kind = s.definition.kind
            if kind == "cross_sectional":
                if d not in set(first_sessions_of_month(ds.calendar)):
                    continue
                snap = {}
                for sym, full in ds.bars.items():
                    bl = _upto(full, d)
                    if bl and bl[-1]["d"] == d and bl[-1].get("u"):
                        snap[sym] = (len(bl) - 1, bl, s.prepare(bl, ds.context))
                month_end = _dt.date(d.year + (d.month == 12), d.month % 12 + 1, 1)
                for sig in s.select(d, snap, ds.context):
                    i, bl, f = snap[sig.instrument]
                    P["entries"].append({"strategy": sid, "symbol": sig.instrument, "close": bl[i]["c"], "reason": sig.reason,
                                         "stop_distance": s.exit_plan(i, bl, f, ds.context).stop_distance, "hard_exit": str(month_end)})
            elif kind == "per_stock":
                for sym, full in ds.bars.items():
                    bl = _upto(full, d)
                    if not bl or bl[-1]["d"] != d or not bl[-1].get("u"):
                        continue
                    f = s.prepare(bl, ds.context)
                    i = len(bl) - 1
                    sig = s.signal_at(i, bl, f, ds.context)
                    if sig is not None:
                        plan = s.exit_plan(i, bl, f, ds.context)
                        P["entries"].append({"strategy": sid, "symbol": sym, "close": bl[i]["c"], "reason": sig.reason,
                                             "stop_distance": plan.stop_distance, "max_bars": plan.max_bars, "target_r": plan.target_r})
