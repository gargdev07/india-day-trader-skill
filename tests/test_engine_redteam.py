"""Regression tests for the ten findings of the red-team audit of the paper engine. Each test sets up the scenario the audit
demonstrated and checks the corrected behaviour; the comments marked "was:" give what the audited code did there. Every engine lives in a temporary
home; nothing here touches a real ledger or the data folder."""

import copy
import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from india_quant import calendar as cal  # noqa: E402
from india_quant import safety  # noqa: E402
from india_quant.engine import demo_phase3 as P3  # noqa: E402
from india_quant.engine import models as MD  # noqa: E402
from india_quant.engine import ohlc  # noqa: E402
from india_quant.engine import service as SV  # noqa: E402
from india_quant.engine import strategies as ST  # noqa: E402
from india_quant.engine import warmup as W  # noqa: E402
from india_quant.engine.shadow import ShadowEvaluator  # noqa: E402
from india_quant.research import data as RD  # noqa: E402
from india_quant.engine.engine import Engine, SimClock, load_config  # noqa: E402
from india_quant.engine.sessions import ForwardRuntime, monitor  # noqa: E402
from india_quant.live import runtime as RT  # noqa: E402
from india_quant.paper.ledger import Ledger  # noqa: E402
from india_quant.paper.models import OrderRequest  # noqa: E402
from india_quant.strategy import registry  # noqa: E402

D = dt.date
IST = cal.ist()


def at(d, h=15, m=29):
    return dt.datetime.combine(d, dt.time(h, m), IST)


def bar(n, d, o, h, l, c, v=20000, sym="TESTCO"):
    return MD.MarketEvent("b%s-%s" % (n, sym), "controlled", sym, "BAR", at(d), c, v, open=o, high=h, low=l, sector="TEST")


class Base(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="redteam_")
        self.addCleanup(shutil.rmtree, self.home, True)
        self.cfg = copy.deepcopy(load_config())
        self.cfg["strategies"][0]["params"]["sell_at_or_below"] = 50.0     # the test strategy never sells by its own rule here
        self.cfg["shadow"]["enabled"] = False

    def engine(self, init_at=None, new=True, **exits):
        self.cfg["strategies"][0]["exits"].update(exits)
        e = Engine(self.home, self.cfg, SimClock())
        self.addCleanup(e.broker.ledger.close)
        if new:
            e.init_capital(100000.0, init_at or at(D(2026, 11, 16), 9, 0))
        e.start("test")
        return e

    def restart(self, e):
        e.broker.ledger.close()
        return self.engine(new=False)

    @staticmethod
    def orders(e, **want):
        return [o for o in e.state.orders.values() if all(getattr(o, k) == v for k, v in want.items())]

    @staticmethod
    def fills(e, side=None):
        return [f["payload"] for f in e.broker.ledger.events("fill") if side is None or f["payload"]["side"] == side]

    def held(self, e, sym="TESTCO"):
        return e.broker.state.positions.get(sym, {}).get("qty", 0)

    def enter(self, e, d1, d2, n=1):
        """A signal at d1's close (101.5, planned stop 99.47) and its fill at d2's open (101.8)."""
        e.process(bar(n, d1, 100.0, 102.0, 99.5, 101.5))
        e.process(bar(n + 1, d2, 101.8, 103.0, 101.0, 102.5))


# ================================================================ 1. calendar and the protective stop
class F1CalendarAndExitSafety(Base):
    def test_the_special_session_of_2026_11_08_is_a_session(self):
        self.assertFalse(cal.is_trading_day(D(2026, 11, 8)))                       # a Sunday: not a regular trading day
        s = cal.session(D(2026, 11, 8))
        self.assertIsNotNone(s)
        self.assertIn("Muhurat", s.special)
        self.assertIsNone(cal.session(D(2026, 11, 15)))                            # an ordinary Sunday stays closed
        self.assertIsNone(cal.session(D(2026, 11, 10)))                            # a holiday stays closed
        self.assertIsNone(s.open)                                                   # its hours are not verified: never assumed regular
        e = self.engine(init_at=at(D(2026, 11, 4), 9, 0), max_hold_sessions=1)
        e.process(bar(1, D(2026, 11, 4), 100.0, 102.0, 99.5, 101.5))
        e.process(bar(2, D(2026, 11, 5), 101.8, 103.0, 101.0, 102.5))               # entered; held one session at 11-05's close
        e.process(bar(3, D(2026, 11, 6), 102.5, 103.0, 102.0, 102.8))               # the time exit is due ...
        e.process(bar(4, D(2026, 11, 8), 102.6, 103.0, 102.0, 102.8))               # (filled at the open of the special session)
        self.assertEqual(self.held(e), 0)                                           # filled at the special session's open
        # a new entry decided ON the special session is refused for its unverified hours, not as "NSE is closed"
        e2_home = tempfile.mkdtemp(prefix="redteam_")
        self.addCleanup(shutil.rmtree, e2_home, True)
        e2 = Engine(e2_home, self.cfg, SimClock())
        self.addCleanup(e2.broker.ledger.close)
        e2.init_capital(100000.0, at(D(2026, 11, 6), 9, 0))
        e2.start("test")
        e2.process(bar(1, D(2026, 11, 8), 100.0, 102.0, 99.5, 101.5))
        (o,) = self.orders(e2, role="entry")
        self.assertEqual(o.state, "REJECTED")
        self.assertIn("hours are not verified", " ".join(o.reasons))              # was: "NSE is closed on 2026-11-08"

    def test_an_entry_accepted_earlier_does_not_fill_on_an_unverified_session(self):
        for d_sig, d_bad, d_next, why in ((D(2026, 11, 6), D(2026, 11, 8), D(2026, 11, 9), "hours are not verified"),
                                          (D(2026, 12, 31), D(2027, 1, 4), None, "no NSE holiday list for 2027")):
            home = tempfile.mkdtemp(prefix="redteam_")
            self.addCleanup(shutil.rmtree, home, True)
            e = Engine(home, self.cfg, SimClock())
            self.addCleanup(e.broker.ledger.close)
            e.init_capital(100000.0, at(d_sig, 9, 0))
            e.start("test")
            e.process(bar(1, d_sig, 100.0, 102.0, 99.5, 101.5))
            (o,) = self.orders(e, role="entry")
            r = e.process(bar(2, d_bad, 101.8, 103.0, 101.0, 102.5))
            self.assertEqual(r["fills"], [], d_bad)                                 # was: filled at a nominal 09:15 that day
            self.assertEqual(self.held(e), 0)
            d = [x for x in e.state.decisions if x.get("layer") == "fill"][-1]
            self.assertIn(why, d["reasons"][0])
            if d_next:
                self.assertEqual(o.state, "SUBMITTED")                              # it waits for the next verified session
            else:                                                                   # four days on: it ages out like any unfilled entry
                self.assertEqual(o.state, "CANCELLED")
                self.assertIn("unfilled after", " ".join(h["reason"] for h in o.history))
            if d_next:
                e.process(bar(3, d_next, 101.9, 103.0, 101.0, 102.5))               # the next verified session: it fills
                self.assertEqual((o.state, self.held(e)), ("FILLED", 50))

    def test_an_exit_on_the_special_session_is_accepted(self):
        e = self.engine(init_at=at(D(2026, 11, 4), 9, 0))
        self.enter(e, D(2026, 11, 4), D(2026, 11, 5))
        (stop,) = self.orders(e, condition="stop")
        e.oms.cancel(at(D(2026, 11, 5)), stop, "test: the stop is taken away before the special session")
        e.process(bar(3, D(2026, 11, 6), 102.5, 103.0, 102.0, 102.8))               # re-placed on a regular session
        (stop2,) = [o for o in self.orders(e, condition="stop") if o.state == "SUBMITTED"]
        e.oms.cancel(at(D(2026, 11, 6)), stop2, "test: and again")
        e.process(bar(4, D(2026, 11, 8), 102.6, 103.0, 102.0, 102.8))               # a reducing STOP sent ON the special session
        working = [o for o in self.orders(e, condition="stop") if o.state == "SUBMITTED"]
        self.assertEqual(len(working), 1, [o.reasons for o in self.orders(e, condition="stop")])
        self.assertEqual(working[0].created_at[:10], "2026-11-08")

    def test_an_unknown_calendar_year_refuses_new_risk(self):
        with self.assertRaises(cal.CalendarError):
            cal.session(D(2027, 1, 4))                                              # never guessed to be a session
        e = self.engine(init_at=at(D(2026, 12, 30), 9, 0))
        e.process(bar(1, D(2027, 1, 4), 100.0, 102.0, 99.5, 101.5))
        (o,) = self.orders(e, role="entry")
        self.assertEqual(o.state, "REJECTED")
        self.assertIn("no NSE holiday list for 2027", " ".join(o.reasons))

    def test_a_position_held_across_the_year_end_can_still_get_out(self):
        e = self.engine(init_at=at(D(2026, 12, 29), 9, 0), max_hold_sessions=2)
        self.enter(e, D(2026, 12, 29), D(2026, 12, 30))
        e.process(bar(3, D(2026, 12, 31), 102.5, 103.0, 102.0, 102.8))
        (stop,) = self.orders(e, condition="stop")
        self.assertEqual(stop.state, "SUBMITTED")
        e.process(bar(4, D(2027, 1, 4), 102.5, 103.0, 102.0, 102.8))               # the time exit is due, in a year with no calendar
        (t,) = self.orders(e, condition="time")
        self.assertEqual(t.state, "SUBMITTED", t.reasons)                           # was: REJECTED, with the stop already cancelled
        (v,) = e.exits.view().values()
        self.assertTrue(v["protected"])
        self.assertFalse(v["unresolved_exit"])
        e.process(bar(5, D(2027, 1, 5), 102.6, 103.0, 102.0, 102.8))
        self.assertEqual(self.held(e), 0)
        self.assertIsNone(e.broker.state.kill_reason)
        self.assertEqual(e.reconcile(), [])
        # and a position opened in 2026 keeps a protective stop it can re-place in 2027
        self.assertEqual([o.state for o in self.orders(e, condition="stop")], ["CANCELLED"])

    def test_a_protective_stop_can_be_placed_in_a_year_with_no_calendar(self):
        e = self.engine(init_at=at(D(2026, 12, 29), 9, 0))
        self.enter(e, D(2026, 12, 29), D(2026, 12, 30))
        (stop,) = self.orders(e, condition="stop")
        e.oms.cancel(at(D(2026, 12, 30)), stop, "test: the stop is gone at the year end")
        e.process(bar(3, D(2027, 1, 4), 102.5, 103.0, 102.0, 102.8))               # a fresh STOP, sent in 2027
        new = [o for o in self.orders(e, condition="stop") if o.state == "SUBMITTED"]
        self.assertEqual(len(new), 1, [o.reasons for o in self.orders(e, condition="stop")])
        self.assertEqual((new[0].qty, new[0].created_at[:4]), (50, "2027"))
        self.assertTrue(list(e.exits.view().values())[0]["protected"])
        e.process(bar(4, D(2027, 1, 5), 95.0, 96.0, 94.0, 95.5))                   # and it works
        self.assertEqual(self.held(e), 0)

    def test_a_refused_exit_leaves_the_protective_stop_resting(self):
        e = self.engine(max_hold_sessions=1)
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        (stop,) = self.orders(e, condition="stop")
        self.cfg["risk"]["max_order_qty"] = 10                                     # the engine's own gate will refuse a 50-share exit
        e.process(bar(3, D(2026, 11, 18), 102.5, 103.0, 102.0, 102.8))             # the time exit is due
        (t,) = self.orders(e, condition="time")
        self.assertEqual(t.state, "REJECTED")
        self.assertIn("over the limit 10", " ".join(t.reasons))
        self.assertEqual(self.orders(e, condition="stop"), [stop])                 # the same order: never cancelled, never replaced
        self.assertEqual((stop.state, stop.qty), ("SUBMITTED", 50))
        (v,) = e.exits.view().values()
        self.assertTrue(v["protected"])
        self.assertFalse(v.get("unprotected"))
        self.assertNotIn(t.order_id, e.broker.state.orders)                        # the refused exit never reached the venue
        # the stop still works: the next session gaps through it
        r = e.process(bar(4, D(2026, 11, 19), 95.0, 96.0, 94.0, 95.5))
        self.assertEqual([f["side"] for f in r["fills"]], ["SELL"])
        self.assertEqual(self.held(e), 0)

    def test_a_stop_and_an_exit_can_never_add_up_to_more_than_is_held(self):
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        (stop,) = self.orders(e, condition="stop")
        inst = e.broker.state.positions["TESTCO"]["instrument"]
        now = at(D(2026, 11, 17))
        req = OrderRequest("X-OVERLAP", inst, "SELL", 50, "MARKET", "CNC", strategy="engine_test_threshold")
        res = e.broker.submit(req, now)                                             # a second sale of all 50 beside the resting stop
        self.assertEqual(res.status, "REJECTED")
        self.assertIn("would exceed the 50 held", " ".join(res.reasons))
        probe = OrderRequest("X-PROBE", inst, "SELL", 50, "MARKET", "CNC", strategy="engine_test_threshold")
        self.assertTrue(e.broker.exit_problems(probe, now))                         # refused while the stop counts
        seq = e.broker.ledger.seq
        self.assertEqual(e.broker.exit_problems(probe, now, [stop.order_id]), [])   # accepted once the stop has made room
        self.assertEqual(e.broker.ledger.seq, seq)                                  # asking writes nothing
        self.assertTrue(e.broker.modify(stop.order_id, now, qty=60))                # a stop cannot grow past the holding
        self.assertEqual(self.held(e), 50)

    def test_no_fill_can_sell_more_than_is_held(self):
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        (stop,) = self.orders(e, condition="stop")
        e.broker.state.positions["TESTCO"]["qty"] = 20                              # a holding smaller than the resting sale
        with self.assertRaises(ValueError):
            e.broker.fill_at(stop.order_id, 50, 99.0, at(D(2026, 11, 18)))
        e.broker.state.positions["TESTCO"]["qty"] = 50
        # the executor caps a sale at the holding, so the guard above is never reached in normal running
        e.process(bar(3, D(2026, 11, 18), 95.0, 96.0, 94.0, 95.5))
        self.assertEqual(self.held(e), 0)
        self.assertTrue(all(p["qty"] >= 0 for p in e.broker.state.positions.values()))

    def test_a_position_with_no_working_exit_is_flagged_not_silent(self):
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        (stop,) = self.orders(e, condition="stop")
        e.oms.cancel(at(D(2026, 11, 17)), stop, "test: the stop is taken away")
        with mock.patch.object(e.exits, "_ensure_stop", return_value=[]):          # and cannot be put back
            e.process(bar(3, D(2026, 11, 18), 102.5, 103.0, 102.0, 102.8))
        (v,) = e.exits.view().values()
        self.assertTrue(v["unprotected"])
        self.assertTrue(any(a.get("escalation") == "unprotected" for a in v["alerts"]))
        self.assertEqual(monitor(e)["health"], "degraded")
        e.process(bar(4, D(2026, 11, 19), 102.5, 103.0, 102.0, 102.8))             # the stop is back: the flag clears
        (v,) = e.exits.view().values()
        self.assertTrue(v["protected"])
        self.assertFalse(v["unprotected"])


