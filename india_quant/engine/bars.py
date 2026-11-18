"""Executes one completed daily bar (a BAR event) with the ohlc.py model, in three phases.

  open  (09:15 stamp)   the broker marks the open (no matching of its own); working exits fill first (market exits at the
                        open; a protective stop the open is at or below fills there, a gap), then working BUY entries at
                        the open (market) or per their limit, each after the fill-time check below; a target or partial
                        level the open is at or above is sold there. A position opened here gets its protective stop at
                        once (it can trigger later in this bar).
  intra (15:29 stamp)   what the low and high reached, the stop first when both: the stop fills at its level, a target or
                        partial at its level; a limit entry the low reached fills at its limit. The time inside the
                        session is unknown; the fill says so.
  close                 the engine's usual close: the exit manager (trailing stop raised from this bar's high, applying
                        from the next session; time and strategy exits sent for the next open), then the strategies on the
                        completed bar (their entries fill at the next session's open).

Entries at the fill (Engine.entry_fill): an order was sized and approved at the signal's price, but it fills at the next
open. So at the fill the stop is put the approved distance below the open (as the research simulator does), an entry that
opens at or below its planned stop is cancelled, and the engine's and the broker's limits are asked again at the real
price: the quantity is reduced to what they allow (the rest is cancelled), or the entry is cancelled.

Size: ONE budget per bar, participation of the previous session's volume (ohlc.liquidity_cap), shared by every fill of
the bar in a fixed priority (exits before entries, then in order of creation). What does not fit stays working; an exit
left short is recorded as an alert. Every fill goes through PaperBroker.fill_at tagged with the bar's event id, so a bar
resumed after an interruption knows what it already filled: nothing fills twice.
"""

import datetime as _dt
import logging

from .. import protection as PR
from .. import calendar as cal
from ..paper.models import Quote
from . import models as MD
from . import ohlc

log = logging.getLogger("india_quant.engine")


