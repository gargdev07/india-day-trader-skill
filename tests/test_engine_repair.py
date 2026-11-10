"""Engine version 2: the defects the look-ahead audit found, each pinned by a test on hand-built bars."""

import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.futures import sim as FSim  # noqa: E402
from india_quant.options import chain as OC  # noqa: E402
from india_quant.options import sim as OS  # noqa: E402
from india_quant.research import causality as C  # noqa: E402
from india_quant.research import data as D  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import futures_library as FL  # noqa: E402
from india_quant.strategy import options_library as OL  # noqa: E402
from india_quant.strategy import sim  # noqa: E402
from india_quant.strategy.base import ExitPlan, Strategy  # noqa: E402


def days(start, n):
    return Y.sessions(start, start + dt.timedelta(days=n * 2))[:n]


def flat(ds, px=1000.0):
    return [{"d": d, "o": px, "h": px + 1, "l": px - 1, "c": px, "v": 1000, "u": True, "rank": 1} for d in ds]


class Monthly(Strategy):
    """Picks every stock on the first session of each month; stop far away unless told otherwise."""
    DEFINITION = Y.SynPeekCross.DEFINITION
    stop = 500.0

    def prepare(self, bars, ctx):
        return {}

    def rebalance_dates(self, calendar):
        return D.first_sessions(calendar)

    def select(self, d, snapshot, ctx):
        out = []
        for s, (i, bars, f) in sorted(snapshot.items()):
            sig = self._signal(s, bars, i, self.stop, None, "pick", {})
            sig.instrument = s
            out.append(sig)
        return out

    def exit_plan(self, i, bars, f, ctx):
        return ExitPlan(self.stop)


class CrossSectional(unittest.TestCase):
    def setUp(self):
        self.cal = days(dt.date(2024, 1, 1), 70)        # January to early April
        self.next_month = next(d for d in self.cal if d.month == 2)

    def run_it(self, bars, cal=None, force_end=(), strategy=None):
        return sim.run_cross_sectional(strategy or Monthly(), {"A": bars}, cal or self.cal, {}, None, 0.0, force_end)[0]

    def test_a_pick_with_no_bar_on_the_next_rebalance_is_kept_and_sold_when_it_next_trades(self):
        gap = [d for d in self.cal if not (self.next_month <= d <= self.next_month + dt.timedelta(days=9))]
        trades = self.run_it(flat(gap))
        first = trades[0]
        self.assertEqual(first["signal_date"], self.cal[0])
        self.assertEqual(first["exit_why"], "rebalance")
        self.assertEqual(first["exit_date"], next(d for d in gap if d >= self.next_month))

    def test_the_choice_no_longer_depends_on_knowing_the_data_ends(self):
        gap = [d for d in self.cal if not (self.next_month <= d <= self.next_month + dt.timedelta(days=9))]
        a = self.run_it(flat(gap))
        b = self.run_it(flat(gap), force_end={"A"})
        key = lambda ts: [(t["signal_date"], t["exit_date"], t["exit_why"]) for t in ts if t["exit_why"] != "data ended"]  # noqa: E731
        self.assertEqual(key(a), key(b))

    def test_a_pick_that_cannot_trade_before_the_next_rebalance_lapses(self):
        # the stock has its signal bar, then nothing until after the next rebalance date
        gap = [d for d in self.cal if d == self.cal[0] or d > self.next_month + dt.timedelta(days=3)]
        trades = self.run_it(flat(gap))
        self.assertNotIn(self.cal[0], [t["signal_date"] for t in trades])

    def test_the_last_rebalance_trades_and_a_finished_position_counts(self):
        bars = flat(self.cal)
        last = D.first_sessions(self.cal)[-1]
        k = [b["d"] for b in bars].index(last)
        for b in bars[k + 2:]:
            b.update(o=400.0, h=401.0, l=399.0, c=400.0)     # through the stop
        trades = self.run_it(bars)
        self.assertEqual(trades[-1]["signal_date"], last)
        self.assertEqual(trades[-1]["exit_why"], "stop (gap)")

    def test_the_last_rebalance_does_not_count_a_position_still_open(self):
        last = D.first_sessions(self.cal)[-1]
        self.assertNotIn(last, [t["signal_date"] for t in self.run_it(flat(self.cal))])

    def test_a_stock_whose_data_stops_is_closed_at_its_last_close(self):
        short = [d for d in self.cal if d < self.next_month + dt.timedelta(days=-3)]
        trades = self.run_it(flat(short), force_end={"A"})
        self.assertEqual(trades[-1]["exit_why"], "data ended")
        self.assertEqual(trades[-1]["exit_date"], short[-1])

    def test_ordinary_months_are_unchanged(self):
        trades = self.run_it(flat(self.cal))
        months = D.first_sessions(self.cal)
        self.assertEqual([t["signal_date"] for t in trades], months[:-1])
        for t, nxt in zip(trades, months[1:]):
            self.assertEqual((t["exit_why"], t["exit_date"]), ("rebalance", nxt))