# ================================================================ 2. interrupted events
class F2InterruptedEvents(Base):
    def test_failure_after_the_event_is_received_resumes_and_executes_once(self):
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        crash = bar(3, D(2026, 11, 18), 95.0, 96.0, 90.0, 91.0)                    # gaps far below the stop
        with mock.patch.object(e.bars, "run_open", side_effect=RuntimeError("crash after the event record")):
            with self.assertRaises(RuntimeError):
                e.process(crash)
        self.assertIn(crash.event_id, e.state.incomplete)
        e = self.restart(e)                                                         # a restart; the session is retried
        self.assertIn(crash.event_id, e.state.incomplete)
        self.assertTrue(any(crash.event_id in a for a in e.state.recoveries[-1]["actions"]))
        r = e.process(crash)
        self.assertTrue(r["accepted"] and r["resumed"])                             # was: "duplicate event (already processed)"
        self.assertEqual(self.held(e), 0)
        (s,) = self.fills(e, "SELL")
        self.assertEqual(s["price"], ohlc.adverse(95.0, "SELL", e.broker.exec))     # the gap, at that open
        self.assertEqual(e.state.incomplete, {})
        self.assertEqual(e.process(crash)["reason"], "duplicate event (already processed)")
        self.assertEqual(len(self.fills(e, "SELL")), 1)
        self.assertEqual(e.reconcile(), [])

    def test_failure_after_execution_does_not_execute_the_bar_again(self):
        e = self.engine(trail_pct=1.0)
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        ev = bar(3, D(2026, 11, 18), 106.0, 110.0, 105.0, 109.0)                   # the bar executes, then the exit pass raises the trail
        real = e.exits.on_event
        calls = []

        def once(*a, **k):
            out = real(*a, **k)                                                     # the exit pass completes (the trail is raised) ...
            calls.append(1)
            raise KeyboardInterrupt("killed after the exit pass")                  # ... and the process dies before completion

        with mock.patch.object(e.exits, "on_event", side_effect=once):
            with self.assertRaises(KeyboardInterrupt):
                e.process(ev)
        self.assertEqual(e.state.incomplete[ev.event_id], {"opened", "executed"})
        (m,) = e.state.active_managed()
        self.assertEqual(m["stop"], 108.9)                                          # raised from this bar's high, for the NEXT session
        n_events, n_orders = e.broker.ledger.seq, len(e.state.orders)
        e = self.restart(e)
        r = e.process(ev)
        self.assertTrue(r["resumed"])
        # executing the bar again would have stopped the position out at the raised 108.9 against this bar's 105 low
        self.assertEqual(self.fills(e, "SELL"), [])
        self.assertEqual(self.held(e), 50)
        self.assertEqual(len(e.state.orders), n_orders)                             # no order twice
        self.assertEqual(len(self.orders(e, condition="stop")), 1)
        self.assertEqual(e.state.incomplete, {})
        self.assertGreater(e.broker.ledger.seq, n_events)                           # the completion record
        self.assertEqual(Ledger(str(Path(self.home) / "ledger.sqlite")).verify(), [])
        self.assertEqual(e.reconcile(), [])

    def test_a_bar_interrupted_mid_execution_does_not_fill_twice(self):
        e = self.engine()
        e.broker.limits["max_participation_pct"] = 100.0                           # test only: let a 50-share order rest on a thin name
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5, v=400))       # the next bar's budget: 10 % of 400 = 40
        ev = bar(2, D(2026, 11, 17), 101.8, 103.0, 101.0, 102.5, v=400)
        with mock.patch.object(e.exits, "protect", side_effect=RuntimeError("crash after the entry fill")):
            with self.assertRaises(RuntimeError):
                e.process(ev)
        self.assertEqual(self.held(e), 40)
        e = self.restart(e)
        e.broker.limits["max_participation_pct"] = 100.0
        r = e.process(ev)
        self.assertTrue(r["resumed"])
        self.assertEqual(r["fills"], [])                                            # the bar's budget is already spent by the tagged fill
        self.assertEqual(self.held(e), 40)
        self.assertEqual(sum(f["qty"] for f in self.fills(e, "BUY")), 40)
        (stop,) = self.orders(e, condition="stop")                                  # and the position got its stop on the resumed run
        self.assertEqual((stop.state, stop.qty), ("SUBMITTED", 40))
        self.assertEqual(e.reconcile(), [])

    def test_a_failed_exit_pass_leaves_the_event_incomplete_and_resumable(self):
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        ev = bar(3, D(2026, 11, 18), 102.5, 103.0, 102.0, 102.8)
        with mock.patch.object(e.exits, "on_event", side_effect=ValueError("exit management broke")):
            r = e.process(ev)
        self.assertIn("exit management failed", r["incomplete"])
        self.assertIn(ev.event_id, e.state.incomplete)
        r = e.process(ev)                                                           # in the same process: resumed, completed
        self.assertTrue(r["resumed"])
        self.assertNotIn("incomplete", r)
        self.assertEqual(e.state.incomplete, {})

    def test_an_interrupted_signal_gets_its_order_exactly_once(self):
        e = self.engine()
        ev = bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5)
        with mock.patch.object(e.oms, "create", side_effect=RuntimeError("crash between the signal and its order")):
            with self.assertRaises(RuntimeError):
                e.process(ev)
        self.assertEqual((len(e.state.signals), len(e.state.orders)), (1, 0))
        r = e.process(ev)                                                           # resumed in the same process (no restart, no recover)
        self.assertTrue(r["resumed"])
        self.assertEqual((len(e.state.signals), len(e.state.orders)), (1, 1))
        self.assertEqual(self.orders(e, role="entry")[0].state, "SUBMITTED")

    def test_an_interrupted_print_never_matches_twice(self):
        e = self.engine()
        t = lambda s: dt.datetime(2026, 11, 16, 10, 0, s, tzinfo=IST)               # noqa: E731
        q = lambda n, s, p, v: MD.MarketEvent("q%d" % n, "controlled", "TESTCO", "QUOTE", t(s), p, v, sector="TEST")   # noqa: E731
        e.process(q(1, 0, 101.5, 10000))
        ev = q(2, 5, 101.6, 12000)
        with mock.patch.object(e, "_cancel_unfilled", side_effect=RuntimeError("crash after the print matched")):
            with self.assertRaises(RuntimeError):
                e.process(ev)
        n = len(self.fills(e))
        self.assertEqual(n, 1)
        e = self.restart(e)
        self.assertTrue(e.process(ev)["resumed"])
        self.assertEqual(len(self.fills(e)), n)
        self.assertEqual(self.held(e), 50)
        self.assertEqual(e.reconcile(), [])

    def test_a_session_whose_processing_failed_is_not_marked_done(self):
        data = tempfile.mkdtemp(prefix="redteam_data_")
        self.addCleanup(shutil.rmtree, data, True)
        P3.make_data_root(data, [r for r in P3.synthetic_rows() if r[0] <= P3.FORWARD[3]], P3.FORWARD[3])
        e = self.engine(init_at=at(D(2026, 11, 2), 8, 0))
        rt = ForwardRuntime(e, data)
        real, state = e.bars.run_open, {"n": 0}

        def flaky(*a, **k):
            state["n"] += 1
            if state["n"] == 3:                                                     # the third bar (11-04, the entry's fill) dies
                raise RuntimeError("crash inside the bar")
            return real(*a, **k)

        with mock.patch.object(e.bars, "run_open", side_effect=flaky):
            out, notes = rt.run_pending()
        self.assertEqual([r["session"] for r in out], ["2026-11-02", "2026-11-03"])
        self.assertNotIn("2026-11-04", e.state.sessions)
        self.assertEqual(e.state.session_failures, {"2026-11-04": 1})
        self.assertTrue(any("failed" in n for n in notes))
        out, notes = rt.run_pending()                                               # the next poll: the session resumes and completes
        self.assertEqual([r["session"] for r in out], ["2026-11-04", "2026-11-05"])
        self.assertEqual(self.held(e), 50)
        self.assertEqual(len(self.fills(e, "BUY")), 1)
        self.assertEqual(e.state.incomplete, {})
        self.assertTrue(all(r["reconciliation"]["clean"] for r in out))

    def test_a_chronology_refusal_fails_the_session(self):
        data = tempfile.mkdtemp(prefix="redteam_data_")
        self.addCleanup(shutil.rmtree, data, True)
        P3.make_data_root(data, [r for r in P3.synthetic_rows() if r[0] <= P3.FORWARD[0]], P3.FORWARD[0])
        e = self.engine(init_at=at(D(2026, 11, 2), 8, 0))
        rt = ForwardRuntime(e, data)
        with mock.patch.object(e, "process", return_value={"event": "x", "accepted": False, "reason": "stale: 99 s old (limit 5 s)"}):
            out, notes = rt.run_pending()
        self.assertEqual(out, [])
        self.assertEqual(e.state.sessions, {})                                      # was: recorded as done with its events refused
        self.assertEqual(e.state.session_failures, {"2026-11-02": 1})


    def test_a_crash_between_phases_resumes_without_filling_twice(self):
        data = tempfile.mkdtemp(prefix="redteam_data_")
        self.addCleanup(shutil.rmtree, data, True)
        P3.make_data_root(data, phase_rows(), D(2026, 11, 5))
        e = self.engine(init_at=at(D(2026, 11, 2), 8, 0))
        rt = ForwardRuntime(e, data)
        real = e.bars.run_intra

        def die_on_testthin(ev, prev):
            if ev.instrument_id == "TESTTHIN" and ev.ts.date() == D(2026, 11, 4):
                raise RuntimeError("crash in TESTTHIN's inside phase, after every open and TESTCO's inside")
            return real(ev, prev)

        with mock.patch.object(e.bars, "run_intra", side_effect=die_on_testthin):
            out, notes = rt.run_pending()
        self.assertEqual([r["session"] for r in out], ["2026-11-02", "2026-11-03"])
        stages = {eid: sorted(st) for eid, st in e.state.incomplete.items()}
        self.assertEqual(stages, {"replay:TESTCO:2026-11-04:BAR": ["executed", "opened"], "replay:TESTTHIN:2026-11-04:BAR": ["opened"]})
        buys = len(self.fills(e, "BUY"))
        self.assertEqual(buys, 2)                                                   # both opens filled before the crash
        e = self.restart(e)
        out, notes = ForwardRuntime(e, data).run_pending()
        self.assertEqual([r["session"] for r in out], ["2026-11-04", "2026-11-05"], notes)
        self.assertEqual(len(self.fills(e, "BUY")), buys)                          # no open phase ran twice
        self.assertEqual(e.state.incomplete, {})
        self.assertEqual({k: v["qty"] for k, v in e.broker.state.open_positions().items()}, {"TESTCO": 50, "TESTTHIN": 50})
        self.assertTrue(all(r["reconciliation"]["clean"] for r in out))


