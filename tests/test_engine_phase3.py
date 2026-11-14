"""Phase 3 of the paper engine: warm-up without the holdout, shadow evaluation in an isolated ledger, the activation gate,
the daily-bar execution model, bounded exit retries, and the forward service end to end (real components throughout)."""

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

import pyarrow.parquet as pq  # noqa: E402

from india_quant import calendar as cal  # noqa: E402
from india_quant.engine import activation as A  # noqa: E402
from india_quant.engine import demo_phase3 as P3  # noqa: E402
from india_quant.engine import models as MD  # noqa: E402
from india_quant.engine import ohlc  # noqa: E402
from india_quant.engine import warmup as W  # noqa: E402
from india_quant.engine.engine import Engine, SimClock, load_config  # noqa: E402

D = dt.date
HOLD = (D(2025, 11, 1), D(2026, 10, 30))
EXEC = {"modelled_half_spread_bps": {"cash": 5.0}, "slippage_bps": {"cash": 3.0}, "participation_pct": 10.0}


def in_holdout(d):
    return HOLD[0] <= d <= HOLD[1]


class Data(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        P3.make_data_root(self.root, P3.synthetic_rows(), P3.FORWARD[-1])
        self.addCleanup(shutil.rmtree, self.root, True)


class WarmupBoundaries(Data):
    def test_the_data_folder_really_holds_poisoned_holdout_rows(self):
        t = pq.read_table(Path(self.root) / "processed" / "cash_eq_adjusted.parquet")
        self.assertTrue(any(in_holdout(d) for d in t["date"].to_pylist()))

    def test_development_and_forward_reads_never_return_a_holdout_row(self):
        dev = W.read_development(self.root, ["BRKCO", "TESTCO"], 120)
        fwd = W.read_forward(self.root, ["BRKCO", "TESTCO"], P3.FORWARD[-1])
        for bars in (dev, fwd):
            for bl in bars.values():
                self.assertFalse(any(in_holdout(b["d"]) for b in bl))
                self.assertLess(max(b["c"] for b in bl), 1000)                     # the 99,999 poison never appears
        self.assertEqual(max(b["d"] for b in dev["BRKCO"]), D(2025, 10, 31))
        self.assertEqual(len(dev["BRKCO"]), 120)                                   # exactly the look-back asked for
        self.assertEqual(min(b["d"] for b in fwd["BRKCO"]), D(2026, 11, 2))

    def test_every_read_asks_only_for_development_or_forward_dates(self):
        import pyarrow.parquet as real
        seen = []
        orig = real.read_table

        def spy(path, *a, **k):
            seen.append(k.get("filters"))
            return orig(path, *a, **k)
        with mock.patch.object(real, "read_table", spy):
            W.read_development(self.root, ["BRKCO"], 50)
            W.read_forward(self.root, ["BRKCO"], P3.FORWARD[2])
        self.assertEqual(len(seen), 2)
        for f in seen:
            for conj in f:                                                         # each OR-branch is bounded away from the holdout
                los = [v for c, op, v in conj if c == "date" and op in (">=", ">")]
                his = [v for c, op, v in conj if c == "date" and op in ("<=", "<")]
                self.assertTrue((his and max(his) <= D(2025, 10, 31)) or (los and min(los) >= D(2026, 11, 2)), conj)

    def test_the_guard_refuses_a_holdout_observation(self):
        with self.assertRaises(W.HoldoutAccess):
            W.HoldoutGuard().check_dates({D(2026, 5, 4)}, "test")

    def test_no_look_ahead_forward_bars_stop_at_the_session(self):
        fwd = W.read_forward(self.root, ["TESTCO"], P3.FORWARD[2])
        self.assertEqual(max(b["d"] for b in fwd["TESTCO"]), P3.FORWARD[2])

    def test_adjustments_never_use_a_later_or_holdout_event(self):
        import pyarrow as pa
        t = pq.read_table(Path(self.root) / "processed" / "cash_eq_adjusted.parquet").to_pylist()
        for r in t:                                       # a 2:1 split on 11-05: every earlier bar back-adjusted by 0.5
            if r["symbol"] == "BRKCO" and r["date"] < D(2026, 11, 5):
                r["adj_factor"] = 0.5
                for f in ("open", "high", "low", "close"):
                    r[f] = r[f] * 0.5
        pq.write_table(pa.Table.from_pylist(t), Path(self.root) / "processed" / "cash_eq_adjusted.parquet")
        dev = W.read_development(self.root, ["BRKCO"], 50)
        self.assertAlmostEqual(dev["BRKCO"][-1]["c"], 200 + 0.05 * (len(P3._weekdays(D(2025, 3, 3), D(2025, 10, 31))) - 1), places=6)
        at_4 = W.read_forward(self.root, ["BRKCO"], P3.FORWARD[2])                 # evaluated on 11-04: before the split
        self.assertEqual(at_4["BRKCO"][-1]["c"], 215)                              # the traded price, not halved by a future event

    def test_required_bars_and_gap_detection(self):
        from india_quant.strategy import registry
        self.assertEqual(W.required_bars(registry.get("momentum_12_1")), 252 + 21 + 30)
        bars = [{"d": D(2025, 10, 30)}, {"d": D(2025, 10, 31)}, {"d": D(2026, 11, 2)}, {"d": D(2026, 11, 3)}]
        self.assertTrue(W.gap_in_lookback(bars, 3, 3, D(2026, 11, 2)))
        self.assertFalse(W.gap_in_lookback(bars, 3, 1, D(2026, 11, 2)))

    def test_the_warmup_cache_is_built_once_and_reused(self):
        cache = W.BarsCache(Path(self.root) / "cache")
        a = cache.load_or_build(self.root, ["BRKCO", "TESTCO"], 60)
        with mock.patch.object(W, "read_development", side_effect=AssertionError("read again")):
            b = cache.load_or_build(self.root, ["BRKCO", "TESTCO"], 60)
        self.assertEqual({k: len(v) for k, v in a.items()}, {k: len(v) for k, v in b.items()})
        self.assertFalse(any(in_holdout(x["d"]) for bl in b.values() for x in bl))


class Ohlc(unittest.TestCase):
    def test_gap_down_through_the_stop_fills_at_the_open(self):
        (d,) = ohlc.long_exit(100.0, [], (97.0, 99.0, 95.0, 96.0), EXEC)
        self.assertEqual(d[0], "stop")
        self.assertEqual(d[1], ohlc.adverse(97.0, "SELL", EXEC))
        self.assertTrue(d[2].startswith("gap"))
        self.assertLess(d[1], 97.0)

    def test_intraday_stop_fills_at_the_stop_never_better(self):
        (d,) = ohlc.long_exit(100.0, [], (102.0, 103.0, 99.0, 101.0), EXEC)
        self.assertEqual(d[0], "stop")
        self.assertLessEqual(d[1], 100.0)
        self.assertEqual(d[1], ohlc.adverse(100.0, "SELL", EXEC))

    def test_targets_at_the_open_or_at_the_level(self):
        (d,) = ohlc.long_exit(90.0, [("target", 110.0)], (112.0, 113.0, 111.0, 112.5), EXEC)
        self.assertEqual((d[0], d[1]), ("target", ohlc.adverse(112.0, "SELL", EXEC)))
        (d,) = ohlc.long_exit(90.0, [("target", 110.0)], (105.0, 111.0, 104.0, 106.0), EXEC)
        self.assertEqual((d[0], d[1]), ("target", 110.0))

    def test_both_touched_assumes_the_stop(self):
        (d,) = ohlc.long_exit(100.0, [("target", 110.0)], (105.0, 111.0, 99.0, 104.0), EXEC)
        self.assertEqual(d[0], "stop")
        self.assertIn("stop is assumed", d[2])

    def test_next_session_entries_and_limits(self):
        px, note = ohlc.entry("MARKET", None, (100.0, 102.0, 99.0, 101.0), EXEC)
        self.assertEqual(px, ohlc.adverse(100.0, "BUY", EXEC))
        self.assertGreater(px, 100.0)
        self.assertEqual(ohlc.entry("LIMIT", 99.5, (100.0, 102.0, 99.0, 101.0), EXEC)[0], 99.5)
        self.assertIsNone(ohlc.entry("LIMIT", 98.0, (100.0, 102.0, 99.0, 101.0), EXEC)[0])

    def test_missing_or_inconsistent_bars_are_refused(self):
        self.assertIsNotNone(ohlc.bar_problem(None, 1, 1, 1))
        self.assertIsNotNone(ohlc.bar_problem(100.0, 99.0, 98.0, 100.5))         # close above the high
        self.assertIsNotNone(ohlc.bar_problem(100.0, 101.0, 100.5, 100.2))        # low above the close
        self.assertIsNone(ohlc.bar_problem(100.0, 101.0, 99.0, 100.5))
        ev = MD.MarketEvent("x", "controlled", "TESTCO", "BAR", dt.datetime(2026, 11, 16, 15, 29, tzinfo=cal.ist()), 100.5, 10,
                            open=100.0, high=99.0, low=98.0)
        self.assertIsNotNone(ev.problem())


def bar(n, d, o, h, l, c, v=20000, sym="TESTCO"):
    return MD.MarketEvent("b%d-%s" % (n, sym), "controlled", sym, "BAR", dt.datetime.combine(d, dt.time(15, 29), cal.ist()), c, v,
                          open=o, high=h, low=l, sector="TEST")


class BarEngine(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.home, True)

    def engine(self, **exits):
        cfg = load_config()
        cfg["strategies"][0]["exits"].update(exits)
        if "stop_pct" in exits:
            cfg["strategies"][0]["params"]["stop_pct"] = exits["stop_pct"]
        cfg["strategies"][0]["params"]["sell_at_or_below"] = 50.0
        e = Engine(self.home, cfg, SimClock())
        self.addCleanup(e.broker.ledger.close)
        e.init_capital(100000.0, dt.datetime(2026, 11, 16, 9, tzinfo=cal.ist()))
        e.start("test")
        return e

    def test_next_session_entry_at_the_open(self):
        e = self.engine(stop_pct=2.0)
        days = [D(2026, 11, 16), D(2026, 11, 17)]
        r1 = e.process(bar(1, days[0], 100.0, 102.0, 99.5, 101.5))
        self.assertEqual(r1["fills"], [])                                          # never on the signal's own bar
        r2 = e.process(bar(2, days[1], 101.8, 103.0, 101.0, 102.5))
        (f,) = [x for x in r2["fills"] if x["side"] == "BUY"]
        self.assertEqual(f["price"], ohlc.adverse(101.8, "BUY", e.broker.exec))
        self.assertEqual(f["quote_ts"][11:16], "09:15")

    def test_trailing_stop_applies_only_from_the_next_session(self):
        e = self.engine(stop_pct=2.0, trail_pct=1.0)
        d = [D(2026, 11, 16), D(2026, 11, 17), D(2026, 11, 18), D(2026, 11, 19)]
        e.process(bar(1, d[0], 100.0, 102.0, 99.5, 101.5))
        e.process(bar(2, d[1], 101.8, 103.0, 101.0, 102.5))                       # entry at the open; stop 99.47
        # this bar's high (110) would put a 1 % trail at 108.9; its low (105) is under that, but the trail is not in force yet
        r = e.process(bar(3, d[2], 106.0, 110.0, 105.0, 109.0))
        self.assertEqual([x for x in r["fills"] if x["side"] == "SELL"], [])
        (m,) = e.state.active_managed()
        self.assertEqual(m["stop"], 108.9)                                         # raised AFTER the bar
        r = e.process(bar(4, d[3], 109.5, 110.0, 108.0, 108.5))                   # the next session: the raised stop works
        (s,) = [x for x in r["fills"] if x["side"] == "SELL"]
        self.assertEqual(s["price"], ohlc.adverse(108.9, "SELL", e.broker.exec))

    def test_an_invalid_bar_is_refused_and_the_order_waits(self):
        e = self.engine(stop_pct=2.0)
        e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5))
        bad = MD.MarketEvent("bad", "controlled", "TESTCO", "BAR", dt.datetime(2026, 11, 17, 15, 29, tzinfo=cal.ist()), 102.5, 20000,
                             open=101.8, high=None, low=101.0, sector="TEST")
        r = e.process(bad)
        self.assertFalse(r["accepted"])
        self.assertEqual([o.state for o in e.state.orders.values()], ["SUBMITTED"])
        r = e.process(bar(3, D(2026, 11, 18), 102.0, 103.0, 101.5, 102.4))
        self.assertTrue(any(x["side"] == "BUY" for x in r["fills"]))

    def test_unknown_previous_volume_never_fills(self):
        e = self.engine(stop_pct=2.0)
        r = e.process(bar(1, D(2026, 11, 16), 100.0, 102.0, 99.5, 101.5, v=0))
        r = e.process(bar(2, D(2026, 11, 17), 101.8, 103.0, 101.0, 102.5))
        self.assertEqual(r["fills"], [])
        self.assertTrue(any("no previous-session volume" in n for n in r["notes"]))


