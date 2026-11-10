"""The execution-liquidity policy (config/execution/liquidity.json v1, engine 5, protocol v17)."""

import copy
import datetime as dt
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

from india_quant import config  # noqa: E402
from india_quant import liquidity as L  # noqa: E402
from india_quant.live import bridge as B  # noqa: E402
from india_quant.options import chain as OC  # noqa: E402
from india_quant.options import sim as OS  # noqa: E402
from india_quant.options.sim import Leg, Structure  # noqa: E402
from india_quant.research import cost_check as K  # noqa: E402
from india_quant.research import options_check as OK  # noqa: E402
from india_quant.strategy import sim  # noqa: E402
from india_quant.strategy.base import ExitPlan  # noqa: E402
from test_options import D0, rows_for, weekdays  # noqa: E402

POL = L.policy()
SIZING = dict(sim.DEFAULT_SIZING, liquidity=POL)


def bars_with(vols, px=100.0):
    return [{"d": dt.date(2024, 1, 1) + dt.timedelta(days=k), "o": px, "h": px + 1, "l": px - 1, "c": px, "v": v, "u": True}
            for k, v in enumerate(vols)]


def trade_on(bars, i=None, max_bars=3, stop=5.0):
    i = len(bars) - 1 - max_bars - 1 if i is None else i
    t = sim.run_daily(bars, i, ExitPlan(stop, max_bars=max_bars))
    t.update(symbol="X", signal_date=bars[i]["d"])
    return t, i


class StockEntry(unittest.TestCase):
    def test_volume_caps_the_risk_quantity(self):
        bars = bars_with([10000] * 30)                          # 1 % of 10,000 = 100 shares
        t, _ = trade_on(bars)
        self.assertTrue(sim.size_and_cost(t, SIZING, bars=bars))
        self.assertEqual((t["shares"], t["sizing"]["by_risk"]), (99, 198))    # Rs 10,000 traded value / Rs 100.03; risk allows 198
        bars2 = bars_with([2000] * 30)
        t2, _ = trade_on(bars2)
        sim.size_and_cost(t2, SIZING, bars=bars2)
        self.assertEqual((t2["shares"], t2["sizing"]["binding"]), (19, "liquidity"))   # Rs 2,000 / Rs 100.03

    def test_risk_binds_when_liquidity_is_ample(self):
        bars = bars_with([10 ** 7] * 30)
        t, _ = trade_on(bars)
        sim.size_and_cost(t, SIZING, bars=bars)
        self.assertEqual(t["sizing"]["binding"], "risk")
        self.assertEqual(t["shares"], t["sizing"]["by_risk"])

    def test_zero_volume_security_is_skipped_with_a_reason(self):
        bars = bars_with([0] * 30)
        t, _ = trade_on(bars)
        self.assertFalse(sim.size_and_cost(t, SIZING, bars=bars))
        self.assertEqual(t["skip_reason"], "below 1 share after the liquidity cap")

    def test_low_turnover_caps_by_traded_value(self):
        bars = bars_with([20000] * 30, px=1.0)                   # Rs 20,000 a day traded: 1 % = Rs 200
        self.assertEqual(L.stock_entry_cap(bars, 25, 50.0, POL)[0], 4)    # Rs 200 / Rs 50 a share, not 200 shares

    def test_a_volume_spike_does_not_lift_the_cap(self):
        vols = [5000] * 30
        vols[24] = 5_000_000
        self.assertEqual(L.stock_entry_cap(bars_with(vols), 25, 100.0, POL)[0], 50)   # the median ignores one spike

    def test_lookback_boundary_is_exactly_the_last_20_completed_sessions(self):
        vols = [10 ** 6] * 10 + [1000] * 20 + [10 ** 6] * 5
        bars = bars_with(vols)
        cap, info = L.stock_entry_cap(bars, 29, 100.0, POL)
        self.assertEqual((cap, info["sessions"], info["median_volume"]), (10, 20, 1000))
        self.assertEqual(L.stock_entry_cap(bars, 29, 100.0, POL, lookback=60)[1]["sessions"], 30)

    def test_no_look_ahead_the_order_session_and_later_never_count(self):
        bars = bars_with([3000] * 40)
        a = L.stock_entry_cap(bars, 25, 100.0, POL)
        later = copy.deepcopy(bars)
        for b in later[26:]:
            b["v"] = 10 ** 9                                     # the entry session and everything after
        self.assertEqual(L.stock_entry_cap(later, 25, 100.0, POL), a)
        self.assertEqual(L.stock_exit_capacity(bars, 30, POL), L.stock_exit_capacity(later[:30] + bars[30:], 30, POL))