def phase_rows():
    """TESTCO and TESTTHIN as NSE rows: both signal at 11-03's close and fill at 11-04's open; on 11-05 TESTTHIN opens
    where it was and closes far lower (above its stop), TESTCO's second entry is working from 11-04's close? (no: the test
    strategy waits while it holds)."""
    rows = []
    for d, (o, h, l, c) in ((D(2026, 11, 2), (100.0, 100.8, 99.6, 100.5)), (D(2026, 11, 3), (100.6, 102.2, 100.4, 101.8)),
                            (D(2026, 11, 4), (101.9, 103.0, 101.5, 102.6)), (D(2026, 11, 5), (102.5, 103.0, 102.0, 102.8))):
        rows.append((d, "TESTCO", o, h, l, c, 20000))
        rows.append((d, "TESTTHIN", o, h, l, c, 20000))
    return rows


class PhaseOrder(Base):
    """A session is executed phase by phase: every open, then every bar's inside, then exits and strategies."""

    def test_a_loss_known_only_at_the_close_does_not_stop_an_entry_at_the_open(self):
        data = tempfile.mkdtemp(prefix="redteam_data_")
        self.addCleanup(shutil.rmtree, data, True)
        rows = [r for r in phase_rows() if r[1] == "TESTTHIN" or r[0] >= D(2026, 11, 4)]
        rows += [(D(2026, 11, 4), "TESTCO", 100.0, 100.8, 99.6, 100.5, 20000)]                    # below 101: no signal
        rows = [r for r in rows if not (r[1] == "TESTCO" and r[0] == D(2026, 11, 4) and r[5] == 102.6)]
        rows += [(D(2026, 11, 5), "TESTCO", 100.0, 102.2, 99.8, 101.8, 20000)]                    # signals at 11-05's close
        rows = [r for r in rows if not (r[1] == "TESTCO" and r[0] == D(2026, 11, 5) and r[5] == 102.8)]
        rows += [(D(2026, 11, 6), "TESTCO", 101.9, 103.0, 101.5, 102.6, 20000),                   # fills at 11-06's open
                 (D(2026, 11, 6), "TESTTHIN", 102.6, 102.7, 99.9, 99.95, 20000)]                 # TESTTHIN: fine at 09:15, a loss by 15:29
        P3.make_data_root(data, rows, D(2026, 11, 6))
        e = self.engine(init_at=at(D(2026, 11, 2), 8, 0))
        rt = ForwardRuntime(e, data)
        rt.run_pending(through=D(2026, 11, 5))
        self.assertEqual(self.held(e, "TESTTHIN"), 50)
        (entry,) = self.orders(e, role="entry", instrument_id="TESTCO")
        self.assertEqual(entry.state, "SUBMITTED")
        e.broker.limits["daily_loss_pct"] = 0.05                                   # Rs 50: the close (about -Rs 70 net) breaches it, the open does not
        out, notes = rt.run_pending()
        self.assertEqual([r["session"] for r in out], ["2026-11-06"], notes)
        self.assertEqual((entry.state, entry.filled), ("FILLED", 50))              # was: cancelled by a kill computed from the close
        (f,) = [x for x in self.fills(e, "BUY") if x["instrument"] == "TESTCO"]
        self.assertEqual(f["quote_ts"][11:16], "09:15")
        self.assertIn("today's loss", e.broker.state.kill_reason)                  # the kill comes at the close, as it should
        kill_at = [x for x in e.broker.ledger.events("kill_engaged")][-1]["at"]
        self.assertGreater(kill_at, f["quote_ts"])

    def two_names(self, held, new, d4_new, order_type="MARKET"):
        """held signals at 11-02's close and fills on 11-03; new signals at 11-04's close (101.8) and acts on 11-05."""
        D1, D2, D3, D4 = D(2026, 11, 2), D(2026, 11, 3), D(2026, 11, 4), D(2026, 11, 5)
        rows = [(D1, held, 100.6, 102.2, 100.4, 101.8, 20000), (D1, new, 100.0, 100.8, 99.6, 100.5, 20000),
                (D2, held, 101.7, 103.0, 101.5, 102.6, 20000), (D2, new, 100.0, 100.8, 99.6, 100.5, 20000),
                (D3, held, 102.5, 103.0, 102.0, 102.8, 20000), (D3, new, 100.6, 102.2, 100.4, 101.8, 20000),
                (D4, held, 102.5, 103.0, 102.0, 102.8, 20000), (D4, new) + d4_new + (20000,)]
        data = tempfile.mkdtemp(prefix="redteam_data_")
        self.addCleanup(shutil.rmtree, data, True)
        P3.make_data_root(data, rows, D4)
        home = tempfile.mkdtemp(prefix="redteam_")
        self.addCleanup(shutil.rmtree, home, True)
        cfg = copy.deepcopy(self.cfg)
        cfg["strategies"][0]["instruments"] = [held, new]
        cfg["strategies"][0]["params"]["order_type"] = order_type

        def open_engine(first):
            e = Engine(home, cfg, SimClock())
            self.addCleanup(e.broker.ledger.close)
            if first:
                e.init_capital(100000.0, at(D1, 8, 0))
            e.start("forward")
            e.sectors.update({held: "TEST", new: "TEST"})
            return e
        return open_engine, data

    def test_a_limit_entry_reached_inside_the_bar_does_not_depend_on_symbol_order(self):
        got = []
        for held, new in (("TESTZ", "TESTA"), ("TESTA", "TESTZ")):
            open_engine, data = self.two_names(held, new, (102.5, 103.0, 101.0, 102.0), "LIMIT")   # opens above 101.80, the low reaches it
            e = open_engine(True)
            ForwardRuntime(e, data).run_pending()
            o = self.orders(e, role="entry", instrument_id=new)[0]
            got.append((o.state, o.filled))
        self.assertEqual(got, [("FILLED", 50), ("FILLED", 50)])                      # was: CANCELLED "missing input: equity" when held sorts later

    def test_a_session_resumed_after_a_restart_decides_as_an_uninterrupted_one(self):
        open_engine, data = self.two_names("TESTZ", "TESTA", (101.9, 103.0, 101.5, 102.6))
        e = open_engine(True)
        ForwardRuntime(e, data).run_pending(through=D(2026, 11, 3))
        with mock.patch.object(e, "_after_execution", side_effect=KeyboardInterrupt("killed at the start of the close pass")):
            with self.assertRaises(KeyboardInterrupt):
                ForwardRuntime(e, data).run_pending(through=D(2026, 11, 4))
        e.broker.ledger.close()
        e = open_engine(False)                                                       # a restart: no marks in memory
        ForwardRuntime(e, data).run_pending(through=D(2026, 11, 4))
        (o,) = self.orders(e, role="entry", instrument_id="TESTA")
        self.assertEqual(o.state, "SUBMITTED", o.reasons)                           # was: REJECTED "missing input: equity"
        self.assertEqual(e.state.incomplete, {})

    def test_a_recorded_signal_without_its_order_is_finished_on_a_retry_in_the_same_process(self):
        open_engine, data = self.two_names("TESTZ", "TESTA", (101.9, 103.0, 101.5, 102.6))
        e = open_engine(True)
        rt = ForwardRuntime(e, data)
        real, n = e.oms.create, {"k": 0}

        def once(*a, **k):
            n["k"] += 1
            if n["k"] == 1:
                raise RuntimeError("fails once, between the signal's record and its order")
            return real(*a, **k)

        with mock.patch.object(e.oms, "create", side_effect=once):
            out, notes = rt.run_pending(through=D(2026, 11, 2))
        self.assertEqual((out, len(e.state.signals), len(e.state.orders)), ([], 1, 0))
        out, notes = rt.run_pending(through=D(2026, 11, 2))                          # the next poll, no restart
        self.assertEqual([r["session"] for r in out], ["2026-11-02"])
        self.assertEqual((len(e.state.signals), len(e.state.orders)), (1, 1))       # was: suppressed as a duplicate, no order
        self.assertEqual(self.orders(e, role="entry")[0].state, "SUBMITTED")
        self.assertEqual(self.orders(e, role="entry")[0].signal_id, next(iter(e.state.signals)))

    def test_the_order_of_instruments_does_not_change_the_outcome(self):
        outcomes = []
        for names in (("TESTA", "TESTZ"), ("TESTZ", "TESTA")):                            # the held name sorts after, then before
            home = tempfile.mkdtemp(prefix="redteam_")
            self.addCleanup(shutil.rmtree, home, True)
            cfg = copy.deepcopy(self.cfg)
            cfg["strategies"][0]["instruments"] = list(names)
            held, new = names[1], names[0]
            e = Engine(home, cfg, SimClock())
            self.addCleanup(e.broker.ledger.close)
            e.init_capital(100000.0, at(D(2026, 11, 2), 8, 0))
            e.start("test")
            data = tempfile.mkdtemp(prefix="redteam_data_")
            self.addCleanup(shutil.rmtree, data, True)
            rows = []
            for d, (o, h, l, c), (o2, h2, l2, c2) in (
                    (D(2026, 11, 2), (100.0, 100.8, 99.6, 100.5), (100.0, 100.8, 99.6, 100.5)),
                    (D(2026, 11, 3), (100.6, 102.2, 100.4, 101.8), (100.0, 100.8, 99.6, 100.5)),
                    (D(2026, 11, 4), (101.9, 103.0, 101.5, 102.6), (100.6, 102.2, 100.4, 101.8)),
                    (D(2026, 11, 5), (102.5, 103.0, 102.0, 102.8), (101.9, 103.0, 101.5, 102.6))):
                rows += [(d, held, o, h, l, c, 20000), (d, new, o2, h2, l2, c2, 20000)]
            P3.make_data_root(data, rows, D(2026, 11, 5))
            with mock.patch.dict(e.sectors, {held: "TEST", new: "TEST"}):
                ForwardRuntime(e, data).run_pending()
            outcomes.append({("held" if k == held else "new"): v["qty"] for k, v in e.broker.state.open_positions().items()})
        self.assertEqual(outcomes, [{"held": 50, "new": 50}, {"held": 50, "new": 50}])