class ActivationGate(unittest.TestCase):
    def test_only_approved_and_paper_enabled_strategies_are_active(self):
        cfg = load_config()
        cfg["paper_enabled"] = ["high52_trend", "momentum_12_1"]
        t = A.evaluate(cfg)
        self.assertEqual([k for k, v in t.items() if v["active"]], [])            # nothing is approved
        t = A.evaluate(cfg, status_fn=lambda s: "PAPER_APPROVED")
        self.assertEqual(sorted(k for k, v in t.items() if v["active"]), ["high52_trend"])   # momentum_12_1: not a tradable kind
        t = A.evaluate(cfg, disabled={"high52_trend": "paused"}, status_fn=lambda s: "PAPER_APPROVED")
        self.assertFalse(t["high52_trend"]["active"])
        self.assertIn("disabled by an operator: paused", t["high52_trend"]["reasons"])

    def test_the_gate_records_changes_and_refuses_orders(self):
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        cfg = load_config()
        cfg["paper_enabled"] = ["high52_trend"]
        e = Engine(home, cfg, SimClock(), status_fn=lambda s: "PAPER_APPROVED" if s == "high52_trend" else "REJECTED")
        self.addCleanup(e.broker.ledger.close)
        e.init_capital(100000.0, dt.datetime(2026, 11, 16, 9, tzinfo=cal.ist()))
        e.start("test")
        self.assertTrue(e.state.activation["high52_trend"]["active"])
        e.disable_strategy("high52_trend", "operator pause", dt.datetime(2026, 11, 16, 9, 1, tzinfo=cal.ist()))
        e.activation(dt.datetime(2026, 11, 16, 9, 2, tzinfo=cal.ist()))
        self.assertFalse(e.state.activation["high52_trend"]["active"])
        self.assertEqual(e.state.activation["high52_trend"]["event"], "deactivated")
        sig = MD.Signal("momentum_12_1", "TESTCO", "BUY", "p", dt.datetime(2026, 11, 16, 10, tzinfo=cal.ist()), "probe", stop_loss=90.0, qty=5)
        o, _ = e.oms.create(sig.ts, sig, 5, ref_price=100.0)

        class E:
            price = 100.0
        e._route(o, E, sig.ts)
        self.assertEqual(o.state, "REJECTED")
        self.assertIn("not active", o.reasons[0])
        self.assertNotIn(o.order_id, e.broker.state.orders)


