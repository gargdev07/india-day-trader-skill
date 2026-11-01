"""trader-backtest daily: the scanner's daily setups traded from the next open, with delivery costs."""

import datetime
import unittest

from _load import load

bt = load("trader-backtest", "backtest")


def bars(prices, spread=1.0, start=datetime.date(2026, 1, 1)):
    """Daily bars from (open, high, low, close) tuples, or closes (h/l = close +- spread)."""
    out = []
    for i, p in enumerate(prices):
        o, h, l, c = p if isinstance(p, tuple) else (p, p + spread, p - spread, p)
        out.append({"d": start + datetime.timedelta(days=i), "o": o, "h": h, "l": l, "c": c, "v": 1000000})
    return out


class DailyCosts(unittest.TestCase):
    def test_delivery_costs_include_stt_both_sides_and_dp(self):
        buy = bt.order_costs(10000, "buy", bt.DELIVERY)
        sell = bt.order_costs(10000, "sell", bt.DELIVERY)
        self.assertAlmostEqual(buy, 10 + 0.297 + 0.01 + 0.18 * 0.307 + 1.5, places=4)
        self.assertAlmostEqual(sell, 10 + 0.297 + 0.01 + 0.18 * 0.307 + 15.34, places=4)

    def test_intraday_costs_have_no_dp_charge(self):
        self.assertAlmostEqual(bt.order_costs(10000, "sell") - bt.order_costs(10000, "buy"),
                               2.5 - 0.3, places=4)  # STT on the sell, stamp on the buy


class DailyTrade(unittest.TestCase):
    def setUp(self):
        self.flat = [100.0] * 15                       # ATR 2 (high - low)

    def test_stop_atr_and_target(self):
        b = bars(self.flat + [100.0, (100.0, 101.0, 96.5, 97.0)])
        t = bt.daily_trade(b, 15, "swing", days=1, atr_stop=1.5, target_r=2.0, slip_bps=0)
        self.assertEqual((t["entry"], t["stop"], t["target"]), (100.0, 97.0, 106.0))
        self.assertEqual((t["exit"], t["exit_why"], t["r"]), (97.0, "stop", -1.0))

    def test_a_gap_down_fills_at_the_open(self):
        b = bars(self.flat + [100.0, (100.0, 101.0, 99.0, 100.0), (95.0, 96.0, 94.0, 95.0)])
        t = bt.daily_trade(b, 15, "swing", days=2, atr_stop=1.5, target_r=2.0, slip_bps=0)
        self.assertEqual((t["exit"], t["exit_why"]), (95.0, "stop (gap)"))
        self.assertLess(t["r"], -1)

    def test_target_and_time_exit(self):
        b = bars(self.flat + [100.0, (100.0, 107.0, 99.5, 106.5)])
        t = bt.daily_trade(b, 15, "swing", days=1, slip_bps=0)
        self.assertEqual(t["exit_why"], "target")
        b = bars(self.flat + [100.0, (100.0, 102.0, 99.0, 101.0), (101.0, 102.0, 100.0, 101.5)])
        t = bt.daily_trade(b, 15, "swing", days=2, slip_bps=0)
        self.assertEqual((t["exit_why"], t["exit"]), ("time", 101.5))

    def test_both_touched_counts_as_the_stop(self):
        b = bars(self.flat + [100.0, (100.0, 107.0, 96.0, 101.0)])
        self.assertEqual(bt.daily_trade(b, 15, "day", atr_stop=1.5, slip_bps=0)["exit_why"], "stop")

    def test_no_trade_without_enough_future_bars(self):
        b = bars(self.flat + [100.0, 101.0])
        self.assertIsNone(bt.daily_trade(b, 15, "swing", days=5))


class DailyRun(unittest.TestCase):
    def test_uses_the_scanners_setups_and_a_baseline(self):
        scan = bt.load_scanner()
        closes = [100.0 + (i % 3) * 0.1 for i in range(80)] + [110.0] + [111.0] * 10   # a 20-day breakout
        groups = bt.daily_backtest({"X": bars(closes)}, scan, dict(bt.DEFAULTS), "swing", 5, 1.5, 2.0, 3.0)
        self.assertTrue(groups["breakout_20d"])
        self.assertEqual(groups["breakout_20d"][0]["signal_date"], bars(closes)[80]["d"].isoformat())
        self.assertGreater(len(groups["baseline"]), len(groups["breakout_20d"]))
        for t in groups["baseline"]:
            self.assertLess(t["r_net"], t["r"] + 1e-9)   # costs only ever take away

    def test_one_trade_per_stock_at_a_time(self):
        scan = bt.load_scanner()
        g = bt.daily_backtest({"X": bars([100.0] * 120)}, scan, dict(bt.DEFAULTS), "swing", 5, 1.5, 2.0, 0)
        days = [datetime.date.fromisoformat(t["entry_date"]) for t in g["baseline"]]
        self.assertTrue(all((b - a).days >= 5 for a, b in zip(days, days[1:])))


if __name__ == "__main__":
    unittest.main()