# ================================================================ 3. risk at the fill
class F3RiskAtTheFill(Base):
    def no_band(self, e):
        """The fill-time risk check on a gap far beyond the broker's protection band: the band itself is off here (with
        it, such a gap is a missed entry: test_a_gap_beyond_the_protection_band_is_a_missed_entry)."""
        e.broker.exec = dict(e.broker.exec, algo_market_protection={"enabled": False})
        return e

    def test_a_gap_beyond_the_protection_band_is_a_missed_entry(self):
        e = self.engine()
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5))
        r = e.process(bar(2, D(2026, 11, 17), 115.0, 116.0, 114.0, 115.5))          # +13 %, far beyond 1 % of 101.50
        self.assertEqual([x for x in r["fills"] if x["side"] == "BUY"], [])
        o = self.orders(e, role="entry")[0]                                         # the strategy may signal again at the close
        self.assertEqual((o.state, o.filled), ("CANCELLED", 0))
        self.assertIn("missed: opened 115.00, beyond the protection limit 102.52", " ".join(h["reason"] for h in o.history))
        self.assertEqual(self.held(e), 0)

    def test_the_audit_example_gap_up_keeps_the_approved_risk(self):
        e = self.no_band(self.engine())
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5))
        (o,) = self.orders(e, role="entry")
        approved = e.broker.state.orders[o.order_id]["order_risk"]
        self.assertEqual((o.ref_price, o.stop_loss), (101.5, 99.47))
        self.assertAlmostEqual(approved, 116.10, places=1)
        r = e.process(bar(2, D(2026, 11, 17), 115.0, 116.0, 114.0, 115.5))          # +13 %: fills at 115.10
        (f,) = [x for x in r["fills"] if x["side"] == "BUY"]
        self.assertEqual((f["price"], f["qty"]), (115.10, 50))
        (m,) = e.state.active_managed()
        self.assertEqual(m["stop"], 112.97)                                         # 115.00 - (101.50 - 99.47); was 99.47
        risk = f["qty"] * (f["price"] - m["stop"])
        self.assertAlmostEqual(risk, 106.5, places=2)                               # was Rs 781.50, 6.7 times the approved risk
        self.assertLessEqual(risk, approved)
        self.assertLessEqual(100 * risk / 100000.0, e.broker.limits["max_risk_per_trade_pct"])
        (stop,) = self.orders(e, condition="stop")
        self.assertEqual((stop.state, stop.trigger, stop.qty), ("SUBMITTED", 112.97, 50))
        self.assertEqual(e.broker.state.positions["TESTCO"]["stop"], 112.97)        # the broker's own risk view uses the same stop
        d = [x for x in e.state.decisions if x.get("layer") == "fill"][-1]
        self.assertEqual((d["approved"], d["planned_stop"], d["stop_loss"], d["fill_price"]), (True, 99.47, 112.97, 115.10))

    def test_an_entry_that_opens_at_or_below_its_planned_stop_is_cancelled(self):
        e = self.engine()
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5))
        r = e.process(bar(2, D(2026, 11, 17), 97.0, 100.5, 94.0, 100.0))            # opens below 99.47; was: filled at 97.08
        self.assertEqual(r["fills"], [])
        (o,) = self.orders(e, role="entry")
        self.assertEqual((o.state, o.filled), ("CANCELLED", 0))
        self.assertIn("at or below its planned stop", " ".join(h["reason"] for h in o.history))
        self.assertEqual(self.held(e), 0)
        self.assertEqual(e.state.active_managed(), [])

    def test_the_quantity_is_reduced_to_what_the_limits_allow_at_the_fill_price(self):
        self.cfg["risk"]["max_order_value"] = 5500.0                               # 50 x 101.50 = 5075 passes at the signal
        e = self.no_band(self.engine())
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5))
        self.assertEqual(self.orders(e, role="entry")[0].state, "SUBMITTED")
        r = e.process(bar(2, D(2026, 11, 17), 115.0, 116.0, 114.0, 115.5))          # 50 x 115.10 = 5755 would not
        (f,) = [x for x in r["fills"] if x["side"] == "BUY"]
        self.assertEqual(f["qty"], 47)                                              # 47 x 115.10 = 5409.70; 48 would be 5524.80
        (o,) = self.orders(e, role="entry")
        self.assertEqual((o.state, o.filled), ("CANCELLED", 47))                    # the rest is not wanted at this price
        self.assertIn("order value", " ".join(h["reason"] for h in o.history))
        (stop,) = self.orders(e, condition="stop")
        self.assertEqual((stop.qty, stop.state), (47, "SUBMITTED"))
        self.assertEqual(e.reconcile(), [])

    def test_the_broker_risk_per_trade_limit_binds_at_the_fill(self):
        e = self.engine()
        e.broker.limits["max_risk_per_trade_pct"] = 0.117                           # Rs 117: the approved 116.10 just passes
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5))
        self.assertEqual(self.orders(e, role="entry")[0].state, "SUBMITTED")
        e.broker.limits["max_risk_per_trade_pct"] = 0.05                            # Rs 50 by the time it fills
        r = e.process(bar(2, D(2026, 11, 17), 101.8, 103.0, 101.0, 102.5))
        (f,) = [x for x in r["fills"] if x["side"] == "BUY"]
        (m,) = e.state.active_managed()
        self.assertLess(f["qty"], 50)
        self.assertLessEqual(f["qty"] * (f["price"] - m["stop"]), 50.0)

    def test_an_entry_is_cancelled_when_nothing_passes_at_the_fill(self):
        e = self.engine()
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5))
        e.disable_strategy("engine_test_threshold", "operator: paused before the fill")
        r = e.process(bar(2, D(2026, 11, 17), 101.8, 103.0, 101.0, 102.5))
        self.assertEqual(r["fills"], [])
        o = self.orders(e, role="entry")[0]                                         # (the close signals again: refused, disabled)
        self.assertEqual((o.state, o.filled), ("CANCELLED", 0))
        self.assertIn("disabled", " ".join(h["reason"] for h in o.history))
        self.assertEqual(self.held(e), 0)
        self.assertEqual(self.fills(e), [])

    def test_a_normal_open_fills_in_full_with_the_stop_the_approved_distance_below_it(self):
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        (m,) = e.state.active_managed()
        self.assertEqual((self.held(e), m["stop"], m["initial_stop"]), (50, 99.77, 99.77))     # 101.80 - 2.03
        self.assertTrue(list(e.exits.view().values())[0]["protected"])