class StockExit(unittest.TestCase):
    def test_exit_never_blocked_residual_carried_to_later_opens(self):
        vols = [20000] * 26 + [1000] * 20                        # volume dries up after entry, for longer than half the lookback
        bars = bars_with(vols)
        t, _ = trade_on(bars, i=24, max_bars=15)
        self.assertTrue(sim.size_and_cost(t, SIZING, bars=bars))
        self.assertEqual(sum(f["qty"] for f in t["exit_fills"]), t["shares"])
        self.assertEqual(t["exit_fills"][0]["how"], "time")
        self.assertEqual(t["exit_fills"][0]["qty"], 10)          # 1 % of the trailing median, which fell to 1,000
        self.assertTrue(all(f["how"].startswith("residual") for f in t["exit_fills"][1:]))
        self.assertGreater(t["residual_sessions"], 0)
        self.assertEqual(t["segment"], "cash_delivery")

    def test_split_exit_reconciles_and_audits(self):
        bars = bars_with([20000] * 26 + [1000] * 20)
        t, _ = trade_on(bars, i=24, max_bars=15)
        sim.size_and_cost(t, SIZING, bars=bars)
        self.assertIn("exit_fills", t)
        ds = type("D", (), {"bars": {"X": bars}})()
        self.assertEqual(K.reconcile([t], ds, "per_stock")["by_problem"], {})

    def test_residual_runs_out_of_data_closes_at_the_last_close_flagged(self):
        bars = bars_with([20000] * 26 + [0] * 25)
        t, _ = trade_on(bars, i=24, max_bars=15)
        sim.size_and_cost(t, SIZING, bars=bars)
        self.assertIn("data ended", t["exit_fills"][-1]["how"])

    def test_unsplit_exit_costs_exactly_as_before(self):
        bars = bars_with([10 ** 6] * 30)
        a, _ = trade_on(bars)
        b = copy.deepcopy(a)
        sim.size_and_cost(a, sim.DEFAULT_SIZING, bars=bars)          # no policy
        sim.size_and_cost(b, SIZING, bars=bars)
        self.assertNotIn("exit_fills", b)
        self.assertEqual({k: a[k] for k in ("shares", "costs", "net", "r_net")}, {k: b[k] for k in ("shares", "costs", "net", "r_net")})


