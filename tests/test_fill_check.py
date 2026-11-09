"""Tester validation 6: the fill audit and the knife-edge market (PREREGISTRATION_6_fills_and_fragility.md)."""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research", "tester_validation"))

from india_quant.research import fill_check as FC  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
import run_fills as S  # noqa: E402

SEED = 9200


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol, _ = R.load_protocol()
        cls.ds, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=40, edge_pct=0.0, event_prob=0.01))
        cls.s = Y.SynEventStrategy()
        cls.base, _, cls.fa, _, _ = S._gate(cls.s, cls.ds, cls.protocol)

    def test_clean(self):
        self.assertTrue(self.base)
        self.assertTrue(self.fa["pass"])

    def test_each_cash_fault_flagged(self):
        for name in ("entry_at_signal_close", "entry_at_the_day_low", "time_exit_at_the_day_high", "no_slippage", "stops_ignored"):
            with S.CASH_FAULTS[name]():
                tr, _, fa, _, _ = S._gate(self.s, self.ds, self.protocol)
            if S._changed(tr, self.base):
                self.assertFalse(fa["pass"], name)

    def test_big_orders_flagged(self):
        _, _, fa, _, _ = S._gate(self.s, self.ds, S.big_orders(self.protocol))
        self.assertFalse(fa["pass"])

    def test_zero_volume_flagged(self):
        z = S.zero_volume_copy(self.ds, share=0.2)
        tr, _, fa, _, _ = S._gate(self.s, z, self.protocol)
        if any(z.bars[t["symbol"]][t["entry_index"]]["v"] == 0 for t in tr):
            self.assertFalse(fa["pass"])

    def test_tampered_exit_outside_range(self):
        t = dict(self.base[0], exit=self.ds.bars[self.base[0]["symbol"]][self.base[0]["exit_index"]]["h"] * 1.05)
        r = FC.audit([t], self.ds, "per_stock", 3.0)
        self.assertIn("exit outside the bar's range", r["by_problem"])

    def test_options_not_covered(self):
        self.assertFalse(FC.applies("options"))


class Knife(unittest.TestCase):
    def test_knife_changes_nothing_when_off(self):
        a, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=3))
        b, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=3, knife_pct=0.0))
        self.assertEqual(a.bars, b.bars)

    def test_knife_jump_and_giveback(self):
        a, ev = Y.market_dataset(Y.Market(seed=SEED, stocks=3, event_prob=0.02))
        b, _ = Y.market_dataset(Y.Market(seed=SEED, stocks=3, event_prob=0.02, knife_pct=5.0, knife_bars=5))
        sym = next(s for s, e in ev.items() if len(e))
        e = ev[sym][0]
        self.assertEqual(a.bars[sym][:e + 5], b.bars[sym][:e + 5])
        self.assertAlmostEqual(b.bars[sym][e + 5]["o"] / a.bars[sym][e + 5]["o"], 1.05, places=6)


if __name__ == "__main__":
    unittest.main()