# ================================================================ 4. BAR and CLOSE
class Plan:
    def __init__(self, i, dist=10.0):
        self.stop_distance, self.target_r, self.max_bars = dist, None, None
        self.exit_fn = lambda j: j > i                                              # out on the first completed bar after the signal's


class StubStrategy:
    """Signals on every completed bar of a stock priced above 150 (BRKCO in the synthetic data); exits one bar later."""

    class definition:
        id, version, kind, timeframe, p = "rt_stub", "1", "per_stock", "daily", {}  # look-back: 50 sessions

    def prepare(self, bars, ctx):
        return {}

    def signal_at(self, i, bars, f, ctx):
        class S:
            reason = "always true above 150"
        return S() if bars[i]["c"] > 150 else None

    def exit_plan(self, i, bars, f, ctx):
        return Plan(i)


class ParityStrategy:
    """Uses the history and the context the way real strategies do: the close above its 20-session average, the Nifty
    market filter on, and a stop from the last 10 sessions' range. Every value depends on the bars and context given."""

    class definition:
        id, version, kind, timeframe, p = "rt_parity", "1", "per_stock", "daily", {"window": 20}   # look-back: 50 sessions

    def prepare(self, bars, ctx):
        return {"sma": [None if k < 19 else sum(b["c"] for b in bars[k - 19:k + 1]) / 20 for k in range(len(bars))]}

    def signal_at(self, i, bars, f, ctx):
        class S:
            reason = "close above its 20-session average, market up"
        up = (ctx.get("market_up") or {}).get(bars[i]["d"])
        return S() if up and f["sma"][i] is not None and bars[i]["c"] > f["sma"][i] else None

    def exit_plan(self, i, bars, f, ctx):
        w = bars[i - 9:i + 1]
        return Plan(i, round(max(b["h"] for b in w) - min(b["l"] for b in w), 4))


# The protocol's forward period starts 2026-11-02; a strategy's look-back (50 sessions here) fits only from mid-January 2027,
# beyond the calendar. These tests move the forward start to 2026-09-01 (and the holdout end to 2026-08-31) by wrapping the
# protocol's own periods: everything else (holdout guard, replay refusal, warm-up reads) works on those periods unchanged.
FWD0 = D(2026, 1, 19)          # 234 regular sessions to the year end: past the market filter's 200-session window too


def shifted_periods(real):
    def periods(protocol):
        p = real(protocol)
        last = FWD0 - dt.timedelta(days=1)
        return dict(p, holdout=(p["holdout"][0], last, last), forward=(FWD0,) + tuple(p["forward"][1:]))
    return periods


def long_forward_data(root, last=D(2026, 12, 31)):
    """BRKCO: development bars to 2025-10-31, POISON rows in the holdout, forward sessions from FWD0 on a wave; the Nifty
    rises throughout (index_eod.parquet: development + forward closes)."""
    import math
    import pyarrow as pa
    import pyarrow.parquet as pq
    rows = []
    dev = [D(2025, 1, 1) + dt.timedelta(days=k) for k in range((D(2025, 10, 31) - D(2025, 1, 1)).days + 1)]
    dev = [d for d in dev if d.weekday() < 5]
    for k, d in enumerate(dev[-175:]):
        c = 200 + 0.05 * k
        rows.append((d, "BRKCO", c, c + 1, c - 1, c, 900000))
    for d in [D(2025, 11, 3) + dt.timedelta(days=7 * k) for k in range(11)]:
        rows.append((d, "BRKCO", 99999.0, 99999.0, 99999.0, 99999.0, 1))
    fwd = cal.trading_days(FWD0, last)
    for k, d in enumerate(fwd):
        c = round(210 + 8 * math.sin(k / 3.0) + 0.1 * k, 2)
        o = round(c - 0.5 * math.cos(k), 2)
        rows.append((d, "BRKCO", o, round(max(o, c) + 1.5, 2), round(min(o, c) - 1.5, 2), c, 1200000))
    P3.make_data_root(root, rows, last)
    idx = [{"date": d, "symbol": "NIFTY", "close": 20000.0 + 5 * k} for k, d in enumerate(dev)] + \
          [{"date": d, "symbol": "NIFTY", "close": 22000.0 + 5 * k} for k, d in enumerate(fwd)]
    pq.write_table(pa.Table.from_pylist(idx), Path(root) / "processed" / "index_eod.parquet")
    return fwd


