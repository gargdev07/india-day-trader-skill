"""Phase 2 of the paper engine: exit management, unified exposure reservations, the forward session runtime and monitoring.
Every scenario runs the real components (india_quant.engine.demo_exits)."""

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from india_quant.engine import demo_exits as X  # noqa: E402
from india_quant.engine import exposure as XP  # noqa: E402
from india_quant.engine.demo import at, ev  # noqa: E402
from india_quant.engine.sessions import monitor  # noqa: E402


def exits(r, condition=None):
    return [o for o in r["orders"] if o["role"] == "exit" and (condition is None or o["condition"] == condition)]


class Scenarios(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_every_filled_entry_gets_a_policy_and_a_resting_protective_stop(self):
        r = X.restart_with_stop(self.root)
        stop = [o for o in r["before_restart"] if o["condition"] == "stop"]
        self.assertEqual([(o["type"], o["side"], o["qty"], o["trigger"], o["state"]) for o in stop], [("STOP", "SELL", 50, 99.47, "SUBMITTED")])
        (m,) = r["managed"].values()
        self.assertEqual((m["source"], m["initial_stop"]), ("entry signal", 99.47))

    def test_entry_then_strategy_exit(self):
        r = X.strategy_exit(self.root)
        self.assertEqual([(o["condition"], o["state"]) for o in exits(r)], [("stop", "CANCELLED"), ("strategy", "FILLED")])
        self.assertEqual(r["positions"], {})
        (m,) = r["managed"].values()
        self.assertEqual((m["status"], m["close_reason"]), ("closed", "strategy"))
        self.assertEqual(r["reconcile"], [])

    def test_stop_loss_execution(self):
        r = X.stop_loss(self.root)
        (s,) = exits(r, "stop")
        self.assertEqual((s["trigger"], s["state"], s["filled"]), (100.48, "FILLED", 50))
        self.assertLess(s["avg"], s["trigger"])                                  # a stop fills at the market, never at the trigger
        self.assertEqual(r["positions"], {})
        self.assertEqual(list(r["managed"].values())[0]["close_reason"], "stop")

    def test_trailing_stop_moves_up_only_and_the_resting_order_follows(self):
        r = X.trailing(self.root)
        self.assertEqual(r["trail"], [[101.97], [102.96], [102.96]])            # 103 x 0.99, then 104 x 0.99, not lowered at 103.5
        self.assertEqual(r["resting_trigger_before_exit"], [102.96])
        (s,) = exits(r, "stop")
        self.assertEqual((s["trigger"], s["state"]), (102.96, "FILLED"))
        self.assertGreater(r["realized"], 0)                                     # the trail locked in a gain
        m = list(r["managed"].values())[0]
        self.assertEqual((m["initial_stop"], m["stop"], m["high_water"]), (99.47, 102.96, 104.0))

    def test_partial_exit_then_complete_exit(self):
        r = X.partial_then_full(self.root)
        self.assertEqual(r["after_partial"], {"held": 25, "stop_qty": [25]})      # the stop shrank with the position
        got = [(o["condition"], o["qty"], o["state"]) for o in exits(r)]
        self.assertIn(("partial-1", 25, "FILLED"), got)
        self.assertIn(("target", 25, "FILLED"), got)
        self.assertIn(("stop", 25, "CANCELLED"), got)
        m = list(r["managed"].values())[0]
        self.assertEqual((m["close_reason"], m["partials"][0]["done"]), ("target", True))
        self.assertEqual(r["reconcile"], [])

    def test_gap_through_the_stop_fills_at_the_market_and_is_recorded(self):
        r = X.gap_through_stop(self.root)
        (s,) = exits(r, "stop")
        self.assertEqual(s["trigger"], 99.47)
        self.assertLess(s["avg"], 95.0)
        (gap,) = list(r["managed"].values())[0]["gaps"]
        self.assertAlmostEqual(gap["gap"], 99.47 - s["avg"], places=2)
        self.assertGreater(gap["gap"], 4)

    def test_a_rejected_exit_is_retried_safely(self):
        r = X.rejected_exit_retry(self.root)
        self.assertEqual([s for _, s in r["attempts"]], ["REJECTED", "FILLED"])
        self.assertEqual(len({oid for oid, _ in r["attempts"]}), 2)               # a new id per attempt
        self.assertEqual(r["positions"], {})
        self.assertEqual(r["reconcile"], [])

    def test_concurrent_orders_reserve_exposure_and_duplicates_are_refused(self):
        r = X.reservations(self.root)
        state, reasons = r["second"]
        self.assertEqual(state, "REJECTED")
        self.assertTrue(any("exposure would be 10.2%" in x and "reserved by working orders" in x for x in reasons), reasons)
        self.assertEqual(r["duplicate_submit"], "DUPLICATE")
        self.assertEqual(r["during_partial"]["rows"], [["position", "TESTCO", 30, 3048.0], ["entry_reserved", "TESTCO", 20, 2030.0]]
                         if isinstance(r["during_partial"]["rows"][0], list) else
                         [("position", "TESTCO", 30, 3048.0), ("entry_reserved", "TESTCO", 20, 2030.0)])
        self.assertEqual([tuple(x) for x in r["after_fill"]], [("position", "TESTCO", 50)])

    def test_restart_with_an_open_position_and_a_resting_stop(self):
        r = X.restart_with_stop(self.root)
        self.assertTrue(any("still working" in a for a in r["recovery"]["actions"]))
        self.assertTrue(any("protective exit working" in a for a in r["recovery"]["actions"]))
        self.assertEqual(r["recovery"]["reconcile_problems"], [])
        self.assertEqual(r["stop_orders"], 1)                                    # no second stop after the restart
        (s,) = exits(r, "stop")
        self.assertEqual((s["state"], s["filled"]), ("FILLED", 50))
        self.assertEqual(r["positions"], {})

    def test_duplicate_exits_are_never_sent(self):
        r = X.duplicate_exit(self.root)
        self.assertIsNone(r["direct_second_call"])
        self.assertEqual(r["strategy_exit_orders"], 1)
        self.assertEqual(len(exits(r, "strategy")), 1)

    def test_the_kill_switch_blocks_entries_and_lets_exits_through(self):
        r = X.kill_allows_exits(self.root)
        self.assertEqual(r["entry_while_killed"][0][0], "REJECTED")
        self.assertIn("kill switch engaged", r["entry_while_killed"][0][1][0])
        self.assertEqual([o["state"] for o in exits(r, "strategy")], ["FILLED"])
        self.assertEqual(r["positions"], {})
        self.assertEqual(r["kill"], "demo: stop new risk")

    def test_forward_session_replay_and_reconciliation(self):
        r = X.forward_replay(self.root)
        self.assertEqual([s[0] for s in r["sessions"]], ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"])
        self.assertTrue(all(s[4] for s in r["sessions"]))                        # reconciliation clean every session
        self.assertEqual(r["sessions"][1][1], 1)                                 # the entry signal at 11-03's close
        self.assertEqual(r["sessions"][2][3], 1)                                 # filled at 11-04's close (never at 11-03)
        self.assertEqual(r["rerun"], 0)                                          # nothing processed twice
        self.assertEqual(r["next_run"], ["2026-11-06"])                          # a newly published session is picked up
        (s,) = exits(r, "stop")
        self.assertEqual((s["trigger"], s["state"]), (99.86, "FILLED"))            # the approved distance (101.80 - 99.76) below the 101.90 open it filled at, not below the signal close
        self.assertEqual(s["avg"], 99.22)                                         # 11-05 opened at 99.30, below the stop: filled AT THAT OPEN less the adverse cost (phase 3 daily-bar model)
        self.assertEqual(r["reports"], ["2026-11-02.json", "2026-11-03.json", "2026-11-04.json", "2026-11-05.json", "2026-11-06.json"])
        self.assertEqual((r["latest_report_session"], r["latest_health"]), ("2026-11-06", "ok"))
        self.assertEqual(r["reconcile"], [])


class Runtime(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_no_session_before_the_forward_period_is_ever_read(self):
        import datetime as dt
        from india_quant.engine.engine import Engine, SimClock, load_config
        from india_quant.engine.sessions import ForwardRuntime
        data = Path(self.root) / "data"
        X.make_data_root(data, [(dt.date(2026, 10, 30), "TESTCO", 100.0, 101.0, 99.0, 100.5, 1000),
                                (dt.date(2026, 11, 2), "TESTCO", 100.0, 101.0, 99.0, 100.5, 1000)], dt.date(2026, 11, 2))
        e = Engine(Path(self.root) / "h", load_config(), SimClock())
        self.addCleanup(e.broker.ledger.close)
        days, _ = ForwardRuntime(e, data).pending()
        self.assertEqual(days, [dt.date(2026, 11, 2)])                            # 10-30 is holdout: never a session here

    def test_a_session_without_fresh_cash_data_waits(self):
        import datetime as dt
        from india_quant.engine.engine import Engine, SimClock, load_config
        from india_quant.engine.sessions import ForwardRuntime
        data = Path(self.root) / "data"
        X.make_data_root(data, [(dt.date(2026, 11, 2), "TESTCO", 100.0, 101.0, 99.0, 100.5, 1000)], dt.date(2026, 11, 2))
        man = json.loads((data / "processed" / "manifest.json").read_text())
        man["datasets"]["cash"] = "2026-10-30"
        (data / "processed" / "manifest.json").write_text(json.dumps(man))
        e = Engine(Path(self.root) / "h", load_config(), SimClock())
        self.addCleanup(e.broker.ledger.close)
        e.init_capital(100000.0, at(9, 0))
        r = ForwardRuntime(e, data).run_session(dt.date(2026, 11, 2))
        self.assertTrue(r["skipped"])
        self.assertFalse(e.state.sessions)

    def test_monitor_reports_health_exits_risk_and_recovery(self):
        from india_quant.engine.engine import Engine, SimClock
        e = Engine(Path(self.root) / "h", X._cfg(stop_pct=2.0), SimClock())
        self.addCleanup(e.broker.ledger.close)
        e.init_capital(100000.0, at(9, 0))
        e.start("test")
        X._buy(e)
        m = monitor(e)
        self.assertEqual(m["health"], "ok")
        (pid, pm), = m["managed_positions"].items()
        self.assertTrue(pm["protected"])
        self.assertEqual([x["condition"] for x in m["active_protective_exits"][pid]], ["stop"])
        self.assertEqual(m["risk_utilization"]["total_risk_limit_pct"], 3.0)
        self.assertGreater(m["risk_utilization"]["total_exposure_pct"], 5.0)
        self.assertIsNotNone(m["last_successful_recovery"])
        self.assertEqual(m["reconciliation"], {"clean": True, "problems": []})
        for k in ("last_processed_session", "data_freshness", "positions", "pending_orders", "pnl", "kill_switch"):
            self.assertIn(k, m)
        # a position whose stop is gone is reported, not hidden
        stop = [o for o in e.state.orders.values() if o.condition == "stop"][0]
        e.broker.cancel(stop.order_id, at(10, 0, 6), "test")
        e.oms.sync(at(10, 0, 6))
        self.assertEqual(monitor(e)["health"], "degraded")
        e.process(ev(3, 10, 0, 20, 101.7, 13000))                                # the next event re-places it
        self.assertEqual(monitor(e)["health"], "ok")

    def test_every_open_position_is_managed_even_one_the_engine_did_not_open(self):
        from india_quant.engine.engine import Engine, SimClock
        from india_quant.paper.models import Instrument, OrderRequest, Quote
        e = Engine(Path(self.root) / "h", X._cfg(stop_pct=2.0), SimClock())
        self.addCleanup(e.broker.ledger.close)
        e.init_capital(100000.0, at(9, 0))
        e.start("test")
        e.broker.on_quote(Quote("TESTCO", at(10, 0, 0), 100.0, volume=10000), at(10, 0, 0))
        e.broker.submit(OrderRequest("MANUAL-1", Instrument("TESTCO", "cash", sector="TEST"), "BUY", 10, product="CNC",
                                     stop_loss=98.0, strategy="manual"), at(10, 0, 0))
        e.broker.on_quote(Quote("TESTCO", at(10, 0, 5), 100.1, volume=12000), at(10, 0, 5))
        e.process(ev(3, 10, 0, 10, 100.2, 13000))
        (m,) = e.state.active_managed()
        self.assertEqual((m["source"], m["qty"]), ("engine default", 10))
        from india_quant.engine.exits import down
        self.assertEqual(m["stop"], down(m["avg"] * 0.95))                       # the engine default: 5 % below the fill average
        self.assertTrue([o for o in e.state.orders.values() if o.condition == "stop" and o.state == "SUBMITTED"])

    def test_reservations_follow_cancellations_and_rejections(self):
        from india_quant.engine.engine import Engine, SimClock
        e = Engine(Path(self.root) / "h", X._cfg(stop_pct=2.0), SimClock())
        self.addCleanup(e.broker.ledger.close)
        e.init_capital(100000.0, at(9, 0))
        e.start("test")
        e.process(ev(1, 10, 0, 0, 101.5, 10000))
        t, _ = XP.totals(e)
        self.assertAlmostEqual(t["reserved_value"], 50 * 101.5)
        (o,) = e.state.orders.values()
        e.oms.cancel(at(10, 0, 1), o, "test")
        t, _ = XP.totals(e)
        self.assertEqual(t["reserved_value"], 0.0)
        e.broker.ledger.close()
        e2 = Engine(Path(self.root) / "h", X._cfg(stop_pct=2.0), SimClock())       # after a restart: the same
        self.addCleanup(e2.broker.ledger.close)
        self.assertEqual(XP.totals(e2)[0]["reserved_value"], 0.0)


if __name__ == "__main__":
    unittest.main()