class Always(Strategy):
    DEFINITION = Y.SynEventStrategy.DEFINITION
    hold = 1000

    def signal_at(self, i, bars, f, ctx):
        return self._signal(None, bars, i, 500.0, None, "every bar", {}) if i in (5, 12) else None

    def exit_plan(self, i, bars, f, ctx):
        return ExitPlan(500.0, max_bars=self.hold)


class UnfinishedPosition(unittest.TestCase):
    def test_per_stock_a_second_position_cannot_open_on_top_of_an_unfinished_one(self):
        bars = flat(days(dt.date(2024, 1, 1), 30))
        self.assertEqual(sim.run_per_stock(Always(), {"A": bars}, {}, None, 0.0)[0], [])

    def test_per_stock_after_a_finished_position_the_next_signal_still_trades(self):
        s = Always()
        s.hold = 3
        trades = sim.run_per_stock(s, {"A": flat(days(dt.date(2024, 1, 1), 30))}, {}, None, 0.0)[0]
        self.assertEqual(len(trades), 2)

    def test_a_signal_that_cannot_open_does_not_block_a_later_one(self):
        class BadStop(Always):
            def exit_plan(self, i, bars, f, ctx):
                return ExitPlan(None if i == 5 else 500.0, max_bars=3)
        trades = sim.run_per_stock(BadStop(), {"A": flat(days(dt.date(2024, 1, 1), 30))}, {}, None, 0.0)[0]
        self.assertEqual(len(trades), 1)

    def test_opens_tells_invalid_from_unfinished(self):
        bars = flat(days(dt.date(2024, 1, 1), 10))
        self.assertFalse(sim.opens(bars, 2, ExitPlan(None)))
        self.assertFalse(sim.opens(bars, 9, ExitPlan(5.0)))
        self.assertTrue(sim.opens(bars, 2, ExitPlan(5.0)))

    def test_futures_same_rule(self):
        class Fut(FL.FutTSMOM):
            def prepare(self, bars, ctx):
                return {}

            def signal_at(self, i, bars, f, ctx):
                return self._sig(bars, i, "long", 500.0, "x", {}) if i in (5, 12) else None

            def exit_plan(self, i, bars, f, ctx, direction):
                return ExitPlan(500.0)
        ds = days(dt.date(2024, 7, 8), 30)
        bars = [dict(b, raw_c=b["c"], roll=False, next_raw_c=None, lot=50) for b in flat(ds)]
        self.assertEqual(FSim.run_futures(Fut(), {"NIFTY": bars})[0], [])

    def test_options_same_rule_and_a_missed_fill_still_retries(self):
        ds = days(dt.date(2024, 7, 8), 30)
        expiry = ds[-1] + dt.timedelta(days=60)
        rows = []
        for d in ds:
            for k in (24000.0, 24100.0):
                for kind in ("CE", "PE"):
                    no_open = d == ds[6]
                    rows.append({"date": d, "symbol": "NIFTY", "expiry": expiry, "strike": k, "option_type": kind, "open": 0.0 if no_open else 100.0,
                                 "high": 110.0, "low": 90.0, "close": 100.0, "settle": 100.0, "contracts": 500, "oi": 1, "lot": 75})
        chain = OC.Chain(rows)
        bars = [dict(b, raw_c=b["c"]) for b in flat(ds)]
        structure = OS.Structure("x", expiry, [OS.Leg(24000.0, "CE", 1)], 24000.0, 1, "x")

        class Opt(OL.OptionStrategy):
            DEFINITION = OL.OptMonthlyCondor.DEFINITION
            calls = []

            def structure_at(self, i, bars, f, chain, sym, ctx):
                self.calls.append(i)
                return structure if i >= 5 else None
        s = Opt()
        trades, unfilled = OS.run_options(s, {"NIFTY": bars}, chain)
        self.assertEqual(trades, [])
        self.assertEqual(unfilled, 1)                    # bar 5's order found no open on bar 6, so bar 6 tried again
        self.assertEqual(s.calls[-1], 6)                 # that position stayed open: nothing further was attempted
        self.assertIs(OS.run_structure(chain, "NIFTY", [b["d"] for b in bars], 6, structure, 0.0), OS.UNFINISHED)