class F4BarAndClose(Base):
    def setUp(self):
        super().setUp()
        self.data = tempfile.mkdtemp(prefix="redteam_data_")
        self.addCleanup(shutil.rmtree, self.data, True)
        p = mock.patch.object(RD, "periods", shifted_periods(RD.periods))
        p.start()
        self.addCleanup(p.stop)
        self.fwd = long_forward_data(self.data)
        self.cfg["strategies"][0]["enabled"] = False                               # only the research stubs trade here
        self.cfg["paper_enabled"] = ["rt_stub"]
        p = mock.patch.dict(registry.REGISTRY, {"rt_stub@1": StubStrategy, "rt_parity@1": ParityStrategy})
        p.start()
        self.addCleanup(p.stop)

    def runtime(self, status, approved=("rt_stub",), shadow=False):
        e = Engine(self.home, self.cfg, SimClock(), status_fn=lambda sid: status if sid in approved else "REJECTED")
        self.addCleanup(e.broker.ledger.close)
        e.init_capital(100000.0, at(FWD0 - dt.timedelta(days=1), 8, 0))
        e.start("forward")
        e.sectors["BRKCO"] = "TEST INDUSTRY"                                       # the industry map is not in the synthetic data
        sh = None
        if shadow:
            self.cfg["shadow"].update(enabled=True, universe_size=5)
            sh = ShadowEvaluator(self.home, self.data, self.cfg, e.status_fn)
            self.addCleanup(sh.close)
        return e, ForwardRuntime(e, self.data, sh)

    def test_an_approved_strategy_signals_trades_and_exits_through_the_real_forward_runtime(self):
        e, rt = self.runtime("PAPER_APPROVED")
        self.assertIsInstance(e.strategies["rt_stub"], ST.RegistryDailyStrategy)
        out, notes = rt.run_pending()
        self.assertEqual(len(out), len(self.fwd), notes)
        # deferred, and said, until 51 forward sessions hold its 50-session look-back without the holdout gap
        first = next(k for k, r in enumerate(out) if r["signals"])
        self.assertEqual(out[first]["session"], str(self.fwd[50]))
        said = [s for s in e.state.suppressed if s["strategy"] == "rt_stub" and "evaluation deferred" in s["reason"]]
        self.assertTrue(any("crosses the holdout gap" in s["reason"] for s in said))
        self.assertEqual([(s["strategy"], s["instrument_id"], s["side"]) for s in out[first]["signals"]], [("rt_stub", "BRKCO", "BUY")])
        entries = self.orders(e, role="entry", strategy="rt_stub")                 # was: no signal at all on BAR events
        self.assertEqual((entries[0].state, entries[0].qty), ("FILLED", 50))       # 0.5 % of 1,00,000 / 10 a share
        gate = [d for d in e.state.decisions if d["order_id"] == entries[0].order_id]
        self.assertEqual([(d["layer"], d["approved"]) for d in gate][:2], [("engine", True), ("broker", True)])
        self.assertTrue(e.state.activation["rt_stub"]["active"])
        bars = {r["date"]: r for r in __import__("pyarrow.parquet", fromlist=["x"]).read_table(
            Path(self.data) / "processed" / "cash_eq_adjusted.parquet").to_pylist() if r["symbol"] == "BRKCO"}
        f = self.fills(e, "BUY")[0]
        o1 = bars[self.fwd[51]]["open"]
        # the next session's open, with BRKCO's own modelled spread (its median traded value, ~Rs 25 crore: fix plan B7)
        self.assertEqual(f["price"], ohlc.adverse(o1, "BUY", ohlc.with_spread(e.broker.exec, e.median_traded_value("BRKCO"))))
        self.assertAlmostEqual(f["stop_loss"], o1 - 10.0, places=2)                # the plan's distance below that open
        # the strategy's own exit rule fires on the completed bar after the signal's, and fills at the next open
        ex = self.orders(e, condition="strategy")
        self.assertEqual((ex[0].state, ex[0].qty), ("FILLED", 50))
        sell = self.fills(e, "SELL")[0]
        self.assertEqual(sell["price"], ohlc.adverse(bars[self.fwd[52]]["open"], "SELL",
                                                     ohlc.with_spread(e.broker.exec, e.median_traded_value("BRKCO"))))
        self.assertEqual(e.reconcile(), [])
        ids = [s["event_id"] for s in e.state.signals.values()]                    # one signal per completed session and instrument
        self.assertEqual(len(ids), len(set(ids)))

    def test_shadow_and_the_actual_path_evaluate_identical_histories_identically(self):
        self.cfg["paper_enabled"] = ["rt_parity"]
        e, rt = self.runtime("PAPER_APPROVED", approved=("rt_parity",), shadow=True)
        out, notes = rt.run_pending()
        self.assertEqual(len(out), len(self.fwd), notes)
        led = Ledger(str(Path(self.home) / "shadow" / "shadow_ledger.sqlite"))
        shadow = {ev["payload"]["session"]: ev["payload"] for ev in led.events("shadow_signal")
                  if ev["payload"]["strategy"] == "rt_parity"}
        led.close()
        actual = {s["ts"][:10]: s for s in e.state.signals.values() if s["strategy"] == "rt_parity"}
        gap = sorted(d for d, p in shadow.items() if p["lookback_crosses_holdout_gap"])
        clean = sorted(d for d, p in shadow.items() if not p["lookback_crosses_holdout_gap"])
        self.assertTrue(gap and clean, (gap, clean))                                # both kinds occur in this history
        self.assertTrue(len(actual) >= 2, actual)                                  # the market filter reached the actual path
        self.assertGreaterEqual(self.fwd.index(D.fromisoformat(clean[0])), 199)       # ... and only once its 200 sessions are forward
        self.assertTrue(any("market filter of 200 sessions crosses the holdout gap" in s["reason"] for s in e.state.suppressed))
        for d in gap:                                                              # a look-back across the hole: never acted on
            self.assertNotIn(d, actual)
        self.assertEqual(min(actual), clean[0])                                    # the first clean signal is the first actual one
        for d, s in actual.items():                                               # every actual signal is the shadow's, value for value
            p = shadow[d]
            self.assertFalse(p["lookback_crosses_holdout_gap"])
            self.assertAlmostEqual(s["stop_loss"], round(p["reference_price"] - p["risk"]["stop_distance"], 2), places=2)
            self.assertEqual(s["exit_spec"]["stop_distance"], p["risk"]["stop_distance"])
        held = {s["event_id"] for s in e.state.suppressed if s["strategy"] == "rt_parity" and "holding or ordering" in s["reason"]}
        for d in clean:                                                            # every clean shadow signal is actual, unless holding
            if d not in actual:
                self.assertIn("replay:BRKCO:%s:BAR" % d, held, d)
        # and both read one warm-up: the same cached development file
        self.assertEqual(len(list((Path(self.home) / "shadow").glob("warmup_*.parquet"))), 1)

    def test_the_shared_evaluation_defers_instead_of_bridging_the_gap(self):
        hist = W.bars_at({"X": [{"d": D(2025, 10, 30), "o": 1, "h": 1, "l": 1, "c": 1.0, "v": 1, "u": True, "rank": None}] * 60},
                         {"X": [{"d": FWD0 + dt.timedelta(days=k), "o": 1, "h": 1, "l": 1, "c": 1.0, "v": 1, "u": True, "rank": None}
                                for k in range(10)]})["X"]
        d = hist[-1]["d"]
        x = W.evaluate_per_stock(StubStrategy(), hist, d, {}, FWD0, evaluate_gap=False)
        self.assertEqual((x["status"], x["forward_bars"], x["forward_bars_needed"]), ("deferred_gap", 10, 51))
        self.assertEqual(W.evaluate_per_stock(StubStrategy(), hist, d, {}, FWD0)["gap"], True)   # shadow: evaluated and flagged
        self.assertEqual(W.evaluate_per_stock(StubStrategy(), hist[:30], d, {}, FWD0)["status"], "no_bar")
        self.assertEqual(W.evaluate_per_stock(StubStrategy(), hist[-30:], d, {}, FWD0)["status"], "insufficient")

    def test_an_unapproved_strategy_never_trades_even_when_listed(self):
        e, rt = self.runtime("REJECTED")
        self.assertNotIn("rt_stub", e.strategies)
        out, _ = rt.run_pending()
        self.assertEqual(len(out), len(self.fwd))
        self.assertEqual((len(e.state.signals), len(e.state.orders), self.fills(e)), (0, 0, []))
        sig = MD.Signal("rt_stub", "BRKCO", "BUY", "probe", at(D(2026, 11, 5)), "probe", stop_loss=200.0, qty=10, sector="TEST")
        o, _ = e.oms.create(at(D(2026, 11, 5)), sig, 10, ref_price=216.0)
        e._route(o, bar(9, D(2026, 11, 5), 215, 217, 214, 216, sym="BRKCO"), at(D(2026, 11, 5)))
        self.assertEqual(o.state, "REJECTED")
        self.assertNotIn(o.order_id, e.broker.state.orders)

    def test_the_two_representations_of_one_session_are_evaluated_once(self):
        d0 = D(2026, 9, 1)
        hist = [{"d": d0 + dt.timedelta(days=k), "o": 200, "h": 202, "l": 199, "c": 201.0, "v": 1, "u": True, "rank": None}
                for k in range(60)]
        s = ST.RegistryDailyStrategy({"id": "rt_stub", "instruments": None}, StubStrategy(), {"AAA": hist}, forward_from=d0)

        class Ctx:
            def held(self, a, b):
                return 0

            def working(self, a, b):
                return []
        d = D(2026, 11, 16)
        b = bar(1, d, 200.0, 202.0, 199.0, 201.0, sym="AAA")
        c = MD.MarketEvent("c1", "controlled", "AAA", "CLOSE", at(d), 201.0, 20000, open=200.0, high=202.0, low=199.0)
        self.assertEqual(len(s.evaluate(b, Ctx())[0]), 1)
        self.assertEqual(len(s.evaluate(b, Ctx())[0]), 1)                           # the same event again (a resume): the same signal
        self.assertEqual(s.evaluate(c, Ctx()), ([], []))                            # the other representation: nothing more
        self.assertEqual(len(s.bars["AAA"]), 61)                                    # and the bar is in the history once
        self.assertEqual(s.evaluate(MD.MarketEvent("o", "controlled", "AAA", "OPEN", at(d, 9, 15), 200.0), Ctx()), ([], []))
        # the engine refuses the second representation outright (same instrument, same time)
        e = self.engine()
        e.process(bar(1, d, 100.0, 102.0, 99.5, 101.5))
        r = e.process(MD.MarketEvent("c1", "controlled", "TESTCO", "CLOSE", at(d), 101.5, 20000, open=100.0, high=102.0, low=99.5))
        self.assertTrue(r["reason"].startswith("out of order"))
        self.assertEqual(len(e.state.events), 1)

    def test_the_exit_rule_sees_the_completed_bar_before_the_strategies_run(self):
        s = ST.RegistryDailyStrategy({"id": "rt_stub", "instruments": None}, StubStrategy(),
                                     {"AAA": [{"d": D(2026, 11, 13), "o": 200, "h": 202, "l": 199, "c": 201.0, "v": 1, "u": True, "rank": None}]},
                                     forward_from=D(2026, 11, 2))
        m = {"signal_date": "2026-11-13"}
        self.assertTrue(s.exit_due(m, bar(1, D(2026, 11, 16), 200.0, 202.0, 199.0, 201.0, sym="AAA")))    # was: always False
        self.assertFalse(s.exit_due(m, MD.MarketEvent("o", "controlled", "AAA", "OPEN", at(D(2026, 11, 17), 9, 15), 200.0)))

    def test_the_market_filter_window_is_part_of_the_look_back(self):
        def series(n_fwd):
            dev = [{"d": D(2025, 1, 1) + dt.timedelta(days=k), "c": 100.0} for k in range(250)]
            fwd = [{"d": FWD0 + dt.timedelta(days=k), "c": 120.0 + 0.1 * k} for k in range(n_fwd)]
            bars = [dict(b, o=b["c"], h=b["c"] + 1, l=b["c"] - 1, v=1, u=True, rank=None) for b in dev[-60:] + fwd]
            return bars, W.context(dev + fwd), fwd[-1]["d"]
        bars, ctx, d = series(96)                                                   # the stock's 50-session look-back is clean ...
        self.assertFalse(W.gap_in_lookback(bars[-55:], 54, 50, FWD0))
        x = W.evaluate_per_stock(ParityStrategy(), bars, d, ctx, FWD0)              # ... the filter's 200 sessions are not
        self.assertEqual((x["status"], x["gap"]), ("evaluated", True))             # shadow: flagged (was: clean, "qualifying")
        y = W.evaluate_per_stock(ParityStrategy(), bars, d, ctx, FWD0, evaluate_gap=False)
        self.assertEqual((y["status"], y["what"], y["forward_bars"], y["forward_bars_needed"]), ("deferred_gap", "market filter", 96, 200))
        z = W.evaluate_per_stock(StubStrategy(), bars, d, ctx, FWD0)                # a strategy that never asks the filter: unaffected
        self.assertEqual((z["status"], z["gap"]), ("evaluated", False))
        bars, ctx, d = series(200)
        self.assertEqual(W.evaluate_per_stock(ParityStrategy(), bars, d, ctx, FWD0)["gap"], False)