class Acceptance(unittest.TestCase):
    """The end-to-end acceptance run (demo_phase3.acceptance): forward service, warm-up, shadow, gate, test path, restart."""

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        cls.r = P3.acceptance(cls.dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def test_incomplete_data_waits_and_is_processed_later(self):
        self.assertEqual(self.r["incomplete_data"][0][:2], ["2026-11-02", "processed"] if isinstance(self.r["incomplete_data"][0], list)
                         else ("2026-11-02", "processed"))
        self.assertEqual(self.r["incomplete_data"][1][1], "skipped")
        self.assertEqual([s[0] for s in self.r["sessions_first_run"]], ["2026-11-03", "2026-11-04", "2026-11-05"])

    def test_warmup_uses_development_data_only(self):
        w = self.r["warmup"]
        self.assertEqual((w["holdout_rows"], w["last"]), (0, "2025-10-31"))
        self.assertLess(w["max_close"], 1000)

    def test_shadow_signal_is_recorded_with_everything_and_never_qualifies(self):
        s = self.r["shadow_signal"]
        for k in ("strategy", "version", "instrument", "signal_ts", "direction", "reference_price", "indicators", "rationale", "risk",
                  "freshness", "qualifies_for_paper", "not_qualifying_because", "lookback_crosses_holdout_gap"):
            self.assertIn(k, s)
        self.assertEqual((s["strategy"], s["instrument"], s["direction"]), ("breakout_20d", "BRKCO", "BUY"))
        self.assertFalse(s["qualifies_for_paper"])
        self.assertTrue(any("REJECTED" in x for x in s["not_qualifying_because"]))
        self.assertTrue(s["lookback_crosses_holdout_gap"])

    def test_the_gate_refuses_the_unapproved_candidate_even_when_listed(self):
        st, enabled, active, reasons = self.r["activation"]["breakout_20d"]
        self.assertEqual((st, enabled, active), ("REJECTED", True, False))
        self.assertEqual(self.r["active_strategies"], [])
        g = self.r["gate_on_research_order"]
        self.assertEqual((g["state"], g["reached_broker"]), ("REJECTED", False))
        self.assertEqual(self.r["research_orders_reaching_the_broker"], 0)

    def test_the_controlled_test_path_trades_with_stops_trailing_and_exit(self):
        r = self.r
        self.assertEqual(r["position_after_first_run"], {"TESTCO": [50, 101.99]} if isinstance(next(iter(r["position_after_first_run"].values())), list)
                         else {"TESTCO": (50, 101.99)})
        (iid, initial, stop, hw), = [tuple(x) for x in r["managed_after_first_run"]]
        self.assertEqual((initial, stop, hw), (99.86, 102.44, 104.0))               # trailed 1.5 % from the completed highs
        first = r["managed_final"][0]
        self.assertEqual((first[3], first[4]), ("closed", "stop"))
        self.assertEqual(r["orders_final"][1][5], 102.35)                          # the raised stop, reached inside 11-06's bar
        self.assertEqual(r["reconcile"], [])
        self.assertTrue(r["ledger_intact"] and r["shadow_ledger_intact"])

    def test_restart_and_duplicate_sessions(self):
        self.assertEqual(self.r["duplicate_session_run"], 0)
        self.assertTrue(any("still working" in a for a in self.r["recovery"]))
        self.assertEqual([s[0] for s in self.r["sessions_after_restart"]], ["2026-11-06", "2026-11-09", "2026-11-11"])
        self.assertEqual(self.r["shadow_sessions"], [str(d) for d in P3.FORWARD])  # each session evaluated in shadow once

    def test_shadow_and_actual_ledgers_stay_apart(self):
        self.assertEqual(self.r["shadow_records_in_paper_ledger"], 0)
        import ast
        src = Path(ROOT, "india_quant", "engine", "shadow.py").read_text(encoding="utf-8")
        mods = {n.module for n in ast.walk(ast.parse(src)) if isinstance(n, ast.ImportFrom) and n.module}
        self.assertFalse({"paper.broker", "oms", "engine", "exits", "research.runner"} & mods, mods)


class BoundedRetry(unittest.TestCase):
    def test_the_full_retry_lifecycle_across_a_restart(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        r = P3.bounded_retry(d)
        self.assertEqual([x["attempts"] for x in r["timeline"]], [1, 1, 2, 2, 2, 3, 3])     # backoff: no attempt before next_at
        self.assertEqual(r["timeline"][-1]["retry"], "exhausted")
        ex = r["exhausted"]
        self.assertEqual((ex["retry"]["attempts_failed"], ex["retry"]["class"], ex["unresolved"], ex["position"]),
                         (3, "venue_rejected", True, 50))
        self.assertIn("retry budget exhausted", ex["kill"])
        self.assertEqual(r["after_restart"], ["exhausted", 3] if isinstance(r["after_restart"], list) else ("exhausted", 3))
        self.assertEqual(r["attempts_while_exhausted"], 3)                         # nothing tried until the operator acts
        self.assertEqual(r["reset_problems"], [])
        self.assertEqual([tuple(x) for x in r["final_attempts"]][-1], ("FILLED", 50))
        self.assertEqual(r["position"], 0)
        self.assertIsNotNone(r["kill_still_on"])                                   # releasing new risk is a separate decision
        self.assertEqual(r["reconcile"], [])


if __name__ == "__main__":
    unittest.main()