class OptionLegOutsideTheBand(unittest.TestCase):
    """A leg can leave the stored strike band in a big move. The position must still close, and count."""

    def setUp(self):
        self.ds = days(dt.date(2024, 7, 8), 20)
        self.expiry = self.ds[-1]
        rows = []
        for n, d in enumerate(self.ds):
            f = 24000.0 + n * 500                         # a strong rally
            for k, kind, value in ((24000.0, "PE", 60.0), (23000.0, "PE", 30.0), (f, "CE", 200.0), (f, "PE", 200.0)):
                if kind == "PE" and k < 24001 and k < f * 0.8:
                    continue                              # outside the band: no row, as in the extract
                rows.append({"date": d, "symbol": "NIFTY", "expiry": self.expiry, "strike": k, "option_type": kind, "open": value, "high": value,
                             "low": value, "close": value, "settle": value, "contracts": 500, "oi": 1, "lot": 75})
        self.chain = OC.Chain(rows)
        self.st = OS.Structure("bull_put_spread", self.expiry, [OS.Leg(24000.0, "PE", -1), OS.Leg(23000.0, "PE", 1)], 24000.0, 1, "x")

    def test_the_position_closes_at_intrinsic_value_and_says_so(self):
        t = OS.run_structure(self.chain, "NIFTY", self.ds, 0, self.st, 0.0)
        self.assertIsNot(t, OS.UNFINISHED)
        self.assertIsNotNone(t)
        self.assertEqual(t["exit_why"], "planned")
        self.assertEqual(t["stale_legs"], 2)
        self.assertLess(t["exit_date"], self.expiry)
        self.assertGreater(t["points"], 25)               # kept nearly the whole credit of 30

    def test_a_leg_in_the_money_when_it_leaves_is_worth_its_intrinsic_value(self):
        fills = OS._at_close([OS.Leg(20000.0, "CE", -1)], [None], 0.0, 26000.0)
        self.assertAlmostEqual(fills[0], -6000.1)          # buying it back pays the 0.10 point minimum slippage
        self.assertEqual(fills[1], 1)

    def test_an_expired_worthless_short_leg_still_costs_the_minimum_fill(self):
        v, stale, prices = OS._at_close([OS.Leg(20000.0, "PE", -1)], [None], 0.0, 26000.0)
        self.assertEqual(stale, 1)
        self.assertAlmostEqual(prices[0], OS.MIN_FILL)

    def test_the_instrument_keeps_trading_after_such_a_position(self):
        class Opt(OL.OptionStrategy):
            DEFINITION = OL.OptMonthlyCondor.DEFINITION
            st = self.st

            def structure_at(self, i, bars, f, chain, sym, ctx):
                return self.st if i == 0 else None
        bars = [dict(b, raw_c=b["c"]) for b in flat(self.ds)]
        trades, unfilled = OS.run_options(Opt(), {"NIFTY": bars}, self.chain)
        self.assertEqual((len(trades), unfilled), (1, 0))


class RecordedRepair(unittest.TestCase):
    """The published evidence of the repair."""

    def test_every_recorded_strategy_was_re_run_on_engine_3_from_a_clean_commit(self):
        recs = R.X.read()
        v3 = [r for r in recs if r.get("engine_version") == 3]
        # strategies first recorded on an earlier engine; later ones are developed on engine 3 directly
        before = {r["strategy"] for r in recs if r["kind"] in ("development", "reference") and r.get("engine_version", 1) < 3}
        self.assertEqual({r["strategy"] for r in v3 if r["kind"] == "revision_development"}, before)
        self.assertFalse([r["id"] for r in v3 if r["git_dirty"]])

    def test_the_audit_flags_only_the_min_price_rules_on_engine_3(self):
        flagged = {r["strategy"]: r["metrics"]["look_ahead_audit"]["by_test"] for r in R.X.read()
                   if r.get("engine_version") == 3 and r["kind"] == "revision_development" and r["metrics"]["look_ahead_audit"]["by_test"]}
        self.assertEqual(set(flagged), {"breakout_20d@1", "bull_flag@1", "reclaim_ma20@1", "oversold@1", "oversold_bounce@1"})
        self.assertTrue(all(set(v) == {"price scale"} for v in flagged.values()))

    def test_the_comparison_is_on_record_with_its_one_unexplained_trade(self):
        import json
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "tester_validation",
                            "engine_repair_results.json")
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        self.assertEqual(len(doc["strategies"]), 30)
        self.assertEqual(doc["unexplained_total"], 1)
        self.assertFalse(doc["R2_pass"])
        for row in doc["strategies"].values():
            self.assertLessEqual(row["removed"] / max(row["trades_engine_1"], 1), 0.05)


class AuditAgreement(unittest.TestCase):
    def test_the_engine_prefix_check_is_clean_on_the_cases_it_used_to_flag(self):
        protocol, _ = R.load_protocol()
        cal = Y.sessions(dt.date(2021, 1, 1), dt.date(2025, 10, 31))
        rng_gap = {"A": dt.date(2024, 8, 1), "B": dt.date(2023, 3, 1)}
        bars = {}
        for s, g in rng_gap.items():
            have = [d for d in cal if not (g <= d <= g + dt.timedelta(days=9))]
            px = 1000.0
            bl = []
            for n, d in enumerate(have):
                px += (n % 7) - 3
                bl.append({"d": d, "o": px, "h": px + 2, "l": px - 2, "c": px + 1, "v": 1000, "u": True, "rank": 1})
            bars[s] = bl
        ds = D.Dataset("development", bars, [], {}, cal, {}, set(), {})
        m = Monthly()
        m.stop = 5.0
        problems, n = C.engine_prefix(m, ds, protocol, R.run)
        self.assertEqual(problems, [])
        self.assertGreater(n, 50)

    def test_records_say_which_engine_made_them(self):
        self.assertEqual(sim.ENGINE_VERSION, 5)        # 5: execution-liquidity policy (test_liquidity.py); 4: BE / BZ exit-only bars


if __name__ == "__main__":
    unittest.main()
