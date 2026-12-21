"""india_quant.research.portfolio: one cash balance, real limits, no look-ahead (fix plan B1)."""

import datetime as dt
import gzip
import tempfile
import unittest
from pathlib import Path

from india_quant import costs as C
from india_quant.research import portfolio as P

D = [dt.date(2024, 1, 1) + dt.timedelta(days=i) for i in range(10)]
OPEN = {"risk_per_trade_pct": 1.0, "max_position_pct": 75.0, "max_order_value": None, "max_positions": None,
        "max_open_risk_pct": None, "max_gross_exposure_pct": None, "min_cash_buffer_pct": 0.0, "profile": "test"}


def trade(n, sym, e, x, entry, stop, exit_px):
    return {"n": n, "symbol": sym, "entry_date": D[e], "exit_date": D[x], "entry": entry, "stop": stop, "exit": exit_px,
            "exit_why": "", "reason": ""}


def flat(sym, px):
    return {sym: (list(D), [px] * len(D))}


class Ledger(unittest.TestCase):
    def test_one_trade_by_hand(self):
        closes = {"AAA": (D[:4], [101.0, 105.0, 110.0, 110.0])}
        sim = P.simulate([trade(0, "AAA", 0, 2, 100.0, 90.0, 110.0)], closes, D, OPEN)
        # Rs 1,000 risk / Rs 10 a share = 100 shares (the 75 % cap and cash allow more)
        self.assertEqual(sim["fills"][0]["shares"], 100)
        buy = C.order_costs("cash_delivery", D[0], "buy", 10000.0).total
        sell = C.order_costs("cash_delivery", D[2], "sell", 11000.0).total
        eq = {d: v for d, v, _ in sim["equity"]}
        self.assertAlmostEqual(eq[D[0]], 100000 - 10000 - buy + 100 * 101.0, places=6)
        self.assertAlmostEqual(eq[D[1]], 100000 - 10000 - buy + 100 * 105.0, places=6)
        self.assertAlmostEqual(eq[D[2]], 100000 - buy - sell + 1000.0, places=6)
        self.assertAlmostEqual(sim["fills"][0]["net"], round(1000.0 - buy - sell, 2), places=2)

    def test_intraday_costs_when_entry_and_exit_share_a_date(self):
        sim = P.simulate([trade(0, "AAA", 1, 1, 100.0, 99.0, 100.5)], flat("AAA", 100.0), D, OPEN)
        self.assertEqual(sim["fills"][0]["shares"], 750)                 # the 75 % position cap binds
        self.assertEqual(sim["fills"][0]["binding"], "position cap")
        exp = (C.order_costs("cash_intraday", D[1], "buy", 75000.0).total
               + C.order_costs("cash_intraday", D[1], "sell", 75375.0).total)
        self.assertAlmostEqual(sim["costs"], round(exp, 2), places=2)


    def test_data_end_is_a_mark_without_a_sale(self):
        t = dict(trade(0, "AAA", 0, 2, 100.0, 90.0, 110.0), exit_why="data ended")
        sim = P.simulate([t], {"AAA": (D[:3], [100.0, 105.0, 110.0])}, D, OPEN)
        self.assertEqual(sim["open_at_end"], 1)
        self.assertEqual(sim["fills"], [])
        buy_cost = C.order_costs("cash_delivery", D[0], "buy", 10000.0).total
        self.assertAlmostEqual(sim["equity"][-1][1], 101000.0 - buy_cost)
        self.assertAlmostEqual(sim["cash_end"], 90000.0 - buy_cost)


    def test_explicit_window_keeps_idle_sessions(self):
        window = D[0], D[-1]
        t = trade(0, "AAA", 2, 5, 100.0, 90.0, 110.0)
        sim = P.simulate([t], flat("AAA", 100.0), D, OPEN, window=window)
        self.assertEqual([row[0] for row in sim["equity"]], D)
        self.assertEqual(sim["equity"][0], (D[0], 100000.0, 0))
        self.assertEqual(sim["equity"][-1][1], sim["equity"][5][1])
        cash = P.simulate([], {}, D, OPEN, window=window)
        self.assertEqual(cash["equity"], [(d, 100000.0, 0) for d in D])


