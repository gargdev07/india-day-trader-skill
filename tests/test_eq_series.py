"""EQ-series gaps (engine 4, protocol v15): series transitions, unavailable exits, suspensions and delistings.

A stock that leaves EQ trades in BE / BZ (trade-for-trade): a held position can be sold there and its stop can be hit
there, but a new position never opens there. With no trade in any series, no exit is possible: the position is judged
at the first real price afterwards, never at an invented one.
"""

import datetime as dt
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from india_quant.research import data as D  # noqa: E402
from india_quant.strategy import sim  # noqa: E402
from india_quant.strategy.base import ExitPlan  # noqa: E402

D0 = dt.date(2024, 1, 1)


def bar(k, o, h, l, c, series=None, with_k=True):
    b = {"d": D0 + dt.timedelta(days=k), "o": o, "h": h, "l": l, "c": c, "v": 100000, "u": series is None, "rank": 1}
    if series:
        b["series"] = series
    if with_k:
        b["k"] = k
    return b


def flat(k, px=100.0, **kw):
    return bar(k, px, px + 1, px - 1, px, **kw)


class SeriesTransition(unittest.TestCase):
    def test_stop_hit_in_be_is_taken_there(self):
        """EQ -> BE: the stop is hit on a BE day and filled there, not when the stock returns to EQ."""
        bars = [flat(0), flat(1), flat(2, series="BE"), bar(3, 99, 99.5, 90, 92, series="BE"), flat(4, px=120)]
        t = sim.run_daily(bars, 0, ExitPlan(5.0))
        self.assertEqual(t["exit_why"], "stop")
        self.assertEqual(t["exit_index"], 3)
        self.assertEqual(t["stop"], 95.0)

    def test_without_be_bars_the_old_engine_view_sold_later(self):
        """The defect this fixes: with BE days missing, the same position looks untouched until EQ resumes."""
        bars = [flat(0), flat(1), flat(4, px=120)]
        t = sim.run_daily(bars, 0, ExitPlan(5.0, target_r=2.0))
        self.assertEqual(t["exit_why"], "target (gap)")

    def test_no_entry_on_a_be_bar(self):
        bars = [flat(0), flat(1, series="BE"), flat(2, series="BE"), flat(3)]
        plan = ExitPlan(5.0, max_bars=2)
        self.assertIsNone(sim.run_daily(bars, 0, plan))
        self.assertFalse(sim.opens(bars, 0, plan))
        self.assertTrue(sim.opens(bars, 2, plan))                # back on EQ: entries allowed again

    def test_timed_exit_runs_through_be_days(self):
        bars = [flat(0), flat(1), flat(2, series="BE"), flat(3, series="BE"), flat(4)]
        t = sim.run_daily(bars, 0, ExitPlan(5.0, max_bars=3))
        self.assertEqual((t["exit_why"], t["exit_index"]), ("time", 3))


class Suspension(unittest.TestCase):
    def test_no_trade_anywhere_means_no_exit_until_trading_resumes(self):
        """Nothing traded for 20 sessions; it reopens below the stop: filled at that open, never at the stop."""
        bars = [flat(0), flat(1), bar(22, 80, 82, 78, 81)]
        t = sim.run_daily(bars, 0, ExitPlan(5.0))
        self.assertEqual(t["exit_why"], "stop (gap)")
        self.assertEqual(t["exit_index"], 2)
        self.assertAlmostEqual(t["exit"], round(80 * (1 - 3e-4), 2))

    def test_timed_exit_due_during_a_halt_fills_at_the_next_open(self):
        bars = [flat(0), flat(1), flat(2), bar(30, 104, 106, 103, 105), flat(31)]
        t = sim.run_daily(bars, 0, ExitPlan(5.0, max_bars=5))
        self.assertEqual(t["exit_why"], sim.OVERDUE)
        self.assertEqual(t["exit_index"], 3)
        self.assertAlmostEqual(t["exit"], round(104 * (1 - 3e-4), 2))

    def test_a_gap_stop_beats_the_overdue_exit(self):
        bars = [flat(0), flat(1), flat(2), bar(30, 80, 82, 78, 81)]
        t = sim.run_daily(bars, 0, ExitPlan(5.0, max_bars=5))
        self.assertEqual(t["exit_why"], "stop (gap)")

    def test_without_session_positions_bars_are_counted_as_before(self):
        """Synthetic markets carry no "k": engine 4 times their exits exactly as engine 3 did."""
        bars = [flat(0, with_k=False), flat(1, with_k=False), flat(2, with_k=False), flat(3, with_k=False)]
        bars[2]["d"] = D0 + dt.timedelta(days=40)
        bars[3]["d"] = D0 + dt.timedelta(days=41)
        t = sim.run_daily(bars, 0, ExitPlan(5.0, max_bars=2))
        self.assertEqual((t["exit_why"], t["exit_index"]), ("time", 2))


