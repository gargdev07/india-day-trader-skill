"""Tester validation 4: the survivorship check and the failing-stock markets (PREREGISTRATION_4_survivorship.md)."""

import datetime as dt
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research", "tester_validation"))

from india_quant.research import data as D  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import survivorship as SV  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
import run_survivorship as S  # noqa: E402

LO, HI = dt.date(2020, 7, 1), dt.date(2025, 10, 31)
SMALL = dict(seed=3100, stocks=40, edge_pct=0.0, distress_prob=0.002)


def _ds(candidates, master):
    return D.Dataset("development", {}, [], {}, [], {}, set(), {}, set(candidates), master)


class Check(unittest.TestCase):
    def test_no_master_fails(self):
        r = SV.check(_ds({"A"}, None), LO, HI)
        self.assertFalse(r["clean"])
        self.assertIn("no instrument master", r["reason"])

    def test_old_style_dataset_fails(self):
        ds = D.Dataset("development", {}, [], {}, [], {}, set())
        self.assertFalse(SV.check(ds, LO, HI)["clean"])

    def test_missing_symbol_is_flagged(self):
        master = {"A": (dt.date(2019, 1, 1), dt.date(2026, 1, 1)), "B": (dt.date(2021, 1, 1), dt.date(2022, 6, 30))}
        r = SV.check(_ds({"A"}, master), LO, HI)
        self.assertFalse(r["clean"])
        self.assertEqual(r["missing_shown"], ["B"])
        self.assertEqual(r["ended_symbols"], 1)

    def test_outside_the_period_is_not_expected(self):
        master = {"A": (dt.date(2019, 1, 1), dt.date(2026, 1, 1)), "OLD": (dt.date(2010, 1, 1), dt.date(2019, 12, 31)),
                  "NEW": (dt.date(2026, 1, 1), dt.date(2026, 6, 1))}
        self.assertTrue(SV.check(_ds({"A"}, master), LO, HI)["clean"])

    def test_extra_candidates_are_fine(self):
        master = {"A": (dt.date(2019, 1, 1), dt.date(2026, 1, 1))}
        self.assertTrue(SV.check(_ds({"A", "Z"}, master), LO, HI)["clean"])

    def test_missing_master_file(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(D.instrument_master(d))


class FailingMarkets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol, _ = R.load_protocol()
        cls.pit, _, cls.distress = Y.market_dataset(Y.Market(**SMALL), with_distress=True)

    def test_no_distress_by_default(self):
        ds, _ = Y.market_dataset(Y.Market(seed=3100, stocks=5))
        self.assertFalse(ds.force_end)
        self.assertEqual(set(ds.master), set(ds.bars))
        self.assertEqual(ds.candidates, set(ds.bars))

    def test_distress_is_drawn_last(self):
        """Distress changes only the stocks it touches, from the episode on: earlier bars are the market without it."""
        plain, _ = Y.market_dataset(Y.Market(seed=3100, stocks=40, edge_pct=0.0))
        for sym, eps in self.distress.items():
            cut = eps[0]["start"] if eps else len(plain.bars[sym])
            self.assertEqual(self.pit.bars[sym][:cut + 1], plain.bars[sym][:cut + 1], sym)

    def test_failed_stocks_end_and_gap(self):
        failed = {s: e for s, eps in self.distress.items() for e in eps if e["failed"]}
        self.assertTrue(failed)
        self.assertEqual(set(failed), self.pit.force_end)
        for s, e in failed.items():
            bars = self.pit.bars[s]
            self.assertEqual(len(bars), e["end"] + 1)
            self.assertLess(bars[e["failure"]]["o"], 0.6 * bars[e["failure"] - 1]["c"])

    def test_survivors_only_keeps_the_master(self):
        sv = Y.survivors_only(self.pit)
        self.assertFalse(set(sv.bars) & self.pit.force_end)
        self.assertEqual(sv.master, self.pit.master)
        self.assertFalse(sv.force_end)

    def test_gate_flags_survivors_only(self):
        s = Y.SynDip()
        _, st, checks, verdict = R.judge_development(s, Y.survivors_only(self.pit), self.protocol, look_ahead=False)
        gap = [c for c in checks if c["name"] == "no survivorship gap"]
        self.assertEqual(len(gap), 1)
        self.assertFalse(gap[0]["pass"])
        self.assertEqual(verdict, "FAIL")
        _, st, checks, _ = R.judge_development(s, self.pit, self.protocol, look_ahead=False)
        self.assertTrue([c for c in checks if c["name"] == "no survivorship gap"][0]["pass"])

    def test_gate_without_master_fails(self):
        ds = D.Dataset("development", self.pit.bars, [], self.pit.context, self.pit.calendar, {}, set(self.pit.force_end),
                       {}, set(self.pit.bars), None)
        _, _, checks, verdict = R.judge_development(Y.SynDip(), ds, self.protocol, look_ahead=False)
        self.assertFalse([c for c in checks if c["name"] == "no survivorship gap"][0]["pass"])
        self.assertEqual(verdict, "FAIL")

    def test_no_position_lost(self):
        trades, _, _, _ = R.judge_development(Y.SynDip(), self.pit, self.protocol, look_ahead=False)
        r = S.positions_kept(self.pit, self.distress, trades, self.protocol)
        self.assertGreater(r["signals_checked"], 0)
        self.assertEqual(r["problems"], [])

    def test_lost_position_is_caught(self):
        trades, _, _, _ = R.judge_development(Y.SynDip(), self.pit, self.protocol, look_ahead=False)
        failed = {s for s, eps in self.distress.items() if any(e["failed"] for e in eps)}
        victim = next(t for t in trades if t["symbol"] in failed)
        r = S.positions_kept(self.pit, self.distress, [t for t in trades if t is not victim], self.protocol)
        self.assertTrue(r["problems"])


class Recorded(unittest.TestCase):
    """The committed study result, when present, met its criteria as recorded."""

    def test_recorded_result(self):
        import json
        p = os.path.join(ROOT, "research", "tester_validation", "survivorship_results.json")
        if not os.path.exists(p):
            self.skipTest("study not run yet")
        doc = json.load(open(p, encoding="utf-8"))
        self.assertEqual(set(doc["criteria"]), {"V1", "V2", "V3", "V4"})
        self.assertEqual(doc["seeds"], S.SEEDS)


if __name__ == "__main__":
    unittest.main()