class Limits(unittest.TestCase):
    def test_position_count(self):
        lim = dict(OPEN, max_positions=1)
        sim = P.simulate([trade(0, "AAA", 0, 3, 100, 90, 100), trade(1, "BBB", 0, 3, 100, 90, 100)],
                         dict(flat("AAA", 100), **flat("BBB", 100)), D, lim)
        self.assertEqual(len(sim["fills"]), 1)
        self.assertEqual(sim["refused"][0]["symbol"], "BBB")
        self.assertIn("position count full", sim["refused"][0]["reason"])

    def test_open_risk_cap(self):
        lim = dict(OPEN, max_open_risk_pct=1.5)                 # Rs 1,500 of open risk
        sim = P.simulate([trade(0, "AAA", 0, 3, 100, 90, 100), trade(1, "BBB", 0, 3, 100, 90, 100)],
                         dict(flat("AAA", 100), **flat("BBB", 100)), D, lim)
        shares = {f["symbol"]: f["shares"] for f in sim["fills"]}
        self.assertEqual(shares["AAA"], 100)                   # Rs 1,000
        self.assertEqual(shares["BBB"], 50)                    # only Rs 500 of risk left
        self.assertEqual([f["binding"] for f in sim["fills"] if f["symbol"] == "BBB"], ["open-risk cap"])

    def test_symbol_already_held(self):
        sim = P.simulate([trade(0, "AAA", 0, 5, 100, 90, 100), trade(1, "AAA", 2, 6, 100, 90, 100)],
                         flat("AAA", 100), D, OPEN)
        self.assertEqual(len(sim["fills"]), 1)
        self.assertEqual(sim["refused"][0]["reason"], "symbol already held")

    def test_cash_never_negative_and_same_day_exit_does_not_fund_an_entry(self):
        lim = dict(OPEN, risk_per_trade_pct=100.0, max_position_pct=100.0)
        trades = [trade(0, "AAA", 0, 2, 100, 99, 100), trade(1, "BBB", 2, 4, 100, 99, 100)]
        sim = P.simulate(trades, dict(flat("AAA", 100), **flat("BBB", 100)), D, lim)
        for d, v, m in sim["equity"]:
            self.assertGreaterEqual(v - m, -1e-6, d)           # cash = equity - positions
        self.assertEqual(sim["refused"][0]["symbol"], "BBB")   # AAA's money comes back only after the entry

    def test_cash_buffer(self):
        lim = dict(OPEN, risk_per_trade_pct=100.0, max_position_pct=100.0, min_cash_buffer_pct=10.0)
        sim = P.simulate([trade(0, "AAA", 0, 2, 100, 99, 100)], flat("AAA", 100), D, lim)
        self.assertLessEqual(sim["fills"][0]["shares"] * 100, 90000)

    def test_live_profile_reads_the_one_shared_file(self):
        from india_quant import limits as L
        shared = L.load()
        for sid, name in (("intraday_orb", "trading"), ("momentum_12_1", "portfolio")):
            live, sl = P.live_limits(strategy=sid), L.sleeve(shared, name)
            for k in L.SLEEVE + L.ACCOUNT:
                self.assertEqual(live[k], sl[k], (sid, k))
            self.assertTrue(live["engine_parity"])

    def test_live_profile_rejects_instead_of_shrinking(self):
        live = dict(P.live_limits(), max_open_risk_pct=0.6, max_strategy_risk_pct=0.6)
        sim = P.simulate([trade(0, "AAA", 0, 3, 100, 90, 100), trade(1, "BBB", 0, 3, 100, 90, 100)],
                         dict(flat("AAA", 100), **flat("BBB", 100)), D, live)
        self.assertEqual(sim["fills"][0]["shares"], 50)        # Rs 500 risk (0.5 %) / Rs 10
        self.assertEqual(len(sim["fills"]), 1)
        self.assertIn("open-risk cap full", sim["refused"][0]["reason"])


