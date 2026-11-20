"""The engine core: one market event at a time, through every stage of the lifecycle.

    event -> validate (well-formed, new, in order, fresh) -> record -> paper broker marks and fills (latency, liquidity,
    slippage, costs) -> OMS turns fills into order transitions -> unfilled orders past their age are cancelled ->
    strategies evaluate the event -> each signal is recorded, sized and made an order -> engine risk gate -> broker risk
    and acceptance -> filled on a LATER event (never on the one that caused it)

An event has three records: received (engine_market_event), its execution stage done (engine_event_stage), and completed
(engine_market_event_done). An event received but not completed (a crash, an exception, a failed exit pass) is not a
duplicate: given again, it RESUMES. The execution stage is skipped when it is recorded as done; when it is not, a daily
bar is executed again, where every step is idempotent (filled orders are not working, a bar's liquidity budget counts
the fills already tagged with that bar, exit orders have one id per condition), and a print only marks (an interrupted
print never matches twice). The later stages derive everything from recorded state and deterministic ids.

Every stage writes to the paper broker's ledger before it takes effect, so a restart (Engine(home) again) replays to the
same orders, fills, positions, cash and P&L, and recover() finishes whatever a crash interrupted. Event ids, signal ids
and order ids are deterministic, so replaying the same events cannot create a second signal, order or fill.

The clock: SimClock follows the events (replay and tests; an event is never "stale" against its own time), WallClock is
real time (a running service, where a delayed event is stale and refused).
"""

import dataclasses
import datetime as _dt
import logging
import traceback
from decimal import ROUND_FLOOR

from .. import calendar as cal
from .. import config, safety
from ..paper.broker import LedgerUnavailable, PaperBroker
from ..paper.models import Quote
from ..risk import engine as RE
from ..strategy.sim import tick_size, to_tick
from . import models as MD
from . import risk as RG
from . import strategies as ST
from .bars import BarExecutor
from .exits import ExitManager
from .oms import OMS, instrument_for
from .state import EngineState

log = logging.getLogger("india_quant.engine")
VERSION = "engine-1"
CHRONOLOGY = ("out of order", "from the future", "stale")     # refusals that mean an event was NOT processed in its turn


def load_config():
    """config/engine/engine.json, its sizing and portfolio limits filled from config/limits/portfolio.json."""
    from .. import limits as L
    return L.engine_config(config.load("engine/engine.json"))


class SimClock:
    """Time from the events themselves: now is the latest event time seen (never moves backwards)."""

    def __init__(self, start=None):
        self.t = start

    def observe(self, ts):
        if self.t is None or ts > self.t:
            self.t = ts
        return self.t

    def now(self):
        return self.t or _dt.datetime.now(cal.ist())

    def event_time(self, ts):
        """The time an event is processed at: its own. A replayed session is never judged against wall-clock stamps
        already on the ledger (an operator's command, the day the account was opened): chronology is the engine's
        per-instrument order check and the forward runtime's session order, not freshness."""
        self.observe(ts)
        return ts


class WallClock:
    def observe(self, ts):
        return self.now()

    def event_time(self, ts):
        return self.now()

    def now(self):
        return _dt.datetime.now(cal.ist())


