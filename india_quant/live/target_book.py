"""One delivery-only monthly strategy on a dedicated paper account."""

import math
from decimal import ROUND_CEILING, ROUND_FLOOR

from .. import calendar as cal, costs, limits, protection
from ..paper import matching
from ..paper.broker import WORKING
from ..risk.engine import load_limits
from ..paper.models import Instrument, OrderRequest
from ..strategy.sim import to_tick
from .bridge import _upto

TARGET = "engine_portfolio_target"
OPEN = "engine_portfolio_open"
OPEN_DONE = "engine_portfolio_open_done"
SKIP = "engine_portfolio_skip"


def book_limits():
    doc = load_limits()
    return dict(doc, active_sleeves=sorted(doc["limits"]["sleeves"]), session_equity_loss=True)


def ranked_targets(strategy, ds, day):
    """Use completed bars, with the same selection rule and universe as research."""
    snapshot = {}
    for symbol, bars in ds.bars.items():
        history = _upto(bars, day)
        if history and history[-1]["d"] == day and history[-1].get("u"):
            snapshot[symbol] = (len(history) - 1, history, strategy.prepare(history, ds.context))
    return [(sig.instrument, float(sig.features["weight"])) for sig in strategy.select(day, snapshot, ds.context)]


class TargetBook:
    """Persist the target before execution. Submit once per session using observable quotes."""

    def __init__(self, broker, strategy, entry_gate=None, session_provider=cal.session):
        if strategy.definition.kind != "cross_sectional" or not getattr(strategy, "HOLD_WHILE_SELECTED", False):
            raise ValueError("the target book requires a hold-while-selected portfolio strategy")
        self.b = broker
        self.entry_gate = entry_gate
        self.session_provider = session_provider
        self.strategy = strategy
        self.key = strategy.definition.key()
        self.fingerprint = strategy.definition.fingerprint()
        self.sid = strategy.definition.id
        shared = broker.limits["limits"]
        if set(broker.limits.get("active_sleeves", ())) != set(shared["sleeves"]):
            raise ValueError("configure all allocation sleeves, including the cash held outside this portfolio")
        self.policy, _, self.share = limits.broker_limits(broker.limits, self.sid)
        if self.policy["sizing"] != "equal_weight":
            raise ValueError("the target book requires the portfolio sizing sleeve")
        if any(p["strategy"] != self.sid or p["product"] != "CNC" or p["qty"] <= 0
               for p in broker.state.open_positions().values()):
            raise ValueError("this ledger must be dedicated to this long cash portfolio")
        self.target = None
        for event in broker.ledger.events(TARGET):
            if (event["payload"]["key"], event["payload"]["fingerprint"]) != (self.key, self.fingerprint):
                raise ValueError("this ledger belongs to a different strategy version")
            self.target = event["payload"]
        self.open_days = {e["payload"]["date"] for e in broker.ledger.events(OPEN)}
        completed = {e["payload"]["date"] for e in broker.ledger.events(OPEN_DONE)}
        if self.open_days - completed:
            raise ValueError("interrupted submission batch requires ledger reconciliation")

    def decide(self, ds, day, now, *, sectors=None, sector_source=None):
        """Freeze the monthly ranking after the exchange close and before later quotes."""
        strategy = self.strategy
        session = self.session_provider(day)
        now = cal.to_ist(now)
        if not session or session.close is None or now.date() != day or now < cal.cash_final_close(session):
            raise ValueError("target decision requires a completed session")
        if day not in strategy.rebalance_dates(ds.calendar):
            return
        if self.target and self.target["date"] >= str(day):
            if self.target["date"] == str(day):
                return
            raise ValueError("cannot add an older target after a newer one")
        ranked = ranked_targets(strategy, ds, day)
        selected = ranked[:int(self.policy["max_positions"])]
        # When the runtime can hold fewer names, rescale only the selected group.
        total = sum(weight for _, weight in selected)
        targets = [{"symbol": symbol, "weight": weight / total} for symbol, weight in selected] if total > 0 else []
        if sectors is None:
            sectors = ds.context.get("industry") or {}
        self.target = self.b.record(now, TARGET, key=self.key, fingerprint=self.fingerprint,
                                    date=str(day), targets=targets, ranking=ranked,
                                    sectors={symbol: sectors.get(symbol) for symbol, _ in selected},
                                    data_cutoff=cal.cash_final_close(session).isoformat(), inputs=getattr(ds, "manifest", {}),
                                    sector_source=sector_source)["payload"]

    def required_symbols(self):
        held = set(self.b.state.open_positions())
        return held | {t["symbol"] for t in self.target["targets"]} if self.target else held

    def _skip(self, now, symbol, reason):
        self.b.record(now, SKIP, date=str(now.date()), symbol=symbol, reason=reason)

    def _limit(self, instrument, side, quote):
        cfg = self.b.exec
        raw = protection.limit("cash", side, quote.last, cfg)
        if raw is None:
            bid, ask, _ = matching.book(instrument, quote, cfg)
            raw = ask if side == "BUY" else bid
        if side == "BUY" and quote.upper_band is not None:
            raw = min(raw, quote.upper_band)
        if side == "SELL" and quote.lower_band is not None:
            raw = max(raw, quote.lower_band)
        tick = matching.tick_of(instrument, raw, cfg)
        return to_tick(raw, tick, ROUND_FLOOR if side == "BUY" else ROUND_CEILING)

    def submit_open(self, quotes, now, buyable, sectors, *, forced_exits=()):
        """Use pre-order cash and inventory. Later market events alone can fill orders."""
        now = cal.to_ist(now)
        day = str(now.date())
        session = self.session_provider(now.date())
        if not session or session.open is None or not session.open <= now < session.close:
            raise ValueError("order decision requires a verified trading session")
        if not self.target or self.target["date"] >= day or day in self.open_days:
            return
        if any(order["status"] in WORKING for order in self.b.state.orders.values()):
            raise ValueError("close the previous order batch before opening a new one")
        held = self.b.state.open_positions()
        forced_exits = set(forced_exits)
        wanted = {t["symbol"] for t in self.target["targets"]} - forced_exits
        buyable = set(buyable) - forced_exits
        age = self.b.limits["max_quote_age_seconds"]
        fresh = {}
        required = self.required_symbols()
        for symbol, quote in sorted(quotes.items()):
            if symbol not in required or quote.instrument_id != symbol or quote.problem():
                continue
            if math.isfinite(quote.last) and 0 <= (now - quote.ts).total_seconds() <= age:
                self.b.on_quote(quote, now, match=False)
                if self.b.quotes.get(symbol) == quote:
                    fresh[symbol] = quote

        # A committed start prevents a restarted controller from sending a second batch.
        # An interrupted batch is investigated using its intents and broker outcomes.
        self.b.record(now, OPEN, date=day, strategy=self.key, target_date=self.target["date"])
        self.open_days.add(day)
        for symbol in sorted(set(held) - wanted):
            if symbol not in fresh:
                self._skip(now, symbol, "exit waiting for a fresh quote")
                continue
            pos = held[symbol]
            qty = self.b.sellable_cash(symbol, now.date())
            if qty:
                self._submit(now, pos["instrument"], "SELL", qty, fresh[symbol])
            else:
                self._skip(now, symbol, "bonus shares are not yet available to sell")

        if self.b.state.kill_reason or self.sid in self.b.state.suspended:
            self._skip(now, "*", "new entries paused by broker risk control")
            self.b.record(now, OPEN_DONE, date=day, strategy=self.key)
            return

        capital = self.b.state.capital * self.share
        idle = self.b.state.capital - capital
        account_buffer = self.b.state.capital * self.policy["min_cash_buffer_pct"] / 100
        cash = self.b.available() - max(idle, account_buffer)
        slots = int(self.policy["max_positions"]) - len(held)
        for target in self.target["targets"]:
            symbol = target["symbol"]
            if symbol in held:
                continue
            if slots <= 0 or symbol not in fresh or symbol not in buyable:
                self._skip(now, symbol, "no position slot" if slots <= 0 else "entry needs a fresh, buyable quote")
                continue
            if self.entry_gate is not None:
                ok, reasons, evidence = self.entry_gate(symbol, self.sid, now)
                self.b.record(now, "engine_portfolio_news", symbol=symbol, allowed=ok,
                              reasons=reasons, evidence=evidence)
                if not ok:
                    continue
            instrument = Instrument(symbol, "cash", sector=sectors.get(symbol) or "UNKNOWN")
            quote = fresh[symbol]
            price = self._limit(instrument, "BUY", quote)
            liquidity = quote.volume if quote.volume is not None else quote.ask_size
            if price <= 0 or not liquidity:
                self._skip(now, symbol, "entry has no usable limit or liquidity")
                continue
            target_value = capital * min(target["weight"], self.policy["max_position_pct"] / 100)
            maximum = min(target_value, self.policy["max_order_value"], max(0.0, cash))
            qty = min(math.floor(maximum / price), math.floor(liquidity * self.b.limits["max_participation_pct"] / 100))
            while qty > 0:
                debit = qty * price + costs.order_costs("cash_delivery", now.date(), "buy", qty * price).total
                if debit <= cash:
                    break
                qty -= 1
            if qty == 0:
                self._skip(now, symbol, "one share cannot fit cash, liquidity and allocation")
                continue
            if self._submit(now, instrument, "BUY", qty, quote).status == "ACCEPTED":
                cash -= debit
                slots -= 1
        self.b.record(now, OPEN_DONE, date=day, strategy=self.key)

    def _submit(self, now, instrument, side, qty, quote):
        price = self._limit(instrument, side, quote)
        order_id = "%s:%s:%s:%s" % (self.key, now.date(), side, instrument.id)
        return self.b.submit(OrderRequest(order_id, instrument, side, qty, "LIMIT", "CNC", price,
                                          strategy=self.sid, reason="portfolio target"), now)

