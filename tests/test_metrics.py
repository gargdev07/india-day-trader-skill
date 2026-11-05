"""The directive's fuller metric list: every number below is worked out by hand from the trades."""

import datetime as dt
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.research import stats as S  # noqa: E402


def tr(entry, exit_, r, gross=100.0, costs=10.0, symbol="X", **kw):
    t = {"symbol": symbol, "signal_date": entry, "entry_date": entry, "exit_date": exit_, "r": r, "r_net": r,
         "gross": gross, "costs": costs, "net": gross - costs, "entry": 100.0, "exit": 110.0, "shares": 2}
    t.update(kw)
    return t


D = dt.date


class TestPerformance(unittest.TestCase):
    def setUp(self):
        self.trades = [tr(D(2024, 1, 1), D(2024, 1, 10), 1.0, gross=300.0),
                       tr(D(2024, 1, 5), D(2024, 1, 20), -0.5, gross=-100.0),
                       tr(D(2024, 3, 1), D(2024, 3, 2), -0.5, gross=-100.0),
                       tr(D(2024, 3, 3), D(2024, 3, 4), -0.5, gross=-100.0),
                       tr(D(2024, 4, 1), D(2024, 4, 30), 2.0, gross=400.0)]
        self.p = S.performance(self.trades)

    def test_empty(self):
        self.assertEqual(S.performance([]), {"trades": 0})

    def test_monthly_keeps_empty_months(self):
        m = self.p["monthly"]
        self.assertEqual(list(m), ["2024-01", "2024-02", "2024-03", "2024-04"])
        self.assertEqual(m["2024-01"], {"trades": 2, "sum_r_net": 0.5, "net_inr": 180.0})
        self.assertEqual(m["2024-02"], {"trades": 0, "sum_r_net": 0.0, "net_inr": 0.0})
        self.assertEqual(self.p["positive_months"], 0.5)

    def test_sharpe_and_sortino_on_monthly_r(self):
        xs = [0.5, 0.0, -1.0, 2.0]
        avg = sum(xs) / 4
        sd = math.sqrt(sum((x - avg) ** 2 for x in xs) / 3)
        self.assertAlmostEqual(self.p["sharpe"], avg / sd * math.sqrt(12), places=3)
        self.assertAlmostEqual(self.p["sortino"], avg / math.sqrt(1.0 / 4) * math.sqrt(12), places=3)

    def test_recovery_factor(self):
        # equity 1.0, 0.5, 0.0, -0.5, 1.5: drawdown 1.5, total 1.5
        self.assertEqual(self.p["recovery_factor"], 1.0)

    def test_tail_loss(self):
        self.assertEqual(self.p["worst_trade_r"], -0.5)
        self.assertEqual(self.p["tail_loss_5pct_r"], -0.5)
        self.assertEqual(self.p["worst_month_r"], -1.0)
        self.assertAlmostEqual(S.tail_loss(list(range(-10, 30)), 5), -9.5)    # worst 2 of 40
        self.assertIsNone(S.tail_loss([]))

    def test_consecutive_losses_in_exit_order(self):
        self.assertEqual(self.p["max_consecutive_losses"], 3)
        scrambled = [self.trades[i] for i in (4, 2, 0, 3, 1)]
        self.assertEqual(S.performance(scrambled)["max_consecutive_losses"], 3)

    def test_zero_counts_as_a_loss_run(self):
        p = S.performance([tr(D(2024, 1, 1), D(2024, 1, 2), 0.0), tr(D(2024, 1, 3), D(2024, 1, 4), -1.0)])
        self.assertEqual(p["max_consecutive_losses"], 2)

    def test_costs_against_gross(self):
        self.assertEqual(self.p["cost_to_gross_profit"], round(50 / 700, 4))
        self.assertEqual(self.p["cost_to_total_gross"], round(50 / 400, 4))
        losers = [tr(D(2024, 1, 1), D(2024, 1, 2), -1.0, gross=-5.0)]
        self.assertIsNone(S.performance(losers)["cost_to_gross_profit"])
        self.assertIsNone(S.performance(losers)["cost_to_total_gross"])

    def test_exposure_counts_overlap_once(self):
        # Jan 1-20 (20 days, two trades overlap), Mar 1-2, Mar 3-4, Apr 1-30 = 54 of the 121 days Jan 1 - Apr 30
        self.assertEqual(self.p["exposure"], round(54 / 121, 4))
        self.assertEqual(self.p["avg_open_positions"], round((10 + 16 + 2 + 2 + 30) / 121, 3))

    def test_a_fixed_period_widens_the_denominators(self):
        p = S.performance(self.trades, start=D(2023, 1, 1), end=D(2024, 12, 31))
        self.assertEqual(len(p["monthly"]), 24)
        self.assertEqual(p["exposure"], round(54 / 731, 4))
        self.assertEqual(p["round_trips_per_year"], round(5 / (731 / 365.25), 1))

    def test_turnover_cash_from_prices(self):
        years = 121 / 365.25
        self.assertEqual(self.p["turnover_inr_per_year"], round(5 * 420.0 / years, 0))

    def test_turnover_recorded_beats_prices_and_derivatives_need_it(self):
        recorded = [tr(D(2024, 1, 1), D(2024, 12, 31), 1.0, segment="futures", turnover_inr=1000.0)]
        self.assertAlmostEqual(S.performance(recorded)["turnover_inr_per_year"], 1000.0 / (366 / 365.25), delta=1)
        unknown = [tr(D(2024, 1, 1), D(2024, 12, 31), 1.0, segment="options")]
        self.assertIsNone(S.performance(unknown)["turnover_inr_per_year"])

    def test_string_dates_from_saved_trade_files(self):
        strs = [tr("2024-01-01", "2024-01-10", 1.0, signal_date="2024-01-01"), tr("2024-02-01", "2024-02-02", -1.0)]
        self.assertEqual(S.performance(strs)["trades"], 2)

    def test_flat_series_has_no_ratio(self):
        p = S.performance([tr(D(2024, 1, 1), D(2024, 1, 2), 1.0)])
        self.assertIsNone(p["sharpe"])
        self.assertIsNone(p["sortino"])
        self.assertIsNone(p["recovery_factor"])


class TestReport(unittest.TestCase):
    def report(self):
        import importlib.util
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "metrics_report.py")
        spec = importlib.util.spec_from_file_location("metrics_report", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_a_data_revision_wins_over_the_first_run(self):
        m = self.report()
        recs = [{"strategy": "a@1", "kind": "development", "id": 1}, {"strategy": "a@1", "kind": "revision_development", "id": 2},
                {"strategy": "b@1", "kind": "reference", "id": 3}, {"strategy": "c@1", "kind": "holdout", "id": 4}]
        self.assertEqual({k: v["id"] for k, v in m.latest_runs(recs).items()}, {"a@1": 2, "b@1": 3})

    def test_a_changed_trade_file_is_refused(self):
        import gzip
        import tempfile
        m = self.report()
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.csv.gz")
            with gzip.open(p, "wt") as fh:
                fh.write("symbol,entry,r_net\nX,100,1.5\n")
            self.assertEqual(m.read_trades(p)[0]["r_net"], 1.5)
            with self.assertRaises(SystemExit):
                m.read_trades(p, sha="0" * 64)


if __name__ == "__main__":
    unittest.main()