class BarExecutor:
    def __init__(self, engine):
        self.e = engine
        self.left = None               # units this bar may still fill; None: no previous volume, nothing fills
        self.event_id = None
        self.short = {}                # exit order id -> units it could not fill for want of liquidity
        self.iid = None                # the instrument whose bar is being executed (its modelled spread, B7)

    @property
    def cfg(self):
        """The paper execution config, with the executing stock's modelled half-spread (its median traded value)."""
        median = getattr(self.e, "median_traded_value", None)
        return ohlc.with_spread(self.e.broker.exec, median(self.iid) if median and self.iid else None)

    def _working(self, iid, before):
        out = []
        for o in self.e.state.open_orders():
            if o.instrument_id != iid or o.state not in (MD.SUBMITTED, MD.PARTIALLY_FILLED):
                continue
            b = self.e.broker.state.orders.get(o.order_id)
            if b is not None and b["active_from"] <= before:
                out.append((o, b))
        return sorted(out, key=lambda x: 0 if x[0].role == "exit" else 1)      # stable: exits first, then as created

    def _fill(self, order, price, now, note, qty=None, stop_loss=None):
        """Fill what the order, the bar's remaining liquidity and (a sale) the holding allow. -> the fill payload or None."""
        if self.left is None or order.state not in (MD.SUBMITTED, MD.PARTIALLY_FILLED):
            return None
        want = order.qty - order.filled
        if qty is not None:
            want = min(want, qty)
        if order.side == "SELL":
            want = min(want, max(self.e.broker.state.positions.get(order.instrument_id, {}).get("qty", 0), 0))
        q = min(want, self.left)
        if order.role == "exit" and q < want:
            self.short[order.order_id] = want - q
        if q <= 0:
            return None
        e = self.e.broker.fill_at(order.order_id, q, price, now, note, stop_loss=stop_loss, bar_event=self.event_id)
        self.left -= q
        self.e.stats["fills"] += 1
        return e["payload"]

    def _entry(self, o, ev, px, now, note):
        """A BUY entry at the model's price px, after the fill-time check. -> the fill payload or None."""
        e = self.e
        want = o.qty - o.filled
        cand = min(want, self.left or 0)
        if want <= 0:
            return None
        wait = e.new_risk_session_problem(now)
        if wait:                       # not a session new risk may be taken on: the order waits (and ages out as any other)
            e.record(now, "engine_risk_decision", order_id=o.order_id, layer="fill", approved=False, reasons=[wait + ": the entry waits"],
                     strategy=o.strategy, test=o.test, fill_price=px, qty=0, candidate=cand)
            return None
        # with no liquidity left on this bar the order waits, but one whose setup is void (or refused outright) is cancelled now
        qty, stop, why = e.entry_fill(o, ev.open, px, cand if cand > 0 else want, now)
        if cand <= 0 and qty > 0:
            return None
        e.record(now, "engine_risk_decision", order_id=o.order_id, layer="fill", approved=qty > 0, reasons=why, strategy=o.strategy,
                 test=o.test, fill_price=px, stop_loss=stop, planned_stop=o.stop_loss, ref_price=o.ref_price, qty=qty, candidate=cand)
        if qty <= 0:
            e.oms.cancel(now, o, "not filled at %.2f: %s" % (px, "; ".join(why)))
            return None
        if stop is not None and stop != o.stop_loss:
            e.record(now, "engine_order_modified", order_id=o.order_id, stop_loss=stop)
        f = self._fill(o, px, now, note, qty=qty, stop_loss=stop)
        e.oms.sync(now)
        if qty < cand:                 # reduced by a limit, not by liquidity: the rest is not wanted at this price
            e.oms.cancel(now, o, "reduced to %d at the fill: %s" % (qty, "; ".join(why)))
        return f

    def _levels(self, m):
        out = [("partial-%d" % (k + 1), p["price"]) for k, p in enumerate(m.get("partials") or []) if not p["done"]]
        if m.get("target"):
            out.append(("target", m["target"]))
        return sorted(out, key=lambda x: x[1])

    def _stop_order(self, m):
        st = [o for o in self.e.exits._stop_orders(m)]
        return st[0] if st else None

    def _filled_already(self, event_id):
        return sum(f["payload"]["qty"] for f in self.e.broker.ledger.events("fill") if f["payload"].get("bar_event") == event_id)

    @staticmethod
    def times(ev):
        return _dt.datetime.combine(ev.ts.date(), _dt.time(9, 15), cal.ist()), ev.ts

    def mark(self, ev, phase, prev_volume=None):
        """The broker's mark for this bar at a phase's time: the open at 09:15 (with the previous session's volume, the
        liquidity the open fills against), the close at the bar's completion. Marks only; never a fill."""
        t_open, t_close = self.times(ev)
        if phase == "open":
            self.e.broker.on_quote(Quote(ev.instrument_id, t_open, ev.open, volume=prev_volume or None), t_open, match=False)
        else:
            self.e.broker.on_quote(Quote(ev.instrument_id, t_close, ev.price, volume=ev.volume), t_close, match=False)

    def _budget(self, ev, prev_volume):
        """The bar's one liquidity budget, less what fills tagged with this bar already took (an earlier phase, or a run
        interrupted before): it is the same number whichever phase, process or restart asks."""
        cap = ohlc.liquidity_cap(prev_volume, self.cfg)
        self.event_id, self.short = ev.event_id, {}
        self.left = None if cap is None else max(cap - self._filled_already(ev.event_id), 0)
        return cap

    def run(self, ev, prev_volume, resumed=False):
        """Both phases of one bar, back to back (a single event: tests, spool). The forward runtime runs every bar's open
        phase before any bar's inside (Engine.phase). -> {"open": [fills], "intra": [fills], "notes": [...]}."""
        a = self.run_open(ev, prev_volume)
        b = self.run_intra(ev, prev_volume)
        return {"open": a["open"], "intra": b["intra"], "notes": a["notes"] + b["notes"]}

    def run_open(self, ev, prev_volume):
        """The open (09:15): working exits, then entries (after the fill-time check), then targets the open reached; a
        position opened here is protected at once."""
        self.iid = ev.instrument_id
        e, iid = self.e, ev.instrument_id
        bar = (ev.open, ev.high, ev.low, ev.price)
        t_open, _ = self.times(ev)
        cap = self._budget(ev, prev_volume)
        out = {"open": [], "intra": [], "notes": []}
        if cap is None:
            out["notes"].append("no previous-session volume for %s: nothing fills on this bar" % iid)
        self.mark(ev, "open", prev_volume)
        e.oms.sync(t_open)
        for o, b in self._working(iid, t_open):
            if self.left is None:
                break
            if o.side == "BUY" and o.role == "entry":
                ex = self.e.broker.exec
                if o.order_type == "MARKET" and o.ref_price and PR.missed("cash", o.ref_price, ev.open, ex):
                    # placed at the signal close: the broker's protection band (fix plan B6) keeps it from an open beyond
                    lim = PR.limit("cash", "BUY", o.ref_price, ex)
                    e.oms.cancel(t_open, o, "missed: opened %.2f, beyond the protection limit %.2f (signal close %.2f)"
                                 % (ev.open, lim, o.ref_price))
                    out["notes"].append("%s: entry missed, opened beyond the protection band" % iid)
                    continue
                px, note = ohlc.entry(o.order_type, o.limit_price, bar, self.cfg)
                if px is not None and (o.order_type == "MARKET" or ev.open <= (o.limit_price or 0)):
                    f = self._entry(o, ev, px, t_open, note)
                    f and out["open"].append(f)
            elif o.side == "SELL" and o.role == "exit":
                if o.order_type == "MARKET":
                    f = self._fill(o, ohlc.adverse(ev.open, "SELL", self.cfg), t_open, "market exit at the open %.2f" % ev.open)
                    f and out["open"].append(f)
                elif o.order_type == "STOP" and ev.open <= o.trigger:
                    f = self._fill(o, ohlc.adverse(ev.open, "SELL", self.cfg), t_open,
                                   "gap: opened at %.2f, at or below the stop %.2f" % (ev.open, o.trigger))
                    f and out["open"].append(f)
        e.oms.sync(t_open)
        if self.left is not None:
            for m in list(e.state.active_managed(iid)):
                self._levels_at_open(m, ev, t_open, out)
        e.oms.sync(t_open)
        e.exits.protect(iid, ev, t_open, price=ev.open)        # a position opened at this open is protected at once
        self._report_short(t_open, out)
        return out

    def run_intra(self, ev, prev_volume):
        """Inside the bar (time unknown: stamped at the bar's completion): the stop first, then targets and partials the
        high reached; limit entries the low reached."""
        self.iid = ev.instrument_id
        e, iid = self.e, ev.instrument_id
        bar = (ev.open, ev.high, ev.low, ev.price)
        t_open, t_close = self.times(ev)
        self._budget(ev, prev_volume)
        out = {"open": [], "intra": [], "notes": []}
        self.mark(ev, "close")
        if self.left is not None:
            for m in list(e.state.active_managed(iid)):
                self._intrabar_exit(m, ev, bar, t_close, out)
            for o, b in self._working(iid, t_open):
                if o.side == "BUY" and o.role == "entry" and o.order_type == "LIMIT" and ev.open > o.limit_price >= ev.low:
                    f = self._entry(o, ev, o.limit_price, t_close, "low %.2f reached the limit %.2f (time in the session unknown)" % (
                        ev.low, o.limit_price))
                    f and out["intra"].append(f)
        e.oms.sync(t_close)
        self._report_short(t_close, out)
        return out

    def _report_short(self, now, out):
        """An exit the bar's liquidity could not fill in full: the rest stays working, and it is said, not hidden."""
        for oid, missing in self.short.items():
            o = self.e.state.orders.get(oid)
            if o is None or o.state in MD.TERMINAL or o.position_id not in self.e.state.managed:
                continue
            why = "liquidity: exit %s of %s is %d short of %d on this bar (one budget of %s%% of the previous session's volume): " \
                  "the rest stays working" % (o.condition, o.position_id, o.qty - o.filled, o.qty, self.cfg["participation_pct"])
            self.e.record(now, "engine_exit_alert", position_id=o.position_id, condition=o.condition, reason=why, escalation="liquidity")
            out["notes"].append(why)

    def _levels_at_open(self, m, ev, now, out):
        held = self.e.broker.state.positions.get(m["instrument_id"], {}).get("qty", 0)
        for name, g in self._levels(m):
            if held <= 0 or ev.open < g:
                break
            qty = held if name == "target" else min(held, max(1, int(m["qty"] * self._fraction(m, name))))
            f = self.e.exits.bar_exit(m, name, qty, ev, now, ohlc.adverse(ev.open, "SELL", self.cfg),
                                      "opened at %.2f, at or above %s %.2f" % (ev.open, name, g), self)
            if f:
                out["open"].append(f)
                held = self.e.broker.state.positions.get(m["instrument_id"], {}).get("qty", 0)

    @staticmethod
    def _fraction(m, name):
        k = int(name.split("-")[1]) - 1
        return m["partials"][k]["fraction"]

    def _intrabar_exit(self, m, ev, bar, now, out):
        m = self.e.state.managed[m["position_id"]]
        held = self.e.broker.state.positions.get(m["instrument_id"], {}).get("qty", 0)
        if held <= 0 or m["status"] != "active":
            return
        so = self._stop_order(m)
        if so is not None and so.state not in (MD.SUBMITTED, MD.PARTIALLY_FILLED):
            so = None                  # not resting at the broker: it cannot fill
        stop = so.trigger if so is not None else None
        # the open was already handled: judge the rest of the bar with an open that decided nothing
        o, h, l, c = bar
        mid = (max(o, stop) if stop is not None else o, h, l, c)
        decisions = ohlc.long_exit(stop, self._levels(m), (min(mid[0], h), h, l, c), self.cfg)
        for name, px, note in decisions:
            held = self.e.broker.state.positions.get(m["instrument_id"], {}).get("qty", 0)
            if held <= 0:
                break
            if name == "stop":
                f = self._fill(so, px, now, note + " (time in the session unknown)")
                f and out["intra"].append(f)
                break
            qty = held if name == "target" else min(held, max(1, int(m["qty"] * self._fraction(m, name))))
            f = self.e.exits.bar_exit(m, name, qty, ev, now, px, note + " (time in the session unknown)", self)
            f and out["intra"].append(f)