# ================================================================ 5. catch-up sessions
class F5CatchUp(Base):
    def test_sessions_before_a_wall_clock_stamp_are_processed_not_refused(self):
        data = tempfile.mkdtemp(prefix="redteam_data_")
        self.addCleanup(shutil.rmtree, data, True)
        P3.make_data_root(data, [r for r in P3.synthetic_rows() if r[0] <= P3.FORWARD[3]], P3.FORWARD[3])
        e0 = Engine(self.home, self.cfg, SimClock())
        e0.init_capital(100000.0, dt.datetime(2026, 11, 13, 20, 50, tzinfo=IST))   # the account is opened AFTER the sessions
        e0.kill("operator check", dt.datetime(2026, 11, 13, 20, 51, tzinfo=IST))   # and an operator stamps the ledger again
        self.assertEqual(e0.resume("operator check done", dt.datetime(2026, 11, 13, 20, 52, tzinfo=IST)), [])
        e0.broker.ledger.close()
        svc = SV.Service(self.home, self.cfg, mode="forward", clock=SimClock())
        reason, reports = svc.run_forward(data, once=True)
        e = svc.engine
        self.addCleanup(e.broker.ledger.close)
        self.assertEqual([r["session"] for r in reports], ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"])
        self.assertTrue(all(r["events"]["accepted"] == 1 and r["events"]["refused"] == 0 for r in reports))   # was: all refused as stale
        self.assertEqual(e.state.rejected_events, 0)
        self.assertEqual(self.held(e), 50)                                          # 11-03's signal filled at 11-04's open
        (f,) = self.fills(e, "BUY")
        self.assertEqual(f["quote_ts"][:16], "2026-11-04T09:15")                    # stamped with the session's own time

    def test_a_genuinely_out_of_order_event_is_still_refused(self):
        e = self.engine()
        e.process(bar(2, D(2026, 11, 17), 100.0, 100.5, 99.5, 100.0))
        r = e.process(bar(1, D(2026, 11, 16), 100.0, 100.5, 99.5, 100.0))
        self.assertFalse(r["accepted"])
        self.assertTrue(r["reason"].startswith("out of order"))
        # and a running engine on the wall clock still refuses a delayed event
        r = e.process(bar(3, D(2026, 11, 18), 100.0, 100.5, 99.5, 100.0), now=at(D(2026, 11, 18), 15, 40))
        self.assertTrue(r["reason"].startswith("stale"))


# ================================================================ 6. symbol order
class F6SymbolOrder(Base):
    def hold_testthin(self, e):
        d1, d2 = D(2026, 11, 16), D(2026, 11, 17)
        for d, c in ((d1, 102.0), (d2, 102.5)):
            evs = [bar(d.day, d, 99.0, 100.5, 98.5, 100.0), bar(d.day, d, 100.0, 103.0, 99.5, c, sym="TESTTHIN")]
            e.mark_session(evs)
            for ev in evs:
                e.process(ev)
        self.assertEqual({k: v["qty"] for k, v in e.broker.state.open_positions().items()}, {"TESTTHIN": 50})

    def test_an_entry_is_not_refused_because_a_held_symbol_sorts_later(self):
        e = self.engine()
        self.hold_testthin(e)
        d3 = D(2026, 11, 18)
        evs = [bar(18, d3, 100.0, 102.5, 99.5, 102.0), bar(18, d3, 102.4, 103.0, 102.0, 102.6, sym="TESTTHIN")]
        self.assertEqual(e.mark_session(evs), 1)                                    # what the forward runtime does before a session
        e.process(evs[0])                                                           # TESTCO signals before TESTTHIN's bar is processed
        (o,) = self.orders(e, role="entry", instrument_id="TESTCO")
        self.assertEqual(o.state, "SUBMITTED", o.reasons)                           # was: REJECTED "missing input: equity"

    def test_a_held_symbol_with_no_bar_still_blocks_new_risk(self):
        e = self.engine()
        self.hold_testthin(e)
        d3 = D(2026, 11, 18)
        evs = [bar(18, d3, 100.0, 102.5, 99.5, 102.0)]                              # TESTTHIN did not trade: no mark, equity unknown
        self.assertEqual(e.mark_session(evs), 0)
        e.process(evs[0])
        (o,) = self.orders(e, role="entry", instrument_id="TESTCO")
        self.assertEqual(o.state, "REJECTED")
        self.assertIn("missing input: equity", " ".join(o.reasons))


# ================================================================ 7. recovered approved orders
class F7RecoveredOrders(Base):
    def approved_unsent(self, e):
        ev1 = bar(1, D(2026, 11, 16), 99.0, 100.5, 98.5, 100.0)
        e.process(ev1)
        sig = MD.Signal("engine_test_threshold", "TESTCO", "BUY", ev1.event_id, ev1.ts, "probe", stop_loss=98.0, qty=50, test=True,
                        sector="TEST")
        now = e.clock.now()
        e.record(now, "engine_signal", **dict(sig.to_dict(), qty=50, routed="oms"))
        o, _ = e.oms.create(now, sig, 50, ref_price=100.0)
        e.oms.approve(now, o, ["probe"])                                            # what a crash just before the submit leaves
        return o.order_id

    def test_a_recovered_order_is_not_sent_after_its_strategy_was_disabled_and_a_limit_cut(self):
        e = self.engine()
        oid = self.approved_unsent(e)
        e = self.restart(e)
        e.disable_strategy("engine_test_threshold", "operator disabled it while the engine was down")
        self.cfg["risk"]["max_order_qty"] = 10
        e.process(bar(2, D(2026, 11, 17), 99.0, 100.5, 98.5, 100.0))
        o = e.state.orders[oid]
        self.assertEqual(o.state, "REJECTED")                                       # was: SUBMITTED
        self.assertNotIn(oid, e.broker.state.orders)
        why = " ".join(o.reasons)
        self.assertIn("disabled", why)
        self.assertIn("over the limit 10", why)

    def test_a_recovered_order_that_still_passes_is_sent(self):
        e = self.engine()
        oid = self.approved_unsent(e)
        e = self.restart(e)
        e.process(bar(2, D(2026, 11, 17), 99.0, 100.5, 98.5, 100.0))
        self.assertEqual(e.state.orders[oid].state, "SUBMITTED")
        self.assertEqual([d.get("recheck") for d in e.state.decisions if d["order_id"] == oid and d["layer"] == "engine"], [True])

    def test_completed_fills_are_never_undone(self):
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        e = self.restart(e)
        e.disable_strategy("engine_test_threshold", "operator")
        e.process(bar(3, D(2026, 11, 18), 102.5, 103.0, 102.0, 102.8))
        (o,) = self.orders(e, role="entry")
        self.assertEqual((o.state, o.filled), ("FILLED", 50))
        self.assertEqual(self.held(e), 50)
        self.assertTrue(list(e.exits.view().values())[0]["protected"])              # and the position stays managed


# ================================================================ 8. drawdown from the peak
class F8DrawdownFromThePeak(Base):
    def test_a_fall_from_the_equity_peak_engages_the_drawdown_limit(self):
        self.cfg["strategies"][0]["params"]["qty"] = 190
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))                            # 190 shares at about 101.89
        up = bar(3, D(2026, 11, 18), 255.0, 262.0, 254.0, 260.0)
        e.mark_session([up])
        e.process(up)
        self.assertIsNone(e.broker.state.kill_reason)
        self.assertEqual(e.broker.state.peak, 100000.0)                             # not yet recorded
        e.close_session(up.ts)                                                      # what the forward runtime does after a session
        peak = e.broker.state.peak
        self.assertAlmostEqual(peak, e.broker.equity(up.ts), places=2)
        self.assertGreater(peak, 130000.0)
        e = self.restart(e)
        self.assertEqual(e.broker.state.peak, peak)                                 # the peak is on the ledger
        down = bar(4, D(2026, 11, 19), 128.6, 129.0, 127.0, 128.0)
        e.mark_session([down])
        e.process(down)
        eq = e.broker.equity(down.ts)
        self.assertGreater(eq, 100000.0)                                            # above starting capital: the old measure saw no drawdown
        kill = e.broker.state.kill_reason
        self.assertIsNotNone(kill)                                                  # was: no kill switch at all
        self.assertIn("from the equity peak %.2f" % peak, kill)
        fall = 100 * (peak - eq) / peak
        self.assertTrue(18.5 < fall < 20.0, fall)                                   # about 19 % peak to trough (25 % of capital)
        problems = e.resume("try to release", down.ts)
        self.assertTrue(any("drawdown" in p for p in problems))                     # resume uses the same peak
        self.assertIsNotNone(e.broker.state.kill_reason)

    def test_the_peak_never_falls_and_needs_fresh_marks(self):
        self.cfg["strategies"][0]["params"]["qty"] = 190
        e = self.engine()
        self.enter(e, D(2026, 11, 16), D(2026, 11, 17))
        up = bar(3, D(2026, 11, 18), 110.0, 112.0, 109.0, 111.0)
        e.mark_session([up])
        e.process(up)
        e.close_session(up.ts)
        peak = e.broker.state.peak
        self.assertGreater(peak, 100000.0)
        lower = bar(4, D(2026, 11, 19), 108.0, 109.0, 107.0, 108.0)
        e.mark_session([lower])
        e.process(lower)
        self.assertIsNone(e.close_session(lower.ts))
        self.assertEqual(e.broker.state.peak, peak)
        self.assertIsNone(e.close_session(at(D(2026, 11, 20))))                     # no fresh mark that day: no valuation, no peak


# ================================================================ 9. one liquidity budget per bar
class F9LiquidityPerBar(Base):
    def test_an_entry_and_a_stop_share_one_budget(self):
        e = self.engine()
        e.broker.limits["max_participation_pct"] = 100.0                           # test only: let a 50-share order rest on a thin name
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5, v=400))       # budget of the next bar: 40
        r = e.process(bar(2, D(2026, 11, 17), 101.8, 103.0, 101.0, 102.5, v=300))   # 40 of 50 fill; the next bar's budget: 30
        self.assertEqual(sum(f["qty"] for f in r["fills"]), 40)
        (entry,) = self.orders(e, role="entry")
        self.assertEqual((entry.state, entry.filled), ("PARTIALLY_FILLED", 40))
        ev = bar(3, D(2026, 11, 18), 101.0, 101.5, 99.0, 99.4, v=300)               # the rest of the entry at the open, then the low hits the stop
        r = e.process(ev)
        tagged = [f for f in self.fills(e) if f.get("bar_event") == ev.event_id]
        self.assertEqual([(f["side"], f["qty"]) for f in tagged], [("BUY", 10), ("SELL", 20)])
        self.assertEqual(sum(f["qty"] for f in tagged), 30)                         # was 10 + 30 = 40, over the 30 budget
        self.assertEqual(self.held(e), 30)
        (stop,) = self.orders(e, condition="stop")
        self.assertEqual((stop.state, stop.qty - stop.filled), ("PARTIALLY_FILLED", 30))   # the rest keeps resting
        (v,) = e.exits.view().values()
        self.assertTrue(any(a.get("escalation") == "liquidity" for a in v["alerts"]))       # and the shortfall is said
        self.assertEqual(monitor(e)["health"], "degraded")
        self.assertEqual(e.reconcile(), [])

    def test_exits_come_before_entries_and_a_gapped_stop_is_not_filled_twice(self):
        e = self.engine()
        e.broker.limits["max_participation_pct"] = 100.0
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5, v=400))
        e.process(bar(2, D(2026, 11, 17), 101.8, 103.0, 101.0, 102.5, v=300))       # holding 40, 10 of the entry still working
        ev = bar(3, D(2026, 11, 18), 97.0, 98.0, 95.0, 96.0, v=300)                 # gaps through the stop; budget 30
        e.process(ev)
        tagged = [f for f in self.fills(e) if f.get("bar_event") == ev.event_id]
        self.assertEqual([(f["side"], f["qty"]) for f in tagged], [("SELL", 30)])   # was 30 at the open and 10 more inside the bar
        self.assertEqual(self.held(e), 10)
        (entry,) = self.orders(e, role="entry")
        self.assertEqual((entry.state, entry.filled), ("CANCELLED", 40))            # the rest of the entry does not buy below the stop


