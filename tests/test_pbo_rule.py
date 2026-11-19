"""PBO judged as a distribution (protocol v18, pre-registration 9): only for strategies registered after its date."""

import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research", "tester_validation"))

from india_quant.research import runner as R  # noqa: E402
from india_quant.research import stats as S  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import registry  # noqa: E402
import run_pbo_stability as PS  # noqa: E402


class Distribution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol, _ = R.load_protocol()
        cls.lo, cls.hi, _ = R.D.periods(cls.protocol)["development"]
        ds, _ = Y.market_dataset(Y.Market(seed=9400, stocks=40, edge_pct=0.6, event_prob=0.02))
        s = Y.SynEventStrategy()
        cls.vs = {v: R.run(s if not ov else R.variant_of(s, ov), ds, cls.protocol) for v, ov in R.variants_for(s, Y.GRIDS["syn_event"])}

    def test_same_evaluation_set_as_the_recorded_study(self):
        a = sorted(p for _, _, p in PS.perturbations(self.vs, self.lo, self.hi))
        b = S.pbo_distribution(self.vs, self.lo, self.hi)
        self.assertEqual((len(a), a[len(a) // 2], a[0], a[-1]), (b["n"], b["median"], b["min"], b["max"]))
        self.assertEqual(b["n"], 117)

    def test_deterministic(self):
        self.assertEqual(S.pbo_distribution(self.vs, self.lo, self.hi), S.pbo_distribution(self.vs, self.lo, self.hi))


class WhoGetsWhichRule(unittest.TestCase):
    def setUp(self):
        self.protocol, _ = R.load_protocol()

    def test_every_existing_strategy_keeps_the_single_rule(self):
        rec = {k for k in registry.keys() if registry.history(k.split("@")[0])
               and registry.history(k.split("@")[0])[0]["date"] <= self.protocol["pbo"]["distribution_from"]}
        self.assertEqual({R.pbo_rule(registry.REGISTRY[k](), self.protocol) for k in rec}, {"single"})
        for k in ("mom2_plain@1", "mom2_residual@1"):                  # registered 2026-11-19 (fix plan B9)
            self.assertEqual(R.pbo_rule(registry.REGISTRY[k](), self.protocol), "distribution")

    def test_a_strategy_registered_later_gets_the_distribution(self):
        s = registry.get("momentum_12_1")
        with mock.patch.object(registry, "history", return_value=[{"date": "2026-12-01", "status": "RESEARCH"}]):
            self.assertEqual(R.pbo_rule(s, self.protocol), "distribution")
        with mock.patch.object(registry, "history", return_value=[{"date": self.protocol["pbo"]["distribution_from"], "status": "RESEARCH"}]):
            self.assertEqual(R.pbo_rule(s, self.protocol), "single")

    def test_synthetic_strategies_keep_the_recorded_rule(self):
        self.assertEqual(R.pbo_rule(Y.SynEventStrategy(), self.protocol), "single")

    def test_the_gate_reports_the_median_when_the_distribution_applies(self):
        ds, _ = Y.market_dataset(Y.Market(seed=9401, stocks=30, edge_pct=0.6, event_prob=0.02))
        with mock.patch.object(R, "pbo_rule", return_value="distribution"):
            _, numbers, checks, _, _ = R.judge_validation(Y.SynEventStrategy(), ds, self.protocol, Y.EVENT_GRID)
        c = [c for c in checks if c["name"] == "PBO (CSCV)"][0]
        self.assertIn("median of the evaluation set", c["rule"])
        self.assertEqual(c["value"], numbers["pbo"]["distribution"]["median"])
        self.assertIn("single", numbers["pbo"])


if __name__ == "__main__":
    unittest.main()


class V22PboGate(unittest.TestCase):
    """Protocol v22 (fix plan B8): PBO is a gate only for versions registered on or before pbo.gate_until."""

    def setUp(self):
        self.protocol, _ = R.load_protocol()

    def _s(self, sid, version):
        return mock.Mock(definition=mock.Mock(id=sid, version=version))

    def test_v22_is_locked_and_dates_the_change(self):
        self.assertGreaterEqual(int(self.protocol["version"]), 22)
        self.assertEqual(self.protocol["pbo"]["gate_until"], "2026-11-18")
        self.assertEqual(self.protocol["gates"]["validation"]["pbo_le"], 0.3)        # the threshold itself is unchanged

    def test_recorded_versions_keep_the_gate_and_new_ones_report_it(self):
        h = [{"date": "2026-11-01", "version": "1", "status": "RESEARCH"},
             {"date": "2026-11-16", "version": "2", "status": "RESEARCH"},
             {"date": "2026-11-20", "version": "3", "status": "RESEARCH"}]
        with mock.patch.object(registry, "history", return_value=h):
            self.assertTrue(R.pbo_gated(self._s("x", "1"), self.protocol))
            self.assertTrue(R.pbo_gated(self._s("x", "2"), self.protocol))             # no recorded verdict can move
            self.assertFalse(R.pbo_gated(self._s("x", "3"), self.protocol))
            self.assertFalse(R.pbo_gated(self._s("x", "4"), self.protocol))            # not yet registered: newer
        with mock.patch.object(registry, "history", return_value=[]):
            self.assertTrue(R.pbo_gated(self._s("synthetic", "1"), self.protocol))     # as the calibration recorded

    def test_without_gate_until_every_version_is_gated(self):
        p = dict(self.protocol, pbo={k: v for k, v in self.protocol["pbo"].items() if k != "gate_until"})
        self.assertTrue(R.pbo_gated(self._s("x", "9"), p))