class Engine:
    def __init__(self, home, cfg=None, clock=None, status_fn=None, histories=None, strategy_loader=None, entry_gates=None):
        safety.assert_paper(True)
        from pathlib import Path
        # entry_gates: extra refusals for NEW entries only (the intraday runtime's news gate); none by default, so the
        # daily engine's behaviour and records are unchanged
        self.entry_gates = list(entry_gates or [])
        self.home = Path(home)
        self.home.mkdir(parents=True, exist_ok=True)
        self.cfg = cfg or load_config()
        self.clock = clock or SimClock()
        self.status_fn = status_fn
        # strategy_loader(cfg, status_fn): another runtime's own strategies (india_quant.intraday); the default is unchanged
        self.strategies = (strategy_loader or (lambda c, f: ST.load(c, f, histories)))(self.cfg, status_fn)
        from .exits import check_exits
        check_exits(self.strategies)                      # a strategy without its own exits is refused (fix plan B4)
        limits = dict(RE.load_limits())
        if "limits" in self.cfg:                           # the sleeves this book uses: its strategies' (india_quant.limits)
            from .. import limits as L
            self.cfg["limits_active"] = L.active_sleeves(self.strategies, self.cfg["limits"])
            limits["active_sleeves"] = list(self.cfg["limits_active"])
        if self.cfg["risk"]["allow_test_strategy"]:          # this engine's broker only: research limits are not touched
            limits["allowed_strategy_statuses"] = list(limits["allowed_strategy_statuses"]) + ["ENGINE_TEST"]
        # cfg "shadow_unapproved" (set ONLY by the intraday shadow book, at the user's explicit request on 2026-11-16):
        # these unapproved strategies may place SIMULATED orders in THIS engine's own ledger, under the status
        # SHADOW_UNAPPROVED. No status, verdict or threshold changes; absent from every shipped configuration.
        shadow = set(self.cfg.get("shadow_unapproved") or [])
        sfn = ST.status_of(self.strategies, status_fn)
        if shadow:
            limits["allowed_strategy_statuses"] = list(limits["allowed_strategy_statuses"]) + ["SHADOW_UNAPPROVED"]
            sfn = (lambda base: (lambda sid: "SHADOW_UNAPPROVED" if sid in shadow else base(sid)))(sfn)
        self.broker = PaperBroker(str(self.home / "ledger.sqlite"), limits=limits, strategy_status=sfn)
        self.state = EngineState()
        for e in self.broker.ledger.events():
            self.state.apply(e)
        if isinstance(self.clock, SimClock) and self.clock.t is None and self.broker.ledger.seq:
            last = self.broker.ledger.db.execute("SELECT at FROM events ORDER BY seq DESC LIMIT 1").fetchone()[0]
            self.clock.t = _dt.datetime.fromisoformat(last)
        self.oms = OMS(self.broker, self.state, self.record)
        self.ctx = ST.Context(self)
        self.exits = ExitManager(self)
        self.bars = BarExecutor(self)
        self.bar_volume = {}              # instrument -> the last completed bar's volume (the daily-bar liquidity cap)
        self.traded_values = {}           # instrument -> recent completed bars' traded value (the modelled spread, B7)
        for p in self.state.events.values():
            if p.get("event_kind") == "BAR" and p["event_id"] not in self.state.incomplete:
                self.bar_volume[p["instrument_id"]] = p.get("volume")
                self._note_traded_value(p["instrument_id"], p.get("volume"), p.get("price"))
        self.stats = {"events": 0, "duplicates": 0, "rejected_events": 0, "signals": 0, "orders": 0, "fills": 0, "errors": 0,
                      "resumed": 0}
        self.sectors = {p["instrument_id"]: p.get("sector") for p in self.state.events.values() if p.get("sector")}
        self.last_event_at = {}
        self._phased = set()              # events this process received through phase() (a session in progress, not a crash)

    # ---------------------------------------------------------------- records


    def _note_traded_value(self, iid, volume, price):
        if not volume or not price:
            return
        import collections
        rule = self.broker.exec.get("cash_half_spread_by_traded_value") or {}
        q = self.traded_values.setdefault(iid, collections.deque(maxlen=int(rule.get("window_sessions", 20))))
        q.append(float(volume) * float(price))

    def median_traded_value(self, iid):
        """The median daily traded value (Rs) of this instrument's recent completed bars, or None (fix plan B7)."""
        q = self.traded_values.get(iid)
        rule = self.broker.exec.get("cash_half_spread_by_traded_value") or {}
        if not q or len(q) < int(rule.get("min_sessions", 1)):
            return None
        xs = sorted(q)
        n = len(xs)
        return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2.0
    def record(self, now, kind, **payload):
        e = self.broker.record(now, kind, **payload)
        self.state.apply(e)
        return e

    def init_capital(self, amount, now=None):
        self.broker.set_capital(amount, now or self.clock.now())

    def activation(self, now=None):
        """The activation gate's table; records every change (engine_strategy_activation)."""
        from . import activation as A
        table = A.evaluate(self.cfg, self.state.disabled, self.status_fn)
        A.record_changes(self, now or self.clock.now(), table)
        return table

    def start(self, mode, now=None):
        now = now or self.clock.now()
        self.activation(now)
        import os
        self.record(now, "engine_started", pid=os.getpid(), mode=mode, version=VERSION,
                    strategies=sorted(self.strategies), test_strategies=sorted(k for k, s in self.strategies.items() if s.test))
        return self.recover(now)

    def stop(self, reason, now=None):
        self.record(now or self.clock.now(), "engine_stopped", reason=reason, stats=dict(self.stats))

    # ---------------------------------------------------------------- recovery

    def recover(self, now):
        """After a restart: reconcile every non-final order with the broker, and give every recorded signal its order.
        Orders left RISK_APPROVED but never accepted are re-routed on their instrument's next event. -> actions taken."""
        actions = []
        for o in list(self.state.orders.values()):
            if o.state in MD.TERMINAL:
                continue
            before = o.state
            if o.state in (MD.CREATED, MD.RISK_APPROVED) and o.order_id in self.broker.state.orders:
                self.oms._to(now, o, MD.SUBMITTED, "accepted by the broker before the restart (recovered)")
            self.oms.sync_one(now, o)
            if o.state != before:
                actions.append("%s: %s -> %s" % (o.order_id, before, o.state))
            elif o.state in (MD.CREATED, MD.RISK_APPROVED):
                actions.append("%s: %s, routed on the next event of %s" % (o.order_id, o.state, o.instrument_id))
            else:
                actions.append("%s: %s at the broker (%d of %d filled), still working" % (o.order_id, o.state, o.filled, o.qty))
        for sid, sg in self.state.signals.items():
            oid = MD.order_id_for(sid)
            if oid not in self.state.orders and sg.get("qty") and sg.get("routed", "oms") == "oms" and sg.get("role", "entry") == "entry":
                sig = MD.Signal(sg["strategy"], sg["instrument_id"], sg["side"], sg["event_id"], _dt.datetime.fromisoformat(sg["ts"]),
                                sg["reason"], sg.get("stop_loss"), sg["qty"], sg["order_type"], sg.get("limit_price"),
                                sg["product"], sg["test"], sg.get("sector"))
                self.oms.create(now, sig, sg["qty"])
                actions.append("%s: signal had no order: %s created, routed on the next event" % (sid, oid))
        for m in self.state.active_managed():
            v = self.exits.view().get(m["position_id"], {})
            actions.append("%s: %d %s managed (%s), stop %s, %s" % (
                m["position_id"], m["qty"], m["instrument_id"], m.get("source"), m.get("stop"),
                "protective exit working" if v.get("protected") else "no working exit: placed on the next event"))
        for iid in self.broker.state.open_positions():
            if not self.state.active_managed(iid):
                actions.append("%s: open position without a policy: adopted on the next event" % iid)
        for eid in self.state.incomplete:
            actions.append("%s: received but not completed: resumed when the event is given again" % eid)
        for m in self.state.active_managed():
            if m.get("unprotected"):
                actions.append("%s: flagged unprotected (no working protective exit): new entries refused until it is protected"
                               % m["position_id"])
        problems = self.reconcile()
        self.record(now, "engine_recovery", actions=actions, reconcile_problems=problems)
        if problems:
            log.error("reconciliation problems after restart: %s", problems)
        return {"actions": actions, "reconcile_problems": problems}

    def reconcile(self):
        """Positions, cash and order fills recomputed from the broker's fill events, compared with the replayed state. -> problems."""
        s = self.broker.state
        out = []
        qty, filled = {}, {}
        cash = s.capital or 0.0
        for e in self.broker.ledger.events("fill"):
            p = e["payload"]
            o = s.orders[p["client_order_id"]]
            signed = p["qty"] if o["side"] == "BUY" else -p["qty"]
            qty[o["instrument"].id] = qty.get(o["instrument"].id, 0) + signed
            filled[p["client_order_id"]] = filled.get(p["client_order_id"], 0) + p["qty"]
            if o["instrument"].kind == "cash":
                cash -= signed * p["price"] + p["costs"]
        for iid in set(qty) | set(s.open_positions()):
            have = s.positions.get(iid, {}).get("qty", 0)
            if qty.get(iid, 0) != have:
                out.append("%s: fills give %d, the position says %d" % (iid, qty.get(iid, 0), have))
        if s.capital is not None and all(p["instrument"].kind == "cash" for p in s.positions.values()) and abs(cash - s.cash) > 0.01:
            out.append("cash: fills give %.2f, the ledger says %.2f" % (cash, s.cash))
        for oid, o in self.state.orders.items():
            b = s.orders.get(oid)
            if o.state in (MD.PARTIALLY_FILLED, MD.FILLED) and (b is None or b["filled"] != o.filled):
                out.append("%s: the OMS says %d filled, the broker %s" % (oid, o.filled, b and b["filled"]))
            if filled.get(oid, 0) != (b["filled"] if b else 0):
                out.append("%s: fill events add to %d, the broker order says %s" % (oid, filled.get(oid, 0), b and b["filled"]))
        return out

    # ---------------------------------------------------------------- events

    def _reject_event(self, now, ev, why):
        self.stats["rejected_events"] += 1
        log.warning("event %s refused: %s", getattr(ev, "event_id", "?"), why)
        try:
            self.record(now, "engine_event_rejected", event_id=getattr(ev, "event_id", None),
                        instrument_id=getattr(ev, "instrument_id", None), reason=why)
        except LedgerUnavailable:
            pass
        return {"event": getattr(ev, "event_id", None), "accepted": False, "reason": why}

    def process(self, ev, now=None):
        """One market event. -> summary dict. Never raises for a bad event or a strategy error (they are recorded);
        raises LedgerUnavailable when the ledger cannot be written (the engine must stop)."""
        if self.broker.halted:
            raise LedgerUnavailable(self.broker.halted)
        bad = ev.problem() if isinstance(ev, MD.MarketEvent) else "not a market event"
        now = now or (self.clock.event_time(ev.ts) if not bad else self.clock.now())
        if bad:
            return self._reject_event(now, ev, bad)
        refused, resume = self._receive(ev, now)
        if refused is not None:
            return refused
        self._phased.discard(ev.event_id)
        out = {"event": ev.event_id, "accepted": True, "fills": [], "signals": [], "orders": {}, "notes": [], "resumed": resume}
        st = self.state.incomplete[ev.event_id]
        if ev.kind == "BAR":
            # 1. the daily-bar model: the open, then inside the bar (bars.py); the broker only marks. A phase already
            # recorded (the forward runtime's phase-by-phase session, or a run interrupted after it) is not run again:
            # the bar is only marked at that phase's time.
            prev = self.bar_volume.get(ev.instrument_id)
            if "opened" not in st and "executed" not in st:
                r = self.bars.run_open(ev, prev)
                out["fills"] += r["open"]
                out["notes"] += r["notes"]
                self.record(now, "engine_event_stage", event_id=ev.event_id, stage="opened")
            elif "executed" not in st:
                self.bars.mark(ev, "open", prev)
            if "executed" not in st:
                r = self.bars.run_intra(ev, prev)
                out["fills"] += r["intra"]
                out["notes"] += r["notes"]
                self.record(now, "engine_event_stage", event_id=ev.event_id, stage="executed")
            else:
                self.bars.mark(ev, "close")
            self.bar_volume[ev.instrument_id] = ev.volume
            self._note_traded_value(ev.instrument_id, ev.volume, ev.price)
        elif ev.kind == "CANDLE":
            # a completed intraday candle: a summary of prints already seen, never a print itself. Nothing is marked or
            # filled on it; strategies and the exit manager's bookkeeping see it (step 2), fills come from the next QUOTE.
            if "executed" not in st:
                self.record(now, "engine_event_stage", event_id=ev.event_id, stage="executed")
        elif "executed" not in st:
            # 1. the broker marks and fills on this print (an interrupted print only marks: it never matches twice)
            fills = self.broker.on_quote(self._quote(ev), now, match=not resume)
            self.stats["fills"] += len(fills)
            out["fills"] = [f["payload"] for f in fills]
            self.record(now, "engine_event_stage", event_id=ev.event_id, stage="executed")
        else:
            self.broker.on_quote(self._quote(ev), now, match=False)
        return self._after_execution(ev, now, out, resume)

    @staticmethod
    def _quote(ev):
        """The broker's view of a print: with the touch line when the event carries one (intraday), else the price alone."""
        return Quote(ev.instrument_id, ev.ts, ev.price, bid=ev.bid, ask=ev.ask, bid_size=ev.bid_size, ask_size=ev.ask_size,
                     volume=ev.volume)

    def phase(self, ev, which, now=None):
        """The forward runtime's session order: phase(ev, "open") for every bar, then phase(ev, "intra") for every bar, then
        process(ev) for every bar (exits and strategies). Every 09:15 decision of the session then sees 09:15 marks and
        every 15:29 decision 15:29 marks, whatever the order of the instruments. Each phase is recorded
        (engine_event_stage), so a phase is never run twice, across an interruption or a restart. -> a refusal dict, or
        {"event", "accepted": True, "fills", "notes"}."""
        if self.broker.halted:
            raise LedgerUnavailable(self.broker.halted)
        bad = ev.problem() if isinstance(ev, MD.MarketEvent) else "not a market event"
        now = now or (self.clock.event_time(ev.ts) if not bad else self.clock.now())
        if bad:
            return self._reject_event(now, ev, bad)
        if ev.kind != "BAR":
            raise ValueError("phase() executes daily bars; event %s is a %s" % (ev.event_id, ev.kind))
        refused, _ = self._receive(ev, now)
        if refused is not None:
            return refused
        self._phased.add(ev.event_id)
        st = self.state.incomplete[ev.event_id]
        prev = self.bar_volume.get(ev.instrument_id)
        out = {"event": ev.event_id, "accepted": True, "fills": [], "notes": []}
        if "opened" not in st and "executed" not in st:
            r = self.bars.run_open(ev, prev)
            out["fills"] += r["open"]
            out["notes"] += r["notes"]
            self.record(now, "engine_event_stage", event_id=ev.event_id, stage="opened")
        if which == "intra" and "executed" not in st:
            r = self.bars.run_intra(ev, prev)
            out["fills"] += r["intra"]
            out["notes"] += r["notes"]
            self.record(now, "engine_event_stage", event_id=ev.event_id, stage="executed")
        return out

    def _receive(self, ev, now):
        """Validate a new event and record its receipt, or recognise one received before and not completed.
        -> (refusal dict or None, resumed: True when it was received by an earlier run that did not complete it)."""
        resume = ev.event_id in self.state.incomplete and ev.event_id not in self._phased
        if ev.event_id in self.state.events and ev.event_id not in self.state.incomplete:
            self.stats["duplicates"] += 1
            return {"event": ev.event_id, "accepted": False, "reason": "duplicate event (already processed)"}, False
        if ev.event_id in self.state.incomplete:
            rec = self.state.events[ev.event_id]
            if (rec["instrument_id"], rec["ts"], rec["price"], rec.get("event_kind")) != (ev.instrument_id, ev.ts.isoformat(), ev.price, ev.kind):
                return self._reject_event(now, ev, "conflicts with the event recorded under the same id (received, not completed)"), False
            if resume:
                self.stats["resumed"] += 1
                log.warning("event %s was received but not completed: resuming (stages done: %s)", ev.event_id,
                            sorted(self.state.incomplete[ev.event_id]) or "none")
        else:
            last = self.state.last_ts.get(ev.instrument_id)
            if last is not None and ev.ts <= _dt.datetime.fromisoformat(last):
                return self._reject_event(now, ev, "out of order: %s is not after %s" % (ev.ts.isoformat(), last)), False
            if ev.ts > now:
                return self._reject_event(now, ev, "from the future: %s after the engine clock %s" % (
                    ev.ts.isoformat(), now.isoformat())), False
            age = (now - ev.ts).total_seconds()
            if age > self.cfg["risk"]["max_event_age_seconds"]:
                return self._reject_event(now, ev, "stale: %.0f s old (limit %s s)" % (age, self.cfg["risk"]["max_event_age_seconds"])), False
            self.stats["events"] += 1
            payload = ev.to_dict()
            payload["event_kind"] = payload.pop("kind")
            self.record(now, "engine_market_event", tracked=True, **payload)          # RECEIVED; completed only at the end
        if ev.sector:
            self.sectors[ev.instrument_id] = ev.sector
        self.last_event_at[ev.instrument_id] = ev.ts
        return None, resume

    def _after_execution(self, ev, now, out, resume):
        # 2. fills, cancels and expiries become order transitions; old unfilled orders are cancelled
        self.oms.sync(now)
        self._cancel_unfilled(now)
        # 2b. exits: every open position managed (policy, protective stop, trailing, targets, time, partials)
        failed = None
        try:
            out["exits"] = self.exits.on_event(ev, now)
        except LedgerUnavailable:
            raise
        except Exception as err:                          # recorded; the event is then NOT completed (it resumes)
            self._error(now, "exit management on %s" % ev.event_id, err)
            failed = "exit management failed: %s: %s" % (type(err).__name__, err)
        # 3. orders a restart or an interruption left created or approved but unsent: both gates are asked again
        for o in self.state.open_orders():
            if o.instrument_id == ev.instrument_id and o.state in (MD.CREATED, MD.RISK_APPROVED):
                self._route(o, ev, now, recheck=True)
                out["orders"][o.order_id] = o.state
        # 4. strategies
        for sid, strat in sorted(self.strategies.items()):
            try:
                signals, notes = strat.evaluate(ev, self.ctx)
            except Exception as err:                      # a strategy's failure never stops the engine
                self._error(now, "strategy %s on %s" % (sid, ev.event_id), err)
                continue
            for n in notes:
                self.record(now, "engine_signal_suppressed", strategy=sid, instrument_id=ev.instrument_id, event_id=ev.event_id,
                            reason=n, test=strat.test)
                out["notes"].append("%s: %s" % (sid, n))
            for sig in signals:
                o = self._on_signal(sig, ev, now, resume)
                out["signals"].append(sig.signal_id)
                if o is not None:
                    out["orders"][o.order_id] = o.state
        if failed:
            out["incomplete"] = failed                    # no completion record: the event resumes when given again
            return out
        self.record(now, "engine_market_event_done", event_id=ev.event_id, fills=len(out["fills"]), signals=len(out["signals"]))
        return out

    # ---------------------------------------------------------------- sessions (daily bars)

    def mark_session(self, events, phase="close"):
        """Every HELD instrument marked at one phase of its own bar (the open at 09:15, or the close), so equity, the loss
        limits and the automatic stops see one consistent set of marks whichever instrument is processed first. The forward
        runtime marks the opens before any bar's open phase; the inside phase then marks each close before any strategy
        runs. A held instrument with no usable bar this session stays unmarked: equity is then unknown and new risk is
        refused. -> how many were marked."""
        held = set(self.broker.state.open_positions())
        n = 0
        for ev in events:
            if isinstance(ev, MD.MarketEvent) and ev.kind == "BAR" and ev.instrument_id in held and not ev.problem():
                self.bars.mark(ev, phase, self.bar_volume.get(ev.instrument_id))
                n += 1
        return n

    def close_session(self, now):
        """After a session's bars: a new equity peak is recorded when equity (every position freshly marked) is above the
        last one. Drawdown is measured from that peak, and it is on the ledger, so a restart has it."""
        return self.broker.mark_peak(now)

    # ---------------------------------------------------------------- entries at the fill (daily bars)

    @staticmethod
    def new_risk_session_problem(now):
        """Why no NEW risk may be taken on the session of `now`, or None: the calendar has no list for that year, says the
        exchange is closed, or lists a special session whose hours are not verified. The same rule the broker applies to
        a new order (PaperBroker._static_problems), applied to the fill of an order accepted earlier."""
        d = cal.to_ist(now).date()
        try:
            sess = cal.session(d)
        except cal.CalendarError as err:
            return str(err)
        if sess is None:
            return "NSE is closed on %s by the calendar" % d
        if sess.open is None:
            return "special session on %s (%s): its hours are not verified" % (d, sess.special)
        return None

    def entry_fill(self, order, bar_open, px, cand, now):
        """A working BUY entry about to fill up to `cand` units at `px` on a bar that opened at `bar_open`.
        -> (qty to fill, the protective stop, reasons the quantity was reduced or refused).

        The order was sized and approved at the signal's price (ref_price) with a planned stop. At the fill:
          - a market order's stop keeps the approved DISTANCE, measured from the open (the research simulator's rule); an
            entry that opens at or below its planned stop is refused (the setup is void before it could be entered);
          - a limit order, and the later fills of a partly filled order, keep the stop they have;
          - no fill at or below its stop (a position that could not be protected);
          - the activation gate, the engine's limits and the broker's portfolio limits are asked again at px with that
            stop, and the quantity is the largest that passes all of them (0: refused)."""
        from . import activation as A
        stop = order.stop_loss
        if order.filled:
            managed = [m["stop"] for m in self.state.active_managed(order.instrument_id) if m.get("stop")]
            stop = managed[0] if managed else stop
        elif order.order_type == "MARKET" and order.stop_loss is not None and order.ref_price:
            if bar_open <= order.stop_loss:
                return 0, stop, ["opened at %.2f, at or below its planned stop %.2f: the setup is void" % (bar_open, order.stop_loss)]
            x = bar_open - (order.ref_price - order.stop_loss)
            stop = to_tick(x, tick_size(x), ROUND_FLOOR)
        if stop is None:
            return 0, stop, ["no protective stop: a position that cannot be protected is not opened"]
        if px <= stop:
            return 0, stop, ["fill price %.2f is at or below the stop %.2f" % (px, stop)]
        ok, why = A.allows(self, order)
        if not ok:
            return 0, stop, ["strategy is not active for paper trading: " + "; ".join(why)]

        def problems(q):
            probe = dataclasses.replace(order, qty=q, stop_loss=stop)        # the filled part is already a position
            r = list(RG.check(probe, px, 0.0, self, self.cfg["risk"], self._strategy_cfg(order.strategy), False).reasons)
            return r + self.broker.entry_fill_problems(order.order_id, q, px, stop, now)

        first = problems(cand)
        if not first:
            return cand, stop, []
        lo, hi = 0, cand                                  # the limits are monotone in quantity: the largest that passes
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if problems(mid):
                hi = mid
            else:
                lo = mid
        return lo, stop, first

    def _error(self, now, where, err):
        self.stats["errors"] += 1
        log.error("%s: %s", where, err)
        try:
            self.record(now, "engine_error", where=where, error="%s: %s" % (type(err).__name__, err),
                        trace=traceback.format_exc(limit=5)[-1500:])
        except LedgerUnavailable:
            pass

    # ---------------------------------------------------------------- signals -> orders

    def _on_signal(self, sig, ev, now, resume=False):
        known = self.state.signals.get(sig.signal_id)
        unfinished = bool(known and known.get("qty") and known.get("routed", "oms") == "oms"
                          and MD.order_id_for(sig.signal_id) not in self.state.orders)
        if known is not None and not resume and not unfinished:
            self.record(now, "engine_signal_suppressed", strategy=sig.strategy, instrument_id=sig.instrument_id,
                        event_id=ev.event_id, reason="duplicate signal %s: already recorded" % sig.signal_id, test=sig.test)
            return None
        if known is not None:                             # a resumed event: the signal is on record, finish what it started
            qty, to_exits = known.get("qty"), known.get("routed") == "exit_manager"
            if not qty:
                return None
        else:
            qty = sig.qty or self._size(sig, ev)
            pos = self.broker.state.positions.get(sig.instrument_id)
            to_exits = sig.side == "SELL" and bool(pos and pos["qty"] > 0 and pos.get("strategy") == sig.strategy)
            self.record(now, "engine_signal", **dict(sig.to_dict(), qty=qty, routed="exit_manager" if to_exits else "oms"))
            self.stats["signals"] += 1
            log.info("signal %s %s %s %s qty %s: %s", sig.signal_id, sig.strategy, sig.side, sig.instrument_id, qty, sig.reason)
            if not qty:
                self.record(now, "engine_signal_suppressed", strategy=sig.strategy, instrument_id=sig.instrument_id,
                            event_id=ev.event_id, reason="sized to zero units", test=sig.test)
                return None
        if sig.sector and sig.instrument_id not in self.sectors:
            self.sectors[sig.instrument_id] = sig.sector
        if to_exits:
            return self.exits.strategy_exit(sig, ev, now)          # a held position's exit goes through the exit manager
        order, new = self.oms.create(now, sig, qty, ref_price=ev.price)
        if new:
            self.stats["orders"] += 1
            self._route(order, ev, now)
        return order

    def _size(self, sig, ev):
        cap = self.broker.state.capital or 0.0
        if sig.side == "SELL" or sig.stop_loss is None:
            return 0
        from .. import limits as L                             # the one sizing rule, in the signal's sleeve (fix plan B2)
        sl, _, share = L.engine_limits(self.cfg, sig.strategy)
        return L.position_size(cap * share, ev.price, sig.stop_loss, sl, self.cfg["risk"]["max_order_qty"])

    def _reducing(self, order):
        pos = self.broker.state.positions.get(order.instrument_id)
        return bool(pos and pos["qty"] and (pos["qty"] > 0) == (order.side == "SELL") and order.qty <= abs(pos["qty"]))

    def _route(self, order, ev, now, recheck=False):
        """CREATED -> engine risk gate -> RISK_APPROVED -> the broker (its risk checks) -> SUBMITTED, or REJECTED with reasons.
        recheck: an order found RISK_APPROVED but never sent (a restart or an interruption came between) is not sent on the
        old answer: the activation gate and the engine's limits are asked again, as they stand now."""
        try:
            if order.state == MD.CREATED or (recheck and order.state == MD.RISK_APPROVED):
                again = order.state == MD.RISK_APPROVED
                from . import activation as A
                ok, why = A.allows(self, order)
                if not ok:                                 # an unapproved strategy never reaches the venue
                    self.record(now, "engine_risk_decision", order_id=order.order_id, layer="activation", approved=False,
                                reasons=why, strategy=order.strategy, test=order.test)
                    self.oms.reject(now, order, ["strategy is not active for paper trading: " + "; ".join(why)], "activation gate")
                    return
                if self.entry_gates and order.role == "entry" and not self._reducing(order):
                    blocked = self._entry_gates(order, now)
                    if blocked is not None:
                        self.oms.reject(now, order, blocked, "entry gate")
                        return
                last = self.last_event_at.get(order.instrument_id)
                age = (now - last).total_seconds() if last else None
                d = RG.check(order, ev.price, age, self, self.cfg["risk"], self._strategy_cfg(order.strategy), self._reducing(order))
                self.record(now, "engine_risk_decision", order_id=order.order_id, layer="engine", approved=d.approved,
                            reasons=d.reasons, checks=d.checks, strategy=order.strategy, test=order.test,
                            limits_version=self.cfg["version"], recheck=again)
                if not d.approved:
                    self.oms.reject(now, order, d.reasons, "engine risk (asked again before sending)" if again else "engine risk")
                    return
                if not again:
                    self.oms.approve(now, order, d.checks)
            if order.state == MD.RISK_APPROVED:
                self.oms.submit(now, order, instrument_for(order.instrument_id, self.sectors.get(order.instrument_id)))
        except LedgerUnavailable:
            raise
        except Exception as err:
            self._error(now, "routing %s" % order.order_id, err)
            self.oms.fail(now, order, "%s: %s" % (type(err).__name__, err))

    def _entry_gates(self, order, now):
        """The optional entry gates (e.g. india_quant.news.NewsGate), asked for a NEW entry only, after the activation
        gate and before the engine's own limits; they can only refuse, never loosen anything. Exits and position-
        reducing orders are never asked. A gate that fails refuses the entry (fail closed for new risk). Every answer is
        on the ledger. -> None (allowed) or the refusal reasons."""
        for gate in self.entry_gates:
            name = getattr(gate, "name", type(gate).__name__)
            try:
                ok, reasons, detail = gate.check(order, now)
            except Exception as err:
                ok, reasons, detail = False, ["%s failed (%s: %s): new entries refused" % (name, type(err).__name__, err)], {}
            self.record(now, "engine_risk_decision", order_id=order.order_id, layer=name, approved=bool(ok),
                        reasons=list(reasons), detail=detail, strategy=order.strategy, test=order.test)
            if not ok:
                return ["%s: %s" % (name, "; ".join(reasons))]
        return None

    def _strategy_cfg(self, sid):
        s = self.strategies.get(sid)
        return s.cfg if s is not None else None

    def _cancel_unfilled(self, now):
        limit = self.cfg["execution"]["max_order_age_seconds"]
        for o in self.state.open_orders():
            if o.state in (MD.SUBMITTED, MD.PARTIALLY_FILLED) and o.role == "entry":   # exits are the exit manager's
                b = self.broker.state.orders.get(o.order_id)
                if b and (now - b["active_from"]).total_seconds() > limit:
                    self.oms.cancel(now, o, "unfilled after %d s (limit %d s): %d of %d filled" % (
                        (now - b["active_from"]).total_seconds(), limit, o.filled, o.qty))

    # ---------------------------------------------------------------- controls

    def disable_strategy(self, sid, reason, now=None):
        self.record(now or self.clock.now(), "engine_strategy_disabled", strategy=sid, reason=reason)

    def enable_strategy(self, sid, reason, now=None):
        self.record(now or self.clock.now(), "engine_strategy_enabled", strategy=sid, reason=reason)

    def kill(self, reason, now=None):
        """The global kill switch (the broker's, persisted on the ledger): no new risk; working entries are cancelled."""
        now = now or self.clock.now()
        self.broker.kill(reason, now)
        self.oms.sync(now)

    def resume(self, reason, now=None):
        """Release the kill switch only when the loss limits permit (realized losses alone when no fresh marks exist). -> problems."""
        now = now or self.clock.now()
        s, lim = self.broker.state, self.broker.limits
        if not reason:
            return ["a written reason is needed"]
        if s.capital is None:
            return ["no capital on record"]
        day = cal.to_ist(now).date().isoformat()
        realized_today = s.day_net.get(day, 0.0)
        u = self.broker.unrealized()
        loss = max(0.0, -(realized_today + min(u or 0.0, 0.0)))
        problems = []
        if 100 * loss / s.capital >= lim["daily_loss_pct"]:
            problems.append("today's loss %.2f is at or over the %s%% limit" % (loss, lim["daily_loss_pct"]))
        eq = self.broker.equity(now)
        base = eq if eq is not None else s.cash
        if 100 * max(0.0, (s.peak or s.capital) - base) / s.capital >= lim["max_drawdown_pct"]:
            problems.append("drawdown is at or over the %s%% limit" % lim["max_drawdown_pct"])
        if problems:
            return problems
        self.broker.reset_kill(reason, now)
        return []

    # ---------------------------------------------------------------- views

    def last_price(self, iid):
        """The live mark, else the last recorded event's price for iid (a view after a restart; not used for fills or risk)."""
        m = self.broker.mark(iid)
        if m is not None:
            return m, "live"
        ts = self.state.last_ts.get(iid)
        for p in reversed(list(self.state.events.values())):
            if p["instrument_id"] == iid and p["ts"] == ts:
                return p["price"], "last recorded event %s" % ts
        return None, None

    def snapshot(self, now=None):
        s, b = self.broker.state, self.broker
        positions = {}
        equity = s.cash if s.capital is not None else None
        for iid, p in s.open_positions().items():
            m, src = self.last_price(iid)
            if equity is not None:
                equity = None if m is None else equity + p["qty"] * m
            positions[iid] = {"qty": p["qty"], "avg": round(p["avg"], 4), "mark": m, "mark_source": src, "strategy": p.get("strategy"),
                              "unrealized": round(p["qty"] * (m - p["avg"]), 2) if m is not None else None,
                              "test": bool(self.strategies.get(p.get("strategy")) and self.strategies[p.get("strategy")].test)}
        by_strategy = {}
        for c in s.closed:
            by_strategy.setdefault(c["strategy"], {"round_trips": 0, "realized_net": 0.0})
            by_strategy[c["strategy"]]["round_trips"] += 1
            by_strategy[c["strategy"]]["realized_net"] = round(by_strategy[c["strategy"]]["realized_net"] + c["net"], 2)
        unreal = [v["unrealized"] for v in positions.values()]
        return {"capital": s.capital, "cash": round(s.cash, 2) if s.capital is not None else None,
                "equity": round(equity, 2) if equity is not None else None,
                "realized": round(s.total_realized, 2), "costs": round(s.total_costs, 2),
                "unrealized": round(sum(unreal), 2) if None not in unreal else None,
                "pnl_by_day": {d: round(v, 2) for d, v in sorted(s.day_net.items())}, "closed_by_strategy": by_strategy,
                "positions": positions, "kill_switch": s.kill_reason, "disabled": dict(self.state.disabled),
                "open_orders": {o.order_id: {"state": o.state, "strategy": o.strategy, "instrument": o.instrument_id, "side": o.side,
                                             "qty": o.qty, "filled": o.filled, "test": o.test, "role": o.role, "type": o.order_type,
                                             "trigger": o.trigger, "condition": o.condition} for o in self.state.open_orders()},
                "managed_positions": self.exits.view(),
                "orders_total": len(self.state.orders), "signals_total": len(self.state.signals),
                # the ledger spans every day the book ran: orders_total is lifetime, orders_by_day per session
                "orders_by_day": _count_by_day(o.created_at for o in self.state.orders.values()),
                "events_total": len(self.state.events), "rejected_events": self.state.rejected_events,
                "errors": len(self.state.errors), "ledger_events": b.ledger.seq, "halted": b.halted,
                "strategies": {k: ("TEST" if v.test else "registry") for k, v in self.strategies.items()}}


def _count_by_day(stamps):
    out = {}
    for t in stamps:
        d = str(t)[:10]
        out[d] = out.get(d, 0) + 1
    return dict(sorted(out.items()))