class OptionsThinExit(unittest.TestCase):
    def setUp(self):
        self.days = weekdays(D0, 20)
        self.exp = self.days[-1]
        self.legs = [Leg(20500.0, "CE", -1), Leg(21000.0, "CE", 1), Leg(19500.0, "PE", -1), Leg(19000.0, "PE", 1)]

    def chain(self, thin=(), dead_until=None):
        rows = rows_for(self.days, [20000.0] * 20, [self.exp], lot=50)
        dec = self.days[-3]                                      # the session before the planned exit (one weekday left)
        for r in rows:
            if (r["strike"], r["option_type"]) in thin:
                if r["date"] == dec:
                    r["contracts"] = 50                          # under 100: no capacity for one lot at 1 %
                if r["date"] == self.days[-2] and dead_until:
                    r["contracts"], r["open"] = 0, 0.0
        return OC.Chain(rows)

    def trade(self, legs, ch, **kw):
        t = OS.run_structure(ch, "NIFTY", self.days, 0, Structure("x", self.exp, legs, 20000.0, 1, **kw), 100.0, liquidity=POL)
        if isinstance(t, dict):
            t.update(symbol="NIFTY", signal_date=self.days[0])
        return t

    def test_liquid_exit_unchanged(self):
        ch = self.chain()
        a = OS.run_structure(ch, "NIFTY", self.days, 0, Structure("x", self.exp, self.legs, 20000.0, 1), 100.0)
        b = self.trade(self.legs, ch)
        self.assertEqual({k: a[k] for k in ("exit_index", "exit", "costs", "net")}, {k: b[k] for k in ("exit_index", "exit", "costs", "net")})

    def test_thin_short_leg_fills_late_and_keeps_its_hedge(self):
        ch = self.chain(thin={(20500.0, "CE")})
        t = self.trade(self.legs, ch)
        legs = {(g["strike"], g["option_type"]): g for g in t["legs"]}
        short, hedge, other = legs[(20500.0, "CE")], legs[(21000.0, "CE")], legs[(19500.0, "PE")]
        self.assertEqual(short["exit_priced_by"], OS.DELAYED)
        self.assertEqual(short["exit_slippage_bps"], POL["options"]["thin_slippage_bps"])
        self.assertEqual(hedge["exit_date"], short["exit_date"])          # the long call stays while the short call is open
        self.assertEqual(other["exit_date"], short["planned_exit_date"])  # the put spread leaves as planned
        self.assertGreater(t["legging_sessions"], 0)
        self.assertEqual(OK.reconcile([t])["by_problem"], {})
        self.assertEqual(OK.audit_fills([t], ch, 100.0)["by_problem"], {})

    def test_thin_leg_with_no_later_trade_settles_at_expiry(self):
        ch = self.chain(thin={(20500.0, "CE")}, dead_until=True)
        t = self.trade(self.legs, ch)
        short = [g for g in t["legs"] if g["strike"] == 20500.0][0]
        self.assertIn(short["exit_priced_by"], (OS.SETTLED, OS.DELAYED))
        self.assertTrue(OK.reconcile([t])["clean"])

    def test_partial_lot_capacity_delays_the_whole_leg(self):
        """Lots are indivisible: a 2-lot leg with capacity for 1 is treated as thin as a whole (no strategy trades 2 lots a leg)."""
        rows = rows_for(self.days, [20000.0] * 20, [self.exp], lot=50)
        for r in rows:
            if r["date"] == self.days[-3] and r["strike"] == 20000.0 and r["option_type"] == "CE":
                r["contracts"] = 150                            # capacity floor(1.5) = 1 lot
        t = self.trade([Leg(20000.0, "CE", 2)], OC.Chain(rows))
        self.assertEqual(t["legs"][0]["exit_priced_by"], OS.DELAYED)
        self.assertEqual(t["legs"][0]["qty_exited"], 100)

    def test_unmatched_short_is_caught(self):
        ch = self.chain(thin={(20500.0, "CE")})
        t = self.trade(self.legs, ch)
        broken = copy.deepcopy(t)
        g = [x for x in broken["legs"] if x["strike"] == 20500.0][0]
        g.update(qty_exited=0, open_qty=g["qty_filled"])
        self.assertIn("unclosed short leg", OK.reconcile([broken])["by_problem"])

    def test_missing_quote_and_depth_are_explicit(self):
        lq = OK.liquidity([], 100)
        self.assertEqual((lq["spreads"], lq["depth"]), ("not measurable: no bid/ask history", "not measurable: no order-book history"))


class Scenarios(unittest.TestCase):
    def test_scenarios_are_ordered_and_labelled_estimates(self):
        sc = POL["scenarios"]
        for k in ("cash_slippage_bps", "options_slippage_bps", "futures_slippage_bps"):
            self.assertLess(sc["base"][k], sc["adverse"][k])
            self.assertLess(sc["adverse"][k], sc["severe"][k])
        self.assertIn("ESTIMATES", sc["source"])

    def test_scenario_slippage_raises_costs_monotonically(self):
        bars = bars_with([10 ** 6] * 30)
        out = []
        for name in ("base", "adverse", "severe"):
            t = sim.run_daily(bars, 20, ExitPlan(5.0, max_bars=3), POL["scenarios"][name]["cash_slippage_bps"])
            sim.size_and_cost(t, SIZING, bars=bars)
            out.append(t["net"])
        self.assertGreater(out[0], out[1])
        self.assertGreater(out[1], out[2])


class PaperConsistency(unittest.TestCase):
    def test_bridge_uses_the_backtest_rule(self):
        bars = bars_with([4000] * 40)
        d = bars[30]["d"]
        self.assertEqual(B.entry_liquidity_cap(bars, d, 100.0), L.stock_entry_cap(bars, 29, 100.0, POL)[0])

    def test_real_time_limits_match_the_policy_file(self):
        limits = config.load("risk/limits.json")
        ex = config.load("paper/execution.json")
        self.assertEqual(limits["max_participation_pct"], POL["paper"]["max_participation_pct"])
        self.assertEqual(ex["participation_pct"], POL["paper"]["fill_participation_pct"])

    def test_protocol_freezes_this_policy_version(self):
        p = json.load(open(os.path.join(ROOT, "config", "research", "protocol.json"), encoding="utf-8"))
        self.assertEqual(p["execution"]["liquidity"]["version"], POL["version"])


if __name__ == "__main__":
    unittest.main()
