"""Tester validation: the synthetic markets are what they claim, and they stay apart from real research."""

import ast
import glob
import json
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.research import runner as R  # noqa: E402
from india_quant.research import stats as S  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import registry  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 5000                                       # outside the study's seeds, 1000 to 1029
SMALL = dict(seed=SEED, stocks=40, event_prob=0.015)


class Separation(unittest.TestCase):
    def test_synthetic_strategies_are_not_registered_or_locked(self):
        self.assertFalse([k for k in registry.keys() if k.startswith("syn_")])
        for path in ("strategy_lock.json", "strategy_status.json"):
            with open(os.path.join(ROOT, "research", path), encoding="utf-8") as fh:
                self.assertFalse([k for k in json.load(fh) if k.startswith("syn_")], path)

    def test_no_real_record_mentions_a_synthetic_strategy(self):
        self.assertFalse([r for r in R.X.read() if r.get("strategy", "").startswith("syn_")])

    def test_nothing_in_the_strategy_or_broker_packages_imports_the_synthetic_module(self):
        for pkg in ("strategy", "paper", "risk", "futures", "options", "data"):
            for f in glob.glob(os.path.join(ROOT, "india_quant", pkg, "*.py")):
                with open(f, encoding="utf-8") as fh:
                    tree = ast.parse(fh.read())
                for node in ast.walk(tree):
                    if isinstance(node, ast.ImportFrom):
                        self.assertNotIn("synthetic", (node.module or "") + " ".join(a.name for a in node.names), f)

    def test_the_definitions_say_they_are_synthetic(self):
        for cls in Y.SYNTHETIC.values():
            self.assertEqual(cls.DEFINITION.data_status, "SYNTHETIC")
            self.assertTrue(cls.DEFINITION.id.startswith("syn_"))


class RecordedStudy(unittest.TestCase):
    """The published evidence: it must exist, agree with itself, and come from a clean commit."""

    def test_the_recorded_study_met_its_criteria_from_a_clean_commit(self):
        folder = os.path.join(ROOT, "research", "tester_validation")
        with open(os.path.join(folder, "results.json"), encoding="utf-8") as fh:
            doc = json.load(fh)
        self.assertFalse(doc["git_dirty"])
        self.assertEqual(set(doc["criteria"]), {"T1", "T2", "T3", "T4", "T5", "T6"})
        self.assertTrue(all(c["pass"] for c in doc["criteria"].values()))
        self.assertEqual(sum(v["seeds"] for v in doc["scenarios"].values()), 300)
        log = os.path.join(folder, "experiments.jsonl")
        self.assertEqual(R.X.verify(log), [])
        rows = R.X.read(log)
        self.assertEqual(len(rows), 300)
        self.assertEqual(sum(r["full_pass"] for r in rows if r["scenario"] == "strong"),
                         doc["scenarios"]["strong"]["full_pass"])


class Markets(unittest.TestCase):
    def test_same_seed_same_market_other_seed_other_market(self):
        a, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=5))
        b, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=5))
        c, _ = Y.market_dataset(Y.Market(seed=SEED + 1, stocks=5))
        self.assertEqual(a.bars["SYN003"], b.bars["SYN003"])
        self.assertNotEqual(a.bars["SYN003"][500]["c"], c.bars["SYN003"][500]["c"])

    def test_bars_are_well_formed_and_end_before_the_holdout(self):
        ds, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=3))
        hold = R.D.periods(R.load_protocol()[0])["holdout"][0]
        for bars in ds.bars.values():
            for b in bars:
                self.assertTrue(b["l"] <= min(b["o"], b["c"]) <= max(b["o"], b["c"]) <= b["h"])
                self.assertGreater(b["l"], 0)
            self.assertLess(bars[-1]["d"], hold)

    def test_a_zero_edge_market_has_no_drift_and_no_memory(self):
        ds, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=60))
        r = np.array([[b["c"] / a["c"] - 1 for a, b in zip(v, v[1:])] for v in ds.bars.values()])
        self.assertLess(abs(r.mean()), 2.5 * r.mean(axis=0).std() / np.sqrt(r.shape[1]))
        one = r[:, :-1].ravel()
        two = r[:, 1:].ravel()
        self.assertLess(abs(np.corrcoef(one, two)[0, 1]), 0.03)

    def test_an_intraday_fall_says_nothing_about_the_rest_of_the_day(self):
        # the shared market move must be a path, not a straight line: otherwise a stop-out escapes a known fall.
        # A discrete path lands a little past any level it crosses (about 0.58 x the step's volatility, here
        # 0.09 %), so the rest of the day starts that far below the level: that small gap is expected.
        # A market falling in a straight line would continue by several times more than this limit allows.
        ds, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=60))
        bars = [b for v in ds.bars.values() for b in v]
        o = np.array([b["o"] for b in bars])
        c = np.array([b["c"] for b in bars])
        low = np.array([b["l"] for b in bars])
        fell = low < o * 0.99                              # touched 1 % under the open
        rest = c[fell] / (o[fell] * 0.99) - 1              # bought back at that level, held to the close
        self.assertGreater(fell.sum(), 5000)
        overshoot = 0.58 * 0.0154 * np.sqrt(0.8 / Y.STEPS)
        self.assertLess(abs(rest.mean() + overshoot), 3 * rest.std() / np.sqrt(len(rest)) + 0.0003)

    def test_the_edge_is_only_after_events_and_the_size_planted(self):
        zero, ev = Y.market_dataset(Y.Market(seed=SEED, stocks=60, event_prob=0.02, edge_pct=0.0))
        edge, ev2 = Y.market_dataset(Y.Market(seed=SEED, stocks=60, event_prob=0.02, edge_pct=2.0))
        self.assertEqual({k: list(v) for k, v in ev.items()}, {k: list(v) for k, v in ev2.items()})
        diff = []
        for s, idx in ev.items():
            z, e = zero.bars[s], edge.bars[s]
            for i in idx:
                if i + 5 < len(z):
                    diff.append((e[i + 5]["c"] / e[i]["c"]) / (z[i + 5]["c"] / z[i]["c"]) - 1)
        self.assertAlmostEqual(float(np.median(diff)), 0.02, delta=0.002)
        self.assertEqual(zero.bars["SYN000"][0]["c"], edge.bars["SYN000"][0]["c"])

    def test_events_show_in_volume(self):
        ds, ev = Y.market_dataset(Y.Market(seed=SEED, stocks=20, event_prob=0.02))
        rv = Y.F.relative_volume(ds.bars["SYN000"], 20)
        hits = [rv[i] for i in ev["SYN000"] if i > 25 and rv[i] is not None]
        self.assertGreater(float(np.mean(hits)), 3.5)