class Delisting(unittest.TestCase):
    def test_delisted_from_be_closes_at_the_last_real_trade(self):
        bars = [flat(0), flat(1), flat(2, series="BE"), bar(3, 97, 98, 96, 96.5, series="BE")]
        self.assertIsNone(sim.run_daily(bars, 0, ExitPlan(10.0)))
        t = sim.run_daily(bars, 0, ExitPlan(10.0), force_close=True)
        self.assertEqual((t["exit_why"], t["exit_index"]), ("data ended", 3))
        self.assertAlmostEqual(t["exit"], round(96.5 * (1 - 3e-4), 2))


class LoaderMerge(unittest.TestCase):
    def test_exit_series_bars_are_exit_only_and_never_duplicate_eq(self):
        import pyarrow as pa
        import pyarrow.parquet as pq
        root = tempfile.mkdtemp()
        os.makedirs(os.path.join(root, "processed"))
        rows = [{"date": D0 + dt.timedelta(days=k), "symbol": "X", "series": "BE", "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0,
                 "volume": 10, "suspect_jump": k == 3} for k in (1, 2, 3)]
        rows.append({"date": D0 + dt.timedelta(days=2), "symbol": "Y", "series": "BE", "open": 1.0, "high": 1.0, "low": 1.0,
                     "close": 1.0, "volume": 10, "suspect_jump": False})
        pq.write_table(pa.Table.from_pylist(rows), os.path.join(root, "processed", "x.parquet"))
        bars = {"X": [flat(0), flat(2)]}
        suspect = {}
        sha = D._merge_exit_series(root, {"cash_exit_series": {"file": "x.parquet", "series": ["BE", "BZ"]}}, bars,
                                   D0, D0 + dt.timedelta(days=10), suspect)
        self.assertTrue(sha)
        self.assertEqual([b["d"].day for b in bars["X"]], [1, 2, 3, 4])
        self.assertEqual([b.get("series", "EQ") for b in bars["X"]], ["EQ", "BE", "EQ", "BE"])
        self.assertFalse(any(b["u"] for b in bars["X"] if b.get("series")))
        self.assertNotIn("Y", bars)                                  # only symbols already in the data
        self.assertEqual(suspect, {"X": {D0 + dt.timedelta(days=3)}})

    def test_no_protocol_entry_changes_nothing(self):
        bars = {"X": [flat(0)]}
        self.assertIsNone(D._merge_exit_series("nowhere", {}, bars, D0, D0, {}))
        self.assertEqual(len(bars["X"]), 1)


if __name__ == "__main__":
    unittest.main()


class RevisionReports(unittest.TestCase):
    def test_a_later_revision_keeps_the_earlier_report(self):
        from pathlib import Path
        from unittest import mock
        from india_quant.research import runner as R
        tmp = Path(tempfile.mkdtemp())
        with mock.patch.object(R, "REPORTS", tmp), mock.patch.object(R, "ROOT", tmp):
            a = R.write_report("x@1", "revision_development", "FAIL", [], {}, [], "E1")
            b = R.write_report("x@1", "revision_development", "PASS", [], {}, [], "E2")
            c = R.write_report("x@1", "development", "PASS", [], {}, [], "E3")
        self.assertNotEqual(a, b)
        self.assertIn("E1", (tmp / a).read_text(encoding="utf-8"))
        self.assertIn("E2", (tmp / b).read_text(encoding="utf-8"))
        self.assertEqual(c, "x_v1_development.md")
