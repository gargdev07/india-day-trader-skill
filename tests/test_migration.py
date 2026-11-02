"""Phase 1c: the skills run on the india_quant core (calendar, costs, data), with fallbacks."""

import datetime as dt
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from _load import load  # noqa: E402
from india_quant import config, costs  # noqa: E402
from india_quant.data import pipeline  # noqa: E402
from india_quant.data.store import RawStore  # noqa: E402

D = dt.date
CAL_SKILLS = [("trader-alerts", "alerts"), ("trader-backtest", "backtest"), ("trader-entry", "entry"),
              ("trader-exit", "exit"), ("trader-flows", "flows"), ("trader-risk", "check"),
              ("trader-scanner", "scan")]
FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx", "nse")


def core_holidays():
    doc = config.load("calendar/nse.json")
    out = {}
    for y in doc["years"].values():
        out.update(y["holidays"])
    return out


class Calendar(unittest.TestCase):
    def test_every_calendar_skill_reads_the_core(self):
        want = core_holidays()
        for folder, name in CAL_SKILLS:
            m = load(folder, name)
            self.assertEqual(m.HOLIDAY_SOURCE, "india_quant", folder)
            self.assertEqual(set(m.NSE_HOLIDAYS), set(want), folder)

    def test_embedded_tables_still_match_the_core(self):
        # the fallback must not drift: each skill's embedded copy equals the core config
        want = set(core_holidays())
        for folder, name in CAL_SKILLS:
            m = load(folder, name)
            m._core = lambda: None
            embedded, years, source = m._core_holidays(m.NSE_HOLIDAYS)
            self.assertEqual(source, "embedded", folder)
            self.assertEqual(set(embedded), want, folder)

    def test_a_broken_core_config_falls_back_loudly(self):
        m = load("trader-risk", "check")
        real = config.load
        config.load = lambda *a, **k: (_ for _ in ()).throw(config.ConfigError("broken"))
        try:
            _, _, source = m._core_holidays({"2026-01-26": "Republic Day"})
        finally:
            config.load = real
        self.assertEqual(source, "embedded (core config unreadable)")


class Costs(unittest.TestCase):
    def test_backtest_uses_the_dated_schedule(self):
        bt = load("trader-backtest", "backtest")
        self.assertTrue(bt.COST_SOURCE.startswith("india_quant"))
        got = bt.trade_costs("cash_intraday", "2026-10-30", "2026-10-30", 72814, 73000)
        self.assertAlmostEqual(got, costs.round_trip("cash_intraday", D(2026, 10, 30), 72814, 73000)[0])
        # a swing is charged at each order's own date
        got = bt.trade_costs("cash_delivery", "2023-03-31", "2023-04-03", 50000, 50000)
        want = costs.order_costs("cash_delivery", D(2023, 3, 31), "buy", 50000).total + \
            costs.order_costs("cash_delivery", D(2023, 4, 3), "sell", 50000).total
        self.assertAlmostEqual(got, want)

    def test_a_config_override_uses_the_flat_formula(self):
        bt = load("trader-backtest", "backtest")
        custom = dict(bt.COSTS, brokerage_cap=0.0)
        self.assertAlmostEqual(bt.trade_costs("cash_intraday", "2026-10-30", "2026-10-30", 1e5, 1e5, custom),
                               bt.order_costs(1e5, "buy", custom) + bt.order_costs(1e5, "sell", custom))

    def test_goal_uses_the_dated_schedule(self):
        goal = load("trader-goal", "goal")
        self.assertTrue(goal.COST_SOURCE.startswith("india_quant"))
        g = goal.Goal(3000, 2000, 800)
        t = {"date": "2026-10-30", "entry": 100.0, "exit": 101.0}
        gross, cost = g.pnl(t, 10)
        self.assertAlmostEqual(cost, costs.round_trip("cash_intraday", D(2026, 10, 30), 1000, 1010)[0])


class SymbolChanges(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        store = RawStore(self.tmp.name)
        with open(os.path.join(FX, "symbolchange_trim.csv"), "rb") as fh:
            store.put("nse", "reference", "symbolchange_2026-11-02.csv", fh.read(), "fixture")
        self.changes = pipeline.symbol_changes(store)

    def tearDown(self):
        self.tmp.cleanup()

    def test_real_renames(self):
        cur = lambda s, d: pipeline.current_symbol(s, d, self.changes)
        self.assertEqual(cur("ZOMATO", D(2024, 1, 2)), "ETERNAL")
        self.assertEqual(cur("LTI", D(2022, 1, 3)), "LTM")            # LTI -> LTIM (2022) -> LTM (2026)
        self.assertEqual(cur("LTIM", D(2024, 1, 2)), "LTM")
        self.assertEqual(cur("LTIM", D(2026, 3, 2)), "LTIM")          # after the rename: a different listing
        self.assertEqual(cur("TATAMOTORS", D(2025, 1, 2)), "TMPV")
        self.assertEqual(cur("INFY", D(2024, 1, 2)), "INFY")


class SuspectTrades(unittest.TestCase):
    def test_trades_touching_a_suspect_jump_are_removed(self):
        bt = load("trader-backtest", "backtest")
        bars = [{"d": D(2025, 1, 1) + dt.timedelta(days=i)} for i in range(40)]
        t = lambda sig, xi: {"symbol": "X", "signal_date": bars[sig]["d"].isoformat(), "exit_index": xi}
        groups = {"s": [t(5, 8), t(20, 25), t(30, 35)]}
        # a jump on day 24: 20-25 holds over it; 30-35 looks back 7 days (23-35) onto it; 5-8 is clear
        removed = bt.drop_suspect(groups, {"X": bars}, {"X": {bars[24]["d"]}}, lookback=7)
        self.assertEqual(removed, {"s": 2})
        self.assertEqual([x["signal_date"] for x in groups["s"]], [bars[5]["d"].isoformat()])
        groups = {"s": [t(5, 8), t(20, 25), t(30, 35)]}
        self.assertEqual(bt.drop_suspect(groups, {"X": bars}, {"X": {bars[24]["d"]}}, lookback=3), {"s": 1})


if __name__ == "__main__":
    unittest.main()