class NoLookAhead(unittest.TestCase):
    def test_a_size_never_depends_on_later_prices(self):
        trades = [trade(0, "AAA", 0, 6, 100, 90, 120), trade(1, "BBB", 3, 6, 50, 45, 55)]
        a = {"AAA": (list(D), [100, 101, 102, 103, 104, 105, 106, 107, 108, 109]), **flat("BBB", 50)}
        b = {"AAA": (list(D), [100, 101, 102, 103, 900, 1, 50, 7, 8, 9]), **flat("BBB", 50)}
        sa, sb = P.simulate(trades, a, D, OPEN), P.simulate(trades, b, D, OPEN)
        self.assertEqual([f["shares"] for f in sa["fills"]], [f["shares"] for f in sb["fills"]])
        self.assertEqual([v for _, v, _ in sa["equity"][:4]], [v for _, v, _ in sb["equity"][:4]])


    def test_same_session_close_cannot_change_morning_entry(self):
        limits = dict(OPEN, max_gross_exposure_pct=15.0)
        trades = [trade(0, "AAA", 0, 3, 100, 90, 100), trade(1, "BBB", 1, 3, 100, 90, 100)]
        a = {**flat("AAA", 100), **flat("BBB", 100)}
        b = {**a, "AAA": (list(D), [100, 900] + [100] * (len(D) - 2))}
        first = P.simulate(trades, a, D, limits)
        second = P.simulate(trades, b, D, limits)
        self.assertEqual(first["fills"], second["fills"])
        self.assertEqual(first["refused"], second["refused"])
        self.assertEqual([f["shares"] for f in second["fills"]], [100, 49])
        self.assertNotEqual(first["equity"][1], second["equity"][1])

    def test_weighted_positions_honor_value_and_quantity_limits(self):
        limits = dict(P.live_limits(strategy="momentum_12_1"), max_order_value=6000)
        order = {"entry": 100, "stop": None, "weight": 0.5}
        self.assertEqual(P._engine_size(order, 10, limits, 70000, 70000, 0, 0),
                         (60, "largest order", None))
        self.assertEqual(P._engine_size(order, 10, dict(limits, max_order_qty=40), 70000, 70000, 0, 0),
                         (40, "quantity", None))


class Inputs(unittest.TestCase):
    def test_non_cash_trades_are_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.csv.gz"
            with gzip.open(p, "wt", encoding="utf-8") as fh:
                fh.write("symbol,entry_date,exit_date,entry,stop,exit,segment\nNIFTY,2024-01-01,2024-01-05,1,0.5,2,futures\n")
            with self.assertRaises(ValueError):
                P.read_trades(p)

    def test_undo_splits(self):
        xs = [(D[0], 1200.0), (D[1], 1210.0), (D[2], 121.5), (D[3], 122.0)]
        out, splits = P.undo_splits(xs)
        self.assertEqual(len(splits), 1)
        self.assertAlmostEqual(out[D[0]], 1200.0 * 121.5 / 1210.0)
        self.assertEqual(out[D[3]], 122.0)


class Metrics(unittest.TestCase):
    def test_cagr_and_drawdown(self):
        s = [(dt.date(2020, 1, 1), 100.0), (dt.date(2020, 7, 1), 150.0), (dt.date(2020, 9, 1), 120.0),
             (dt.date(2021, 1, 1), 200.0)]
        m = P.metrics(s, 100.0)
        self.assertAlmostEqual(m["total_return_pct"], 100.0)
        self.assertAlmostEqual(m["cagr_pct"], round(100 * (2 ** (365.25 / 366) - 1), 2))
        self.assertAlmostEqual(m["max_drawdown_pct"], 20.0)
        self.assertEqual(m["max_drawdown_trough"], "2020-09-01")


if __name__ == "__main__":
    unittest.main()