# ================================================================ 10. retries counted in sessions
class F10RetriesInSessions(Base):
    def refused_time_exit(self):
        e = self.engine(max_hold_sessions=1)
        self.enter(e, D(2026, 11, 25), D(2026, 11, 26))                            # Wednesday, Thursday
        self.cfg["risk"]["max_order_qty"] = 10
        e.process(bar(3, D(2026, 11, 27), 102.5, 103.0, 102.0, 102.8))             # Friday: the time exit is refused
        self.assertEqual([o.state for o in self.orders(e, condition="time")], ["REJECTED"])
        return e

    def test_the_next_session_four_calendar_days_later_retries(self):
        e = self.refused_time_exit()
        self.cfg["risk"]["max_order_qty"] = 1000
        e = self.restart(e)                                                         # the retry state is derived from the ledger
        e.process(bar(4, D(2026, 12, 1), 102.5, 103.0, 102.0, 102.8))              # Tuesday: one session later, four days later
        self.assertEqual([o.state for o in self.orders(e, condition="time")], ["REJECTED", "SUBMITTED"])   # was: exhausted, kill switch
        self.assertIsNone(e.broker.state.kill_reason)
        (m,) = e.state.active_managed()
        self.assertFalse(m.get("unresolved_exit"))
        e.process(bar(5, D(2026, 12, 2), 102.6, 103.0, 102.0, 102.8))
        self.assertEqual(self.held(e), 0)

    def test_one_attempt_a_session_then_exhausted_with_the_stop_still_resting(self):
        e = self.refused_time_exit()
        (stop,) = self.orders(e, condition="stop")
        r = e.process(bar(3, D(2026, 11, 27), 102.5, 103.0, 102.0, 102.8))         # the same session again: a duplicate, no second attempt
        self.assertFalse(r["accepted"])
        e.process(bar(4, D(2026, 12, 1), 102.5, 103.0, 102.0, 102.8))
        (m,) = e.state.active_managed()
        info = m["retries"]["time"]                                                 # what the policy knew when it allowed the 2nd attempt
        self.assertEqual((info["status"], info["clock"], info["attempts_failed"], info["sessions_since_first"]),
                         ("retrying", "sessions", 1, 1))
        e.process(bar(5, D(2026, 12, 2), 102.5, 103.0, 102.0, 102.8))
        self.assertEqual([o.state for o in self.orders(e, condition="time")], ["REJECTED"] * 3)
        self.assertIsNone(e.broker.state.kill_reason)                               # the third failure is seen on the next session
        e.process(bar(6, D(2026, 12, 3), 102.5, 103.0, 102.0, 102.8))
        self.assertEqual(len(self.orders(e, condition="time")), 3)                  # nothing more is tried
        self.assertIn("retry budget exhausted", e.broker.state.kill_reason)
        (m,) = e.state.active_managed()
        self.assertTrue(m["unresolved_exit"])
        self.assertEqual((stop.state, stop.qty), ("SUBMITTED", 50))                 # the protective stop never left
        self.assertTrue(list(e.exits.view().values())[0]["protected"])

    def test_the_age_limit_is_counted_in_sessions_of_the_instrument(self):
        self.cfg["exits"]["retry"]["max_attempts"] = 10
        self.cfg["exits"]["retry"]["max_age_sessions"] = 2
        e = self.refused_time_exit()
        for n, d in enumerate((D(2026, 12, 1), D(2026, 12, 2)), 4):                # two sessions after the first failure: still trying
            e.process(bar(n, d, 102.5, 103.0, 102.0, 102.8))
        self.assertIsNone(e.broker.state.kill_reason)
        self.assertEqual(len(self.orders(e, condition="time")), 3)
        e.process(bar(6, D(2026, 12, 3), 102.5, 103.0, 102.0, 102.8))              # the third: past max_age_sessions
        self.assertIn("retry budget exhausted", e.broker.state.kill_reason)
        self.assertEqual(len(self.orders(e, condition="time")), 3)

    def test_prints_keep_the_seconds_based_policy(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        r = P3.bounded_retry(d)
        self.assertEqual([x["attempts"] for x in r["timeline"]], [1, 1, 2, 2, 2, 3, 3])


# ================================================================ closure: no new risk while a position is unprotected
class UnprotectedGate(Base):
    D1, D2, D3, D4 = D(2026, 11, 16), D(2026, 11, 17), D(2026, 11, 18), D(2026, 11, 19)

    def flag(self, e, d, n=3):
        """TESTCO's stop is taken away and cannot be put back on d's bar: the position is flagged unprotected."""
        for o in self.orders(e, condition="stop", instrument_id="TESTCO"):
            if o.state == "SUBMITTED":
                e.oms.cancel(at(d, 9, 0), o, "test: the stop is taken away")
        with mock.patch.object(e.exits, "_ensure_stop", return_value=[]):
            e.process(bar(n, d, 102.5, 103.0, 102.0, 102.8))
        (m,) = e.state.active_managed("TESTCO")
        self.assertTrue(m["unprotected"])
        return m

    def test_new_entries_are_refused_while_a_position_is_unprotected(self):
        e = self.engine()
        self.enter(e, self.D1, self.D2)
        e.process(bar(2, self.D2, 100.0, 102.0, 99.5, 101.5, sym="TESTTHIN"))      # a TESTTHIN entry working before the flag
        (work,) = self.orders(e, role="entry", instrument_id="TESTTHIN")
        self.assertEqual(work.state, "SUBMITTED")
        m = self.flag(e, self.D3)
        e.process(bar(3, self.D3, 101.8, 103.0, 101.0, 102.5, sym="TESTTHIN"))
        self.assertEqual((work.state, work.filled), ("CANCELLED", 0))                # not filled at the open: it would add risk
        self.assertIn("no working protective exit", " ".join(h["reason"] for h in work.history))
        new = [o for o in self.orders(e, role="entry", instrument_id="TESTTHIN") if o is not work]
        self.assertEqual([o.state for o in new], ["REJECTED"])                       # and the next signal is refused outright
        self.assertIn("no new risk while a position has no working protective exit: %s" % m["position_id"], " ".join(new[0].reasons))
        self.assertEqual(self.held(e, "TESTTHIN"), 0)

    def test_exits_stay_permitted_and_existing_exits_are_untouched(self):
        e = self.engine(max_hold_sessions=2)
        e.process(bar(1, self.D1, 100.0, 102.0, 99.5, 101.5))
        e.process(bar(1, self.D1, 100.0, 102.0, 99.5, 101.5, sym="TESTTHIN"))
        e.process(bar(2, self.D2, 101.8, 103.0, 101.0, 102.5))
        e.process(bar(2, self.D2, 101.8, 103.0, 101.0, 102.5, sym="TESTTHIN"))
        (thin_stop,) = self.orders(e, condition="stop", instrument_id="TESTTHIN")
        self.flag(e, self.D3)
        self.assertEqual((thin_stop.state, thin_stop.qty), ("SUBMITTED", 50))       # the other position's stop: not touched
        e.process(bar(3, self.D3, 102.5, 103.0, 102.0, 102.8, sym="TESTTHIN"))
        self.assertEqual(thin_stop.state, "SUBMITTED")
        with mock.patch.object(e.exits, "_ensure_stop", return_value=[]):
            e.process(bar(4, self.D4, 102.5, 103.0, 102.0, 102.8))                  # TESTCO's time exit is due while it is flagged
        (t,) = self.orders(e, condition="time", instrument_id="TESTCO")
        self.assertEqual(t.state, "SUBMITTED", t.reasons)                          # a reducing exit passes the gate
        (m,) = e.state.active_managed("TESTCO")
        self.assertFalse(m["unprotected"])                                           # an exit is working: the flag clears
        e.process(bar(5, D(2026, 11, 20), 102.6, 103.0, 102.0, 102.8))
        self.assertEqual(self.held(e), 0)

    def test_the_gate_holds_across_a_restart_and_lifts_once_protected(self):
        e = self.engine()
        self.enter(e, self.D1, self.D2)
        m = self.flag(e, self.D3)
        e = self.restart(e)
        self.assertTrue(e.state.managed[m["position_id"]]["unprotected"])           # replayed from the ledger
        self.assertTrue(any("flagged unprotected" in a for a in e.state.recoveries[-1]["actions"]))
        e.process(bar(3, self.D3, 100.0, 102.0, 99.5, 101.5, sym="TESTTHIN"))     # before any TESTCO event
        (o,) = self.orders(e, role="entry", instrument_id="TESTTHIN")
        self.assertEqual(o.state, "REJECTED")
        self.assertIn("no working protective exit", " ".join(o.reasons))
        e.process(bar(4, self.D4, 102.5, 103.0, 102.0, 102.8))                      # TESTCO's stop goes back
        self.assertFalse(e.state.managed[m["position_id"]]["unprotected"])
        e.process(bar(4, self.D4, 100.0, 102.0, 99.5, 101.5, sym="TESTTHIN"))
        self.assertEqual([x.state for x in self.orders(e, role="entry", instrument_id="TESTTHIN")], ["REJECTED", "SUBMITTED"])


# ================================================================ safety model
class SafetyModel(Base):
    def test_a_dead_engines_lock_is_taken_over_and_a_live_one_is_not(self):
        lock = Path(self.home) / "engine.lock"
        lock.write_text(json.dumps({"pid": 32764, "started": 134390568006578203, "host": __import__("platform").node(),
                                    "at": "2026-11-13T15:20:01+00:00"}), encoding="utf-8")
        if RT._process_started(32764) is not None:
            self.skipTest("a process with the recorded pid happens to be running")
        self.assertIsNone(SV.lock_holder(self.home))
        a = RT.RunLock(lock)
        stale = a.acquire()
        self.assertIn("engine.lock.stale-", stale)
        self.assertEqual(json.loads(lock.read_text(encoding="utf-8"))["pid"], os.getpid())
        with self.assertRaises(RT.LockHeld):
            RT.RunLock(lock).acquire()
        a.release()
        self.assertFalse(lock.exists())

    def test_a_ledger_written_before_these_changes_replays_unchanged(self):
        e = self.engine()
        now = at(D(2026, 11, 16))
        e.record(now, "engine_market_event", event_id="old-1", source="replay", instrument_id="TESTCO", event_kind="BAR",
                 ts=now.isoformat(), price=100.0, volume=20000, open=99.0, high=101.0, low=98.5, sector="TEST")   # no completion marker
        e = self.restart(e)
        self.assertEqual(e.state.incomplete, {})                                    # an older event is complete, never "resumed"
        ev = MD.MarketEvent("old-1", "replay", "TESTCO", "BAR", now, 100.0, 20000, open=99.0, high=101.0, low=98.5, sector="TEST")
        self.assertEqual(e.process(ev)["reason"], "duplicate event (already processed)")
        self.assertEqual(e.bar_volume["TESTCO"], 20000)

    def test_live_trading_stays_disabled_and_no_network_code_was_added(self):
        self.assertFalse(safety.LIVE_TRADING_ENABLED)
        for name in ("engine", "bars", "exits", "sessions", "strategies", "oms", "risk", "exposure", "state", "service"):
            src = Path(ROOT, "india_quant", "engine", name + ".py").read_text(encoding="utf-8")
            for word in ("import requests", "urllib", "http.client", "import socket", "kiteconnect", "websocket"):
                self.assertNotIn(word, src, "%s in engine/%s.py" % (word, name))
        src = Path(ROOT, "india_quant", "paper", "broker.py").read_text(encoding="utf-8")
        self.assertNotIn("urllib", src)
        self.assertIn("LIVE_TRADING_ENABLED", src)

    def test_no_strategy_is_approved_or_enabled_by_the_shipped_configuration(self):
        from india_quant.engine import activation as A
        cfg = load_config()
        t = A.evaluate(cfg)
        self.assertEqual(cfg["paper_enabled"], [])
        self.assertEqual([k for k, v in t.items() if v["active"]], [])


if __name__ == "__main__":
    unittest.main()
