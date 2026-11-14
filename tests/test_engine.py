"""The paper engine (india_quant.engine): models, the order state machine, the risk gate, strategies, event sources, the
service, and the end-to-end lifecycle with its failure scenarios (india_quant.engine.demo runs the real components)."""

import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from india_quant import calendar as cal  # noqa: E402
from india_quant.engine import demo, events as EV, models as MD, risk as RG, strategies as ST  # noqa: E402
from india_quant.engine.engine import Engine, SimClock, load_config  # noqa: E402
from india_quant.engine.service import Service, lock_holder, send_control  # noqa: E402
from india_quant.live import runtime as RT  # noqa: E402

at, ev = demo.at, demo.ev


class Tmp(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def engine(self, cfg=None, name="h"):
        e = demo._open(Path(self.root) / name, cfg)
        self.addCleanup(e.broker.ledger.close)
        e.start("test")
        return e


class Models(unittest.TestCase):
    def test_event_validation(self):
        good = ev(1, 10, 0, 0, 100.0, 10)
        self.assertIsNone(good.problem())
        for bad in (good.__class__(**dict(good.to_dict(), ts=dt.datetime(2026, 11, 16, 10))),
                    good.__class__(**dict(good.to_dict(), ts=good.ts, price=0.0)),
                    good.__class__(**dict(good.to_dict(), ts=good.ts, price=float("nan"))),
                    good.__class__(**dict(good.to_dict(), ts=good.ts, kind="TICK")),
                    good.__class__(**dict(good.to_dict(), ts=good.ts, volume=-1)),
                    good.__class__(**dict(good.to_dict(), ts=good.ts, high=99.0, low=98.0))):
            self.assertIsNotNone(bad.problem())
        self.assertEqual(MD.MarketEvent.from_dict(good.to_dict()), good)

    def test_signal_ids_are_deterministic_and_test_signals_marked(self):
        s1 = MD.Signal("x", "TESTCO", "BUY", "e1", at(10, 0), "r", test=True)
        s2 = MD.Signal("x", "TESTCO", "BUY", "e1", at(10, 5), "other reason", test=True)
        self.assertEqual(s1.signal_id, s2.signal_id)
        self.assertTrue(s1.signal_id.startswith("TEST-"))
        self.assertTrue(MD.Signal("x", "A", "BUY", "e1", at(10, 0), "r").signal_id.startswith("SIG-"))
        self.assertEqual(MD.order_id_for(s1.signal_id), "ORD-" + s1.signal_id)

    def test_the_state_machine_refuses_jumps(self):
        MD.check_transition(MD.CREATED, MD.RISK_APPROVED)
        MD.check_transition(MD.SUBMITTED, MD.PARTIALLY_FILLED)
        MD.check_transition(MD.CANCEL_PENDING, MD.CANCELLED)
        for old, new in ((MD.CREATED, MD.SUBMITTED), (MD.CREATED, MD.FILLED), (MD.FILLED, MD.SUBMITTED),
                         (MD.REJECTED, MD.RISK_APPROVED), (MD.CANCELLED, MD.FILLED), (MD.RISK_APPROVED, MD.FILLED)):
            with self.assertRaises(MD.InvalidTransition):
                MD.check_transition(old, new)
        self.assertEqual(set(MD.TERMINAL), {MD.FILLED, MD.REJECTED, MD.CANCELLED, MD.FAILED})
        for s in MD.TERMINAL:
            self.assertEqual(MD.TRANSITIONS[s], ())


class Lifecycle(Tmp):
    """The non-negotiable demonstration, steps 1-16, asserted."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        cls.r = demo.lifecycle(cls.dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def test_event_signal_risk_order_fill_position_cash(self):
        r = self.r
        self.assertEqual([x["accepted"] for x in r["events"]], [True, True, True])
        self.assertEqual(r["signal"]["side"], "BUY")
        self.assertTrue(r["signal"]["test"])
        (oid, o), = r["orders"].items()
        self.assertEqual(o["history"], ["CREATED", "RISK_APPROVED", "SUBMITTED", "FILLED"])
        self.assertEqual(r["events"][1]["orders"], {oid: "SUBMITTED"})              # submitted on the signal's event
        self.assertEqual(r["events"][1]["fills"], [])                               # never filled on it
        f = r["fill"]
        self.assertEqual((f["client_order_id"], f["qty"]), (oid, 50))
        self.assertGreater(f["price"], 101.6)                                     # paid the modelled spread and slippage
        self.assertGreater(f["costs"], 0)
        pos = r["after_first_run"]["positions"]["TESTCO"]
        self.assertEqual((pos["qty"], pos["avg"]), (50, f["price"]))
        self.assertAlmostEqual(r["after_first_run"]["cash"], round(100000 - 50 * f["price"] - f["costs"], 2), places=2)
        self.assertEqual(r["reconcile_first_run"], [])

    def test_the_ledger_records_the_whole_lifecycle(self):
        kinds = self.r["ledger_kinds"]
        for k in ("capital_set", "engine_started", "engine_market_event", "engine_signal", "engine_order_created",
                  "engine_risk_decision", "order_accepted", "engine_order_state", "fill", "engine_stopped"):
            self.assertIn(k, kinds)
        self.assertLess(kinds.index("engine_signal"), kinds.index("engine_order_created"))
        self.assertLess(kinds.index("engine_risk_decision"), kinds.index("order_accepted"))
        self.assertLess(kinds.index("order_accepted"), kinds.index("fill"))

    def test_restart_recovers_and_a_replay_creates_nothing(self):
        r = self.r
        self.assertEqual(r["recovered_equal"], {"cash": True, "realized": True, "costs": True, "positions": True})
        self.assertEqual(r["replay_results"], ["duplicate event (already processed)"] * 3)
        self.assertEqual((r["fills_after_replay"], r["entries_after_replay"]), (1, 1))
        self.assertEqual(r["orders_after_replay"], r["orders_before_replay"])           # the protective stop included
        (stop,) = r["exit_orders"].values()
        self.assertEqual((stop["condition"], stop["type"], stop["state"]), ("stop", "STOP", "SUBMITTED"))

    def test_the_exit_realizes_pnl_and_everything_reconciles(self):
        r = self.r
        self.assertEqual(r["after_exit"]["positions"], {})
        self.assertLess(r["after_exit"]["realized"], 0)                         # bought 101.69, sold near 98.7
        sells = [o for o in r["orders_final"].values() if o["side"] == "SELL"]
        self.assertEqual([o["state"] for o in sells], ["FILLED"])
        self.assertEqual(r["reconcile_final"], [])
        self.assertTrue(r["ledger_intact"])


class Failures(Tmp):
    def test_risk_rejection(self):
        r = demo.risk_rejection(self.root)
        self.assertEqual((r["state"], r["fills"]), ("REJECTED", 0))
        self.assertIn("quantity 50 over the limit 10", r["reasons"])

    def test_broker_layer_rejection(self):
        r = demo.broker_rejection(self.root)
        self.assertEqual(r["state"], "REJECTED")
        self.assertEqual(r["decisions"], [("engine", True), ("broker", False)])
        self.assertTrue(any("liquidity" in x for x in r["reasons"]))

    def test_rejection_after_acceptance(self):
        r = demo.venue_rejection(self.root)
        self.assertEqual(r["history"], ["CREATED", "RISK_APPROVED", "SUBMITTED", "REJECTED"])
        self.assertEqual(r["fills"], 0)

    def test_insufficient_liquidity_never_fills_and_old_orders_are_cancelled(self):
        r = demo.thin_liquidity(self.root)
        self.assertEqual(r["states_while_waiting"], ["SUBMITTED", "SUBMITTED"])
        self.assertEqual(r["fills"], 0)
        self.assertEqual(r["positions"], {})
        for o in r["orders"]:
            self.assertEqual(o["history"], ["CREATED", "RISK_APPROVED", "SUBMITTED", "CANCEL_PENDING", "CANCELLED"])

    def test_partial_fill(self):
        r = demo.partial_fill(self.root)
        self.assertEqual(r["after_first_quote"], ("PARTIALLY_FILLED", 30))
        self.assertEqual(r["final"], ("FILLED", 50))
        self.assertEqual(r["fills"], [30, 20])
        self.assertEqual(r["position"], 50)
        self.assertEqual(r["reconcile"], [])

    def test_duplicates_out_of_order_and_invalid_events(self):
        r = demo.duplicates_and_bad_events(self.root)
        self.assertEqual(r["same_event_again"], "duplicate event (already processed)")
        self.assertTrue(r["out_of_order"].startswith("out of order"))
        self.assertTrue(r["invalid"].startswith("price"))
        self.assertTrue(any("still" in n for n in r["while_order_working"]))
        self.assertEqual((r["orders"], r["signals"]), (1, 1))

    def test_stale_event(self):
        r = demo.stale_event(self.root)
        self.assertTrue(r["reason"].startswith("stale"))
        self.assertEqual((r["orders"], r["marked"]), (0, None))

    def test_kill_switch(self):
        r = demo.kill_switch(self.root)
        self.assertEqual(r["while_killed"]["state"], "REJECTED")
        self.assertIn("kill switch engaged: demo: manual stop", r["while_killed"]["reasons"])
        self.assertEqual(r["resume_problems"], [])
        self.assertEqual(r["after_resume"], ["REJECTED", "FILLED"])
        self.assertEqual(r["kill_events"], ["kill_engaged", "kill_reset"])

    def test_restart_after_an_interrupted_execution(self):
        r = demo.interrupted(self.root)
        self.assertEqual(set(r["before_crash"].values()), {"RISK_APPROVED"})
        self.assertTrue(any("-> SUBMITTED" in a for a in r["recovery"]["actions"]))
        self.assertTrue(any("routed on the next event" in a for a in r["recovery"]["actions"]))
        self.assertEqual(sorted(v[0] for v in r["after"].values()), ["FILLED", "FILLED"])
        self.assertEqual(r["broker_entry_orders"], 2)                            # no entry was sent twice
        self.assertEqual(r["reconcile"], [])

    def test_the_kill_switch_survives_a_restart_and_resume_respects_limits(self):
        e = self.engine()
        e.kill("test", at(9, 59))
        e.broker.ledger.close()
        e2 = Engine(Path(self.root) / "h", load_config(), SimClock())
        self.addCleanup(e2.broker.ledger.close)
        self.assertEqual(e2.broker.state.kill_reason, "test")
        e2.broker.state.day_net["2026-11-16"] = -5000.0                         # a 5 % loss today (limit 2 %)
        self.assertTrue(e2.resume("try", at(10, 0)))
        self.assertEqual(e2.broker.state.kill_reason, "test")
        self.assertEqual(e2.resume("", at(10, 0)), ["a written reason is needed"])


class RiskGate(Tmp):
    def _order(self, e, qty=50, side="BUY", inst="TESTCO", strategy="engine_test_threshold", test=True, oid="ORD-x"):
        o = MD.Order(oid, "s", strategy, inst, side, qty, "MARKET", "CNC", "t", stop_loss=98.0, test=test)
        return o

    def check(self, e, o, price=100.0, age=0.0, cfg=None, reducing=False):
        cfg = cfg or e.cfg
        return RG.check(o, price, age, e, cfg["risk"], e._strategy_cfg(o.strategy), reducing)

    def test_every_limit_rejects_with_a_reason(self):
        e = self.engine()
        base = self.check(e, self._order(e))
        self.assertTrue(base.approved, base.reasons)
        cases = [
            (dict(max_order_value=1000.0), {}, "order value"),
            (dict(max_position_pct=1.0), {}, "position in TESTCO"),
            (dict(max_total_exposure_pct=1.0), {}, "total exposure"),
            (dict(max_concurrent_positions=0), {}, "concurrent positions"),
            (dict(blocked_instruments=["TESTCO"]), {}, "blocked"),
            (dict(max_event_age_seconds=1), {"age": 10.0}, "stale market data"),
            (dict(allow_test_strategy=False), {}, "test strategies are not allowed"),
        ]
        for over, kw, word in cases:
            cfg = json.loads(json.dumps(e.cfg))
            cfg["risk"].update(over)
            d = self.check(e, self._order(e), cfg=cfg, **kw)
            self.assertFalse(d.approved, over)
            self.assertTrue(any(word in x for x in d.reasons), (over, d.reasons))
        d = self.check(e, self._order(e), age=None)
        self.assertTrue(any("no market event" in x for x in d.reasons))
        cfg = json.loads(json.dumps(e.cfg))
        cfg["strategies"][0]["max_exposure_pct"] = 1.0
        e.cfg = cfg
        e.strategies["engine_test_threshold"].cfg = cfg["strategies"][0]
        self.assertTrue(any("strategy engine_test_threshold exposure" in x for x in self.check(e, self._order(e)).reasons))

    def test_eligibility_disabled_strategy_kill_switch_and_duplicates(self):
        e = self.engine()
        d = self.check(e, self._order(e, inst="RELIANCE"))
        self.assertTrue(any("outside strategy" in x for x in d.reasons))
        self.assertTrue(any("only trade test instruments" in x for x in d.reasons))
        self.assertTrue(any("not loaded" in x for x in self.check(e, self._order(e, strategy="ghost")).reasons))
        e.disable_strategy("engine_test_threshold", "paused", at(9, 30))
        self.assertTrue(any("disabled: paused" in x for x in self.check(e, self._order(e)).reasons))
        e.enable_strategy("engine_test_threshold", "back", at(9, 31))
        e.kill("stop", at(9, 32))
        self.assertTrue(any("kill switch" in x for x in self.check(e, self._order(e)).reasons))
        e.resume("ok", at(9, 33))
        sig = MD.Signal("engine_test_threshold", "TESTCO", "BUY", "x1", at(9, 34), "r", qty=5, test=True, sector="TEST")
        e.oms.create(at(9, 34), sig, 5)
        d = self.check(e, self._order(e, oid="ORD-other"))
        self.assertTrue(any(x.startswith("duplicate") for x in d.reasons))

    def test_a_disabled_strategy_signal_is_recorded_and_its_order_rejected(self):
        e = self.engine()
        e.disable_strategy("engine_test_threshold", "manual pause", at(9, 30))
        e.process(ev(1, 10, 0, 0, 101.5, 10000))
        (o,) = e.state.orders.values()
        self.assertEqual(o.state, "REJECTED")
        self.assertIn("disabled: manual pause", " ".join(o.reasons))
        self.assertEqual(len(e.state.signals), 1)


class Strategies(unittest.TestCase):
    def test_registry_strategies_load_only_with_an_approved_status(self):
        cfg = load_config()
        loaded = ST.load(cfg)
        self.assertEqual({k for k, s in loaded.items() if not s.test}, set())          # no research strategy is approved today
        self.assertIn("engine_test_threshold", loaded)
        approve = lambda sid: "PAPER_APPROVED" if sid == "high52_trend" else "REJECTED"          # noqa: E731
        self.assertNotIn("high52_trend", ST.load(cfg, status_fn=approve))                       # approval alone never trades
        enabled = json.loads(json.dumps(cfg))
        enabled["paper_enabled"] = ["high52_trend", "momentum_12_1"]
        approved = ST.load(enabled, status_fn=approve)
        self.assertIsInstance(approved.get("high52_trend"), ST.RegistryDailyStrategy)
        self.assertNotIn("momentum_12_1", approved)                                             # enabled but not approved
        off = json.loads(json.dumps(cfg))
        off["risk"]["allow_test_strategy"] = False
        self.assertNotIn("engine_test_threshold", ST.load(off))
        fn = ST.status_of(loaded, registry_status=lambda sid: "REJECTED")
        self.assertEqual((fn("engine_test_threshold"), fn("high52_trend")), ("ENGINE_TEST", "REJECTED"))

    def test_the_registry_adapter_signals_on_completed_bars_only(self):
        class Impl:
            class definition:
                p = {}                                                     # look-back 50 sessions (warmup.required_bars)

            def prepare(self, bars, ctx):
                return {}

            def signal_at(self, i, bars, f, ctx):
                class S:
                    reason = "close above the prior close"
                return S() if i > 0 and bars[i]["c"] > bars[i - 1]["c"] else None

            def exit_plan(self, i, bars, f, ctx):
                class P:
                    stop_distance = 4.0
                return P()

        class Ctx:
            def held(self, s, i):
                return 0

            def working(self, s, i):
                return []
        start = dt.date(2026, 9, 1)                                             # forward-only history, longer than the look-back
        bars = [{"d": start + dt.timedelta(days=k), "o": 99, "h": 101, "l": 98, "c": 100.0, "v": 1, "u": True, "rank": None}
                for k in range(60)]
        s = ST.RegistryDailyStrategy({"id": "stub", "instruments": None}, Impl(), {"AAA": bars[:10]}, forward_from=start)
        c = MD.MarketEvent("c0", "replay", "AAA", "CLOSE", at(15, 29), 103.0, 1000, open=102.0, high=104.0, low=101.0)
        sigs, notes = s.evaluate(c, Ctx())                                     # 11 bars: the look-back is not there: deferred, said
        self.assertEqual(sigs, [])
        self.assertIn("evaluation deferred", notes[0])
        s = ST.RegistryDailyStrategy({"id": "stub", "instruments": None}, Impl(), {"AAA": bars}, forward_from=start)
        q = MD.MarketEvent("q", "replay", "AAA", "OPEN", at(9, 15), 102.0)
        self.assertEqual(s.evaluate(q, Ctx()), ([], []))
        c = MD.MarketEvent("c", "replay", "AAA", "CLOSE", at(15, 29), 103.0, 1000, open=102.0, high=104.0, low=101.0)
        (sig,), _ = s.evaluate(c, Ctx())
        self.assertEqual((sig.side, sig.stop_loss, sig.test, sig.qty), ("BUY", 99.0, False, None))
        self.assertTrue(sig.signal_id.startswith("SIG-"))


class Sources(unittest.TestCase):
    def test_replay_refuses_research_periods_and_orders_events_in_time(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        rows = [{"date": d, "symbol": s, "open": 100.0 * k, "high": 102.0 * k, "low": 99.0 * k, "close": 101.0 * k, "close_raw": 101.0,
                 "volume": 5000, "adj_factor": k} for d in (dt.date(2026, 11, 2), dt.date(2026, 11, 3)) for s, k in (("BBB", 1.0), ("AAA", 0.5))]
        (Path(root) / "processed").mkdir()
        pq.write_table(pa.Table.from_pylist(rows), Path(root) / "processed" / "cash_eq_adjusted.parquet")
        with self.assertRaises(EV.ReplayError):
            EV.ReplaySource(root, ["AAA"], dt.date(2026, 10, 30), dt.date(2026, 11, 3))
        evs = list(EV.ReplaySource(root, ["AAA", "BBB"], dt.date(2026, 11, 2), dt.date(2026, 11, 3)))
        self.assertEqual([(e.instrument_id, e.kind) for e in evs[:4]], [("AAA", "OPEN"), ("BBB", "OPEN"), ("AAA", "CLOSE"), ("BBB", "CLOSE")])
        self.assertEqual([e.ts for e in evs], sorted(e.ts for e in evs))
        self.assertEqual((evs[0].price, evs[0].volume), (100.0, None))           # raw open (adjusted / factor), no volume yet
        self.assertEqual((evs[2].price, evs[2].volume, evs[2].high), (101.0, 5000, 102.0))
        self.assertTrue(all(e.problem() is None for e in evs))

    def test_the_spool_moves_read_and_bad_files(self):
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        sp = EV.SpoolSource(home)
        (sp.dir / "a.json").write_text(json.dumps(ev(1, 10, 0, 0, 100.0, 5).to_dict()), encoding="utf-8")
        (sp.dir / "b.json").write_text("{not json", encoding="utf-8")
        got = sp.poll()
        self.assertEqual([g[0] for g in got], ["event", "bad"])
        self.assertTrue((sp.dir / "done" / "a.json").exists() and (sp.dir / "bad" / "b.json").exists())

    def test_there_is_no_live_feed_in_this_phase(self):
        with self.assertRaises(NotImplementedError):
            iter(EV.LiveFeed()).__next__()


class Service_(Tmp):
    def test_one_engine_per_home_control_stop_and_heartbeat(self):
        r = demo.control_stop(self.root)
        self.assertEqual(r, {"processed": 1, "state": "stopped: stop command", "lock_released": True})
        home = Path(self.root) / "svc"
        demo._open(home).broker.ledger.close()
        lock = RT.RunLock(home / "engine.lock")
        lock.acquire()
        try:
            self.assertIsNotNone(lock_holder(home))
            with self.assertRaises(RT.LockHeld):
                Service(home, load_config(), mode="replay", clock=SimClock()).run_events([])
        finally:
            lock.release()
        self.assertIsNone(lock_holder(home))
        svc = Service(home, load_config(), mode="spool", clock=SimClock())
        (home / "inbox" / "events").mkdir(parents=True, exist_ok=True)
        for e in (ev(1, 10, 0, 0, 100.0, 5000), ev(2, 10, 0, 5, 101.5, 10000), ev(3, 10, 0, 10, 101.6, 12000)):
            (home / "inbox" / "events" / ("%s.json" % e.event_id)).write_text(json.dumps(e.to_dict()), encoding="utf-8")
        send_control(home, "disable", strategy="nobody", reason="test")
        reason = svc.run_spool(idle_exit=0.5, max_seconds=20)
        self.assertEqual(reason, "idle")
        st = json.loads((home / "engine_status.json").read_text(encoding="utf-8"))
        self.assertEqual(st["state"], "stopped: idle")
        self.assertEqual(st["stats"]["fills"], 1)
        self.assertTrue(list((home / "inbox" / "control" / "done").glob("*disable.json")))
        svc.engine.broker.ledger.close()


class Boundaries(Tmp):
    def test_only_engine_records_pass_through_the_broker(self):
        e = self.engine()
        with self.assertRaises(ValueError):
            e.broker.record(at(10, 0), "fill", qty=1)

    def test_reconcile_catches_a_mismatch(self):
        e = self.engine()
        e.process(ev(1, 10, 0, 0, 101.5, 10000))
        e.process(ev(2, 10, 0, 5, 101.6, 12000))
        self.assertEqual(e.reconcile(), [])
        e.broker.state.positions["TESTCO"]["qty"] += 1                           # state edited behind the ledger's back
        self.assertTrue(any("TESTCO" in p for p in e.reconcile()))

    def test_live_trading_stays_disabled(self):
        from india_quant import safety
        self.assertFalse(safety.LIVE_TRADING_ENABLED)
        import ast
        for f in Path(ROOT, "india_quant", "engine").glob("*.py"):
            tree = ast.parse(f.read_text(encoding="utf-8"))
            names = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
            mods = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
            self.assertFalse({"socket", "requests", "urllib", "http", "kiteconnect"} & (names | mods), f.name)


if __name__ == "__main__":
    unittest.main()
