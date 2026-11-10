"""Approved strategies -> the paper broker, one end-of-day session at a time.

Only a strategy whose status is PAPER_APPROVED or PAPER_ACTIVE trades here: the broker's risk engine refuses any other.
Long cash strategies only (the daily per-stock and monthly cross-sectional kinds). For each new session d, with that
session's bar now known:

  09:10  sell orders for positions due out at the open (time, rebalance or exit signal decided last evening); market buys
         for last evening's signals; every protective STOP re-armed (orders are DAY orders)
  09:20  the open as a quote; a filled entry gets its STOP at the fill price minus the strategy's stop distance
  11:00  the session low as a quote, then 13:00 the high (the conservative order for a long book: a stop is tested first)
  15:05  sells for positions due out at the close (a timed exit), then 15:10 the close as a quote; 15:45 close of day

then decides, from the bars up to d, the next session's exits and entries. Plans live in a JSON file beside the ledger.
Fills, costs, risk checks and the ledger are all the paper broker's: this module only decides and replays.
"""

import datetime as _dt
import json
from pathlib import Path

from .. import calendar as cal
from .. import liquidity as L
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
        self.path.write_text(json.dumps(self.plans, indent=1, sort_keys=True, default=str), encoding="utf-8")

    def _instrument(self, sym, ds):
        return Instrument(sym, "cash", sector=(ds.context.get("industry") or {}).get(sym) or "UNKNOWN")

    def _log(self, d, what, **kw):
        self.plans["log"].append(dict({"date": str(d), "what": what}, **kw))

    def _submit(self, coid, ds, sym, side, qty, now, **kw):
        res = self.b.submit(OrderRequest(coid, self._instrument(sym, ds), side, qty, product="CNC", **kw), now)
        if res.status == "REJECTED":
            self._log(now.date(), "rejected", order=coid, reasons=res.reasons)
        return res

    def _quotes(self, bars, d, h, m, s, field, share):
        now = _dt.datetime(d.year, d.month, d.day, h, m, s, tzinfo=cal.ist())
        for sym, b in bars.items():
            self.b.on_quote(Quote(sym, now, round(b[field], 2), volume=int(b["v"] * share)), now)
        return now          # orders placed now go live after the broker's 500 ms latency, so the next quote (1 s later) tests them

    def session(self, ds, d):
        """Replay session d for every symbol with a bar on d, then plan the next session. Every order goes in just after a
        quote (the risk engine needs fresh data) and the same price is quoted again, so a market order fills at that price."""
        bars = {s: bl[[b["d"] for b in bl].index(d)] for s, bl in ds.bars.items() if any(b["d"] == d for b in bl)}
        P = self.plans
        pos = P["positions"]
        now = self._quotes(bars, d, 9, 20, 0, "o", 0.05)
        for sym in list(P["exits_open"]):
            if sym in pos and sym in bars and self._held(sym):
                self._cancel_sells(sym, now)
                self._submit("%s-%s-XO" % (d, sym), ds, sym, "SELL", self._held(sym), now, strategy=pos[sym]["strategy"], reason="planned exit at the open")
        for sym, p in pos.items():
            if sym in bars and sym not in P["exits_open"] and self._held(sym):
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
        now = self._quotes(bars, d, 9, 20, 1, "o", 0.10)
        for coid, e in entries:
            o = self.b.state.orders.get(coid)
            if o and o["filled"]:
                o0 = bars[e["symbol"]]["o"]
                stop = _tick_down(o0 - e["stop_distance"], o0)
                p = pos[e["symbol"]] = {"strategy": e["strategy"], "qty": o["filled"], "entry_date": str(d), "entry": o["value"] / o["filled"],
                                        "stop": stop, "target": round(o0 + e["target_r"] * (o0 - stop), 2) if e.get("target_r") else None,
                                        "max_bars": e.get("max_bars"), "bars_held": 0, "hard_exit": e.get("hard_exit")}
                self._arm(ds, d, e["symbol"], p, now, "0")
        self._quotes(bars, d, 9, 20, 2, "o", 0.12)
        self._cancel_orphans(d, _at(d, 9, 21))
        now = self._quotes(bars, d, 11, 0, 0, "l", 0.4)
        self._cancel_orphans(d, now)
        with_target = [sym for sym, p in pos.items() if sym in bars and p.get("target") and self._held(sym)]
        for sym in with_target:                     # the stop was tested at the low; now the target, at the high
            self._cancel_sells(sym, now)
            self._submit("%s-%s-TGT" % (d, sym), ds, sym, "SELL", self._held(sym), now, order_type="LIMIT", price=pos[sym]["target"],
                         strategy=pos[sym]["strategy"], reason="target")
        self._quotes(bars, d, 11, 0, 1, "l", 0.41)
        now = self._quotes(bars, d, 13, 0, 0, "h", 0.7)
        self._quotes(bars, d, 13, 0, 1, "h", 0.71)
        now = _dt.datetime(d.year, d.month, d.day, 13, 0, 1, tzinfo=cal.ist())
        self._cancel_orphans(d, now)
        for sym in with_target:
            if self._held(sym):
                self._cancel_sells(sym, now)
                self._arm(ds, d, sym, dict(pos[sym], qty=self._held(sym), target=None), now, "2")
        now = self._quotes(bars, d, 15, 10, 0, "c", 0.95)
        for sym in list(P["exits_close"]):
            if sym in pos and sym in bars and self._held(sym):
                self._cancel_sells(sym, now)
                self._submit("%s-%s-XC" % (d, sym), ds, sym, "SELL", self._held(sym), now, strategy=pos[sym]["strategy"], reason="timed exit at the close")
        self._quotes(bars, d, 15, 10, 1, "c", 1.0)
        self._cancel_orphans(d, _at(d, 15, 11))
        self.b.close_day(_at(d, 15, 45))
        for sym in list(pos):                       # whatever the broker no longer holds is closed
            if not self._held(sym):
                self._log(d, "closed", symbol=sym, strategy=pos[sym]["strategy"])
                del pos[sym]
            elif sym in bars:
                pos[sym]["qty"] = self._held(sym)
                pos[sym]["bars_held"] += 1
        self._plan_next(ds, d)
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
            elif p.get("max_bars") and p["bars_held"] + 1 >= p["max_bars"]:
                P["exits_close"].append(sym)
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
