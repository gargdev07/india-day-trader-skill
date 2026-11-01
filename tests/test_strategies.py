"""The pre-registered strategies' building blocks (research/PREREGISTRATION.md)."""

import datetime
import unittest

from _load import load

bt = load("trader-backtest", "backtest")
scan = load("trader-scanner", "scan")


def bars(rows, start=datetime.date(2025, 1, 1)):
    out = []
    for i, r in enumerate(rows):
        o, h, l, c = r if isinstance(r, tuple) else (r, r + 1, r - 1, r)
        out.append({"d": start + datetime.timedelta(days=i), "o": o, "h": h, "l": l, "c": c, "v": 1})
    return out


class Series(unittest.TestCase):
    def test_sma(self):
        self.assertEqual(bt.sma_series([1, 2, 3, 4], 2), [None, 1.5, 2.5, 3.5])

    def test_rsi_matches_the_scanner(self):
        closes = [100 + ((i * 7) % 11) - 5 + i * 0.3 for i in range(80)]
        for n in (2, 14):
            self.assertAlmostEqual(bt.rsi_series(closes, n)[-1], scan.rsi(closes, n), places=9)

    def test_market_filter(self):
        rising = bars([100 + i for i in range(220)])
        mf = bt.market_filter(rising)
        self.assertFalse(mf[rising[100]["d"]])   # no 200-day average yet
        self.assertTrue(mf[rising[-1]["d"]])


class RunTrade(unittest.TestCase):
    def test_exit_signal_sells_the_next_open(self):
        b = bars([100, 100, (101, 102, 100, 101), (102, 103, 101, 102), (105, 106, 104, 105)])
        t = bt.run_trade(b, 0, 5.0, exit_fn=lambda j: j == 2, slip_bps=0)
        self.assertEqual((t["entry"], t["exit"], t["exit_why"], t["exit_date"]),
                         (100, 102, "exit signal", b[3]["d"].isoformat()))

    def test_rebalance_sells_at_that_open(self):
        b = bars([100, 100, 101, (104, 105, 103, 104)])
        t = bt.run_trade(b, 0, 5.0, hard_exit=3, slip_bps=0)
        self.assertEqual((t["exit"], t["exit_why"]), (104, "rebalance"))

    def test_stop_and_gap(self):
        b = bars([100, 100, (98, 99, 94, 95)])
        self.assertEqual(bt.run_trade(b, 0, 5.0, slip_bps=0)["exit_why"], "stop")
        b = bars([100, 100, (90, 91, 89, 90)])
        t = bt.run_trade(b, 0, 5.0, slip_bps=0)
        self.assertEqual((t["exit"], t["exit_why"]), (90, "stop (gap)"))

    def test_unfinished_trades_do_not_count(self):
        self.assertIsNone(bt.run_trade(bars([100, 100, 101]), 0, 5.0, max_days=10, slip_bps=0))


class Strategies(unittest.TestCase):
    def test_momentum_holds_a_month_and_trades_only_in_an_uptrend(self):
        n = 330
        index = bars([1000 + i for i in range(n)])
        charts = {"UP%d" % k: bars([100 + i * (0.2 + k * 0.05) for i in range(n)]) for k in range(12)}
        charts["DOWN"] = bars([300 - i * 0.5 for i in range(n)])
        g = bt.run_strategy("momentum_12_1", charts, index, dict(bt.DEFAULTS))
        mom = g["momentum_12_1"]
        self.assertTrue(mom)
        self.assertNotIn("DOWN", {t["symbol"] for t in mom})
        months = {}
        for t in mom:
            months.setdefault(t["signal_date"], set()).add(t["symbol"])
        self.assertTrue(all(len(v) <= 10 for v in months.values()))
        self.assertIn("UP11", next(iter(months.values())))   # the strongest is always picked
        self.assertTrue(all(t["exit_why"] in ("rebalance", "stop", "stop (gap)") for t in mom))

    def test_no_trades_when_the_market_is_below_its_200_day(self):
        n = 330
        index = bars([2000 - i for i in range(n)])
        charts = {"UP": bars([100 + i * 0.5 for i in range(n)])}
        for name in bt.STRATEGIES:
            g = bt.run_strategy(name, charts, index, dict(bt.DEFAULTS))
            self.assertEqual(g[name], [], name)
            self.assertEqual(g["baseline"], [], name)


if __name__ == "__main__":
    unittest.main()
