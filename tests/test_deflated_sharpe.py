"""Fix plan B8: the deflated Sharpe ratio and the monthly series it is computed on."""

import datetime as dt
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.research import stats as S  # noqa: E402


class DeflatedSharpe(unittest.TestCase):
    def test_expected_max_grows_with_trials_and_spread(self):
        self.assertEqual(S.expected_max_sharpe(1, 0.1), 0.0)
        a, b, c = S.expected_max_sharpe(10, 0.1), S.expected_max_sharpe(100, 0.1), S.expected_max_sharpe(100, 0.4)
        self.assertLess(a, b)
        self.assertAlmostEqual(c, 2 * b, places=9)                     # scales with the standard deviation
        self.assertAlmostEqual(S.expected_max_sharpe(100, 0.25), 1.2653, places=3)

    def test_probabilistic_sharpe(self):
        self.assertAlmostEqual(S.probabilistic_sharpe(0.0, 0.0, 100), 0.5)
        self.assertGreater(S.probabilistic_sharpe(0.3, 0.0, 100), 0.99)
        self.assertLess(S.probabilistic_sharpe(0.1, 0.2, 100), 0.5)

    def test_more_trials_deflate_more(self):
        r = random.Random(7)
        xs = [r.gauss(0.3, 1.0) for _ in range(120)]
        one = S.deflated_sharpe(xs, 1, 0.05)["dsr"]
        many = S.deflated_sharpe(xs, 300, 0.05)["dsr"]
        self.assertGreater(one, 0.99)
        self.assertLess(many, one)
        self.assertIsNone(S.deflated_sharpe([1.0, 2.0], 10, 0.05)["dsr"])

    def test_monthly_series_counts_empty_months(self):
        tr = [{"exit_date": dt.date(2024, 1, 5), "r_net": 1.0}, {"exit_date": dt.date(2024, 1, 20), "r_net": -0.5},
              {"exit_date": dt.date(2024, 3, 2), "r_net": 2.0}, {"exit_date": dt.date(2023, 12, 31), "r_net": 9.0}]
        self.assertEqual(S.monthly_r(tr, dt.date(2024, 1, 1), dt.date(2024, 4, 30)), [0.5, 0.0, 2.0, 0.0])


if __name__ == "__main__":
    unittest.main()