class NoLookAhead(unittest.TestCase):
    def test_signals_do_not_change_when_the_future_is_removed(self):
        ds, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=4, event_prob=0.02))
        for cls in Y.SYNTHETIC.values():
            for bars in ds.bars.values():
                s = cls()
                cut = bars[:800]
                fa, fb = s.prepare(bars, {}), s.prepare(cut, {})
                for i in range(799):
                    self.assertEqual(s.signal_at(i, bars, fa, {}) is None, s.signal_at(i, cut, fb, {}) is None, i)


class Gates(unittest.TestCase):
    """One small market each: the study's scale and criteria are in research/tester_validation."""

    @classmethod
    def setUpClass(cls):
        cls.protocol, _ = R.load_protocol()

    def judge(self, edge):
        ds, _ = Y.market_dataset(Y.Market(edge_pct=edge, **SMALL))
        return R.judge_development(Y.SynEventStrategy(), ds, self.protocol)

    def test_a_big_edge_passes_development_and_a_loser_fails(self):
        _, st, _, verdict = self.judge(2.5)
        self.assertEqual(verdict, "PASS")
        self.assertGreater(st["avg_r_net"], 0.1)
        _, st, _, verdict = self.judge(-2.5)
        self.assertEqual(verdict, "FAIL")
        self.assertLess(st["avg_r_net"], -0.1)

    def test_the_engine_is_paired_more_edge_more_r(self):
        results = [self.judge(e)[1]["avg_r"] for e in (-1.0, 0.0, 1.0)]
        self.assertLess(results[0], results[1])
        self.assertLess(results[1], results[2])

    def test_judging_has_no_side_effects_and_repeats_exactly(self):
        before = R.X.PATH.read_bytes()
        status = R.registry.STATUS.read_bytes()
        a = self.judge(1.0)
        b = self.judge(1.0)
        self.assertEqual(Y.trades_fingerprint(a[0]), Y.trades_fingerprint(b[0]))
        self.assertEqual(a[2], b[2])
        self.assertEqual(R.X.PATH.read_bytes(), before)
        self.assertEqual(R.registry.STATUS.read_bytes(), status)

    def test_validation_runs_all_nine_checks_on_the_real_gate(self):
        ds, _ = Y.market_dataset(Y.Market(edge_pct=1.0, **SMALL))
        base, numbers, checks, verdict, n = R.judge_validation(Y.SynEventStrategy(), ds, self.protocol, Y.EVENT_GRID)
        self.assertEqual(len(checks), 9)
        self.assertEqual(n, 9)
        self.assertIn(verdict, ("PASS", "FAIL"))
        self.assertEqual(verdict == "PASS", all(c["pass"] for c in checks))
        self.assertTrue(S.summary(base)["trades"])

    def test_costs_are_really_charged(self):
        trades, st, _, _ = self.judge(1.0)
        self.assertLess(st["avg_r_net"], st["avg_r"])
        self.assertGreater(st["costs_inr"], 0)
        self.assertTrue(all(t["costs"] > 0 for t in trades))

    def test_coin_flips_ignore_the_market_they_are_given(self):
        a, _ = Y.market_dataset(Y.Market(edge_pct=0.0, **SMALL))
        s = Y.SynRandomStrategy()
        trades = R.run(s, a, self.protocol)
        self.assertGreater(len(trades), 100)
        again = R.run(Y.SynRandomStrategy(), a, self.protocol)
        self.assertEqual(Y.trades_fingerprint(trades), Y.trades_fingerprint(again))


if __name__ == "__main__":
    unittest.main()
