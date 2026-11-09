"""Tester validation 5: the independent cost reference and the gate's reconciliation (PREREGISTRATION_5_costs.md)."""

import datetime as dt
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research", "tester_validation"))

from india_quant import costs  # noqa: E402
from india_quant.research import cost_check as K  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
import run_costs as S  # noqa: E402

SEED = 9100


class Reference(unittest.TestCase):
    def test_sweep_matches_engine(self):
        r = K.sweep(costs.order_costs)
        self.assertTrue(r["clean"], r["shown"][:3])
        self.assertGreater(r["compared"], 5000)

    def test_hand_examples(self):
        for h in S.hand_examples():
            self.assertTrue(h["match"], h)

    def test_before_start_refused(self):
        with self.assertRaises(K.ReferenceError_):
            K.reference_order("cash_delivery", dt.date(2020, 6, 30), "buy", 1000.0)

    def test_rate_boundaries(self):
        d0, d1 = dt.date(2024, 9, 30), dt.date(2024, 10, 1)
        self.assertAlmostEqual(K.reference_order("futures", d0, "sell", 1e6)["stt"], 125.0)
        self.assertAlmostEqual(K.reference_order("futures", d1, "sell", 1e6)["stt"], 200.0)
        self.assertEqual(K.reference_order("futures", d1, "buy", 1e6)["stt"], 0.0)

    def test_brokerage_cap(self):
        self.assertAlmostEqual(K.reference_order("cash_intraday", dt.date(2025, 1, 2), "buy", 66_666.0)["brokerage"], 19.9998)
        self.assertEqual(K.reference_order("cash_intraday", dt.date(2025, 1, 2), "buy", 66_667.0)["brokerage"], 20.0)

    def test_every_table_fault_breaks_the_sweep(self):
        for name, fn in S.TABLE_FAULTS.items():
            with S.table_fault(fn):
                self.assertFalse(K.sweep(costs.order_costs)["clean"], name)
        self.assertTrue(K.sweep(costs.order_costs)["clean"])       # restored afterwards


class Reconcile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol, _ = R.load_protocol()
        cls.ds, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=40, edge_pct=0.4, event_prob=0.01))
        cls.s = Y.SynEventStrategy()

    def _gate(self):
        return S._gate(self.s, self.ds, self.protocol)

    def test_clean_with_correct_costs(self):
        trades, _, rc, _, _ = self._gate()
        self.assertTrue(trades)
        self.assertTrue(rc["pass"])

    def test_engine_faults_flagged(self):
        for name in ("costs_not_subtracted", "wrong_segment"):
            with S.fault_context(name):
                trades, st, rc, _, _ = self._gate()
            if name == "wrong_segment" and not any(t["entry_date"] == t["exit_date"] for t in trades):
                continue
            self.assertFalse(rc["pass"], name)
            self.assertTrue(st["cost_reconciliation"]["by_problem"], name)

    def test_zero_costs_flagged_and_fails_gate(self):
        with S.table_fault(S.t_zero_costs):
            _, st, rc, _, verdict = self._gate()
        self.assertFalse(rc["pass"])
        self.assertEqual(verdict, "FAIL")
        self.assertIn("costs differ", st["cost_reconciliation"]["by_problem"])

    def test_tampered_trade_caught(self):
        trades, _, _, _, _ = self._gate()
        t = dict(trades[0], costs=trades[0]["costs"] + 1.0)
        r = K.reconcile([t] + trades[1:], self.ds, "per_stock")
        self.assertFalse(r["clean"])
        self.assertEqual(r["shown"][0]["symbol"], t["symbol"])

    def test_options_not_covered(self):
        self.assertFalse(K.applies("options"))
        with self.assertRaises(K.ReferenceError_):
            K.reconcile([], self.ds, "options")


class Recorded(unittest.TestCase):
    def test_recorded_result(self):
        p = os.path.join(ROOT, "research", "tester_validation", "cost_results.json")
        if not os.path.exists(p):
            self.skipTest("study not run yet")
        doc = json.load(open(p, encoding="utf-8"))
        self.assertFalse(doc["git_dirty"])
        self.assertEqual(set(doc["criteria"]), {"C1", "C2", "C3", "C4", "C5", "C6", "C7"})


if __name__ == "__main__":
    unittest.main()
