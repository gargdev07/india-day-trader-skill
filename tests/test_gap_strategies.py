"""The strategies that close the directive's end-of-day gaps (protocol v7): rules, causality, no holdout leak."""

import datetime as dt
import json
import math
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_futures import contracts  # noqa: E402
from test_options import rows_for, weekdays  # noqa: E402

from india_quant.data.store import RawStore  # noqa: E402
from india_quant.futures import series as FS  # noqa: E402
from india_quant.futures import sim as FSim  # noqa: E402
from india_quant.options import chain as OC  # noqa: E402
from india_quant.options import sim as OS  # noqa: E402
from india_quant.research import data as D  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.strategy import futures_library as FL  # noqa: E402
from india_quant.strategy import options_library as OL  # noqa: E402
from india_quant.strategy import registry  # noqa: E402

NEW_FUTURES = [FL.FutBasisReversion, FL.FutBasisCarry, FL.FutWeeklyMomentum, FL.FutVolBreakout]
NEW_OPTIONS = [OL.OptTsmomLongOption, OL.OptTsmomDebitSpread, OL.OptBreakoutLongWeekly, OL.OptExpiryDayCondor,
               OL.OptExpiryStraddle]


def with_spot(bars, seed=0.002, period=37.0):
    """Cash closes under a series, with a premium that swings so the basis has something to do."""
    out = []
    for k, b in enumerate(bars):
        premium = seed * (1.5 + math.sin(k / period * 6.283))
        if k % 97 == 50:
            premium = -0.01                    # a sudden discount: the future is cheap for a day
        out.append(dict(b, spot=b["raw_c"] / (1 + premium)))
    return out


class Protocol(unittest.TestCase):
    def test_every_new_strategy_has_a_three_by_three_grid_around_its_base(self):
        protocol, _ = R.load_protocol()
        for cls in NEW_FUTURES + NEW_OPTIONS:
            d = cls.DEFINITION
            grid = R.section(d.kind, protocol)[1][d.id]
            self.assertEqual(sorted(len(v) for v in grid.values()), [3, 3], d.id)
            for k, vals in grid.items():
                self.assertIn(d.p[k], vals, (d.id, k))
            self.assertEqual(len(R.grid_variants(d.id, protocol)), 9, d.id)

    def test_new_strategies_are_registered_and_judged_by_the_old_gates(self):
        protocol, _ = R.load_protocol()
        for section in ("futures", "options"):
            self.assertEqual(protocol[section]["gates"]["development"],
                             {"min_trades": 100, "avg_r_net_gt": 0.0, "profit_factor_ge": 1.1})
            self.assertEqual(protocol[section]["gates"]["validation"]["pbo_le"], 0.3)
        for cls in NEW_FUTURES + NEW_OPTIONS:
            self.assertIs(type(registry.get(cls.DEFINITION.id)), cls)

    def test_earlier_grids_did_not_move(self):
        protocol, _ = R.load_protocol()
        self.assertEqual(protocol["options"]["grids"]["opt_bull_put_spread"],
                         {"short_mult": [0.75, 1.0, 1.25], "wing_mult": [1.5, 1.75, 2.0]})
        self.assertEqual(protocol["futures"]["grids"]["fut_tsmom"],
                         {"lookback": [63, 126, 252], "atr_stop": [2.0, 3.0, 4.0]})


class Basis(unittest.TestCase):
    def test_annualised_basis_by_hand(self):
        d = dt.date(2024, 1, 1)
        bars = [{"d": d, "raw_c": 101.0, "spot": 100.0, "expiry": d + dt.timedelta(days=30)}]
        self.assertAlmostEqual(FL.annualised_basis(bars)[0], 0.01 * 365 / 30)

    def test_no_basis_without_a_cash_close_or_on_expiry(self):
        d = dt.date(2024, 1, 1)
        self.assertEqual(FL.annualised_basis([{"d": d, "raw_c": 101.0, "spot": None, "expiry": d + dt.timedelta(1)},
                                              {"d": d, "raw_c": 101.0, "spot": 100.0, "expiry": d}]), [None, None])

    def test_z_score_leaves_today_out_of_its_window(self):
        z = FL.basis_z([1.0, 2.0, 3.0, 100.0], 3)
        self.assertEqual(z[:3], [None, None, None])
        self.assertAlmostEqual(z[3], (100.0 - 2.0) / 1.0)

    def test_a_session_with_no_cash_close_is_skipped_not_fatal(self):
        z = FL.basis_z([1.0, None, 3.0, 5.0, 9.0], 3)
        self.assertIsNone(z[1])                                       # no basis, no score
        self.assertIsNone(z[3])                                       # only two earlier values exist
        self.assertAlmostEqual(z[4], (9.0 - 3.0) / 2.0)               # window 1, 3, 5: the gap costs one session

    def test_carry_month_starts_on_its_first_session_with_a_basis(self):
        bars = with_spot(FS.continuous(contracts(n=300), 3))
        s = FL.FutBasisCarry()
        k = next(i for i, b in enumerate(bars) if i > 150 and bars[i - 1]["d"].month != b["d"].month)
        bars[k]["spot"] = None
        f = s.prepare(bars, {})
        self.assertFalse(f["first"][k])
        self.assertTrue(f["first"][k + 1])
        self.assertIsNone(s.signal_at(k, bars, f, {}))
        self.assertEqual(sum(f["first"][k:k + 15]), 1)

    def test_reversion_goes_long_a_cheap_future_and_short_a_rich_one(self):
        bars = with_spot(FS.continuous(contracts(n=500), 3))
        s = FL.FutBasisReversion()
        f = s.prepare(bars, {})
        seen = set()
        for i in range(len(bars) - 1):
            sig = s.signal_at(i, bars, f, {})
            if sig:
                self.assertEqual(sig.direction, "long" if f["z"][i] < 0 else "short")
                self.assertGreaterEqual(abs(f["z"][i]), 1.5)
                seen.add(sig.direction)
        self.assertEqual(seen, {"long", "short"})

    def test_carry_rebalances_on_month_starts_against_the_trailing_median(self):
        bars = with_spot(FS.continuous(contracts(n=500), 3))
        s = FL.FutBasisCarry()
        f = s.prepare(bars, {})
        fired = 0
        for i in range(len(bars) - 1):
            sig = s.signal_at(i, bars, f, {})
            if sig:
                fired += 1
                self.assertTrue(f["first"][i])
                w = sorted(f["basis"][i - 126:i])
                med = (w[62] + w[63]) / 2
                self.assertEqual(sig.direction, "long" if f["basis"][i] < med else "short")
        self.assertGreater(fired, 10)


class Momentum(unittest.TestCase):
    def setUp(self):
        self.bars = FS.continuous(contracts(n=500), 3)

    def test_weekly_momentum_signals_on_each_weeks_first_session_only(self):
        tr, _ = FSim.run_futures(FL.FutWeeklyMomentum(), {"NIFTY": self.bars})
        self.assertGreater(len(tr), 30)
        weeks = [tuple(t["signal_date"].isocalendar())[:2] for t in tr]
        self.assertEqual(len(weeks), len(set(weeks)))
        for t in tr:
            k = t["entry_index"] - 1
            self.assertNotEqual(tuple(self.bars[k - 1]["d"].isocalendar())[:2], tuple(self.bars[k]["d"].isocalendar())[:2])

    def test_vol_breakout_uses_yesterdays_atr_and_exits_by_the_fifth_session(self):
        s = FL.FutVolBreakout()
        f = s.prepare(self.bars, {})
        for i in range(1, len(self.bars) - 1):
            sig = s.signal_at(i, self.bars, f, {})
            if sig:
                self.assertGreaterEqual(abs(f["c"][i] - f["c"][i - 1]), f["atr"][i - 1])
        tr, _ = FSim.run_futures(s, {"NIFTY": self.bars})
        self.assertGreater(len(tr), 5)
        for t in tr:
            self.assertLessEqual(t["exit_index"] - t["entry_index"] + 1, 5)

    def test_engine_records_rupees_traded_rolls_included(self):
        tr, _ = FSim.run_futures(FL.FutTSMOM(), {"NIFTY": self.bars})
        rolled = [t for t in tr if t["rolls"]]
        self.assertTrue(rolled)
        for t in tr:
            legs = 2 + 2 * t["rolls"]
            self.assertAlmostEqual(t["turnover_inr"] / t["shares"] / legs, self.bars[t["entry_index"]]["raw_c"], delta=2500)


class Causal(unittest.TestCase):
    def test_new_futures_signals_ignore_later_rolls_and_a_constant_shift(self):
        rows = contracts(n=900, seed=11)
        full = with_spot(FS.continuous(rows, 3))
        cut = full[700]["d"]
        short = with_spot(FS.continuous([r for r in rows if r["date"] <= cut], 3))
        shifted = [dict(b, o=b["o"] + 5000, h=b["h"] + 5000, l=b["l"] + 5000, c=b["c"] + 5000) for b in full]

        def signals(s, bars):
            f = s.prepare(bars, {})
            return [(bars[i]["d"], x.direction) for i in range(len(bars) - 1) for x in [s.signal_at(i, bars, f, {})] if x]

        for cls in NEW_FUTURES:
            limit = full[690]["d"]
            a = [x for x in signals(cls(), full) if x[0] < limit]
            b = [x for x in signals(cls(), short) if x[0] < limit]
            self.assertTrue(a, cls.DEFINITION.id)
            self.assertEqual(a, b, cls.DEFINITION.id)
            self.assertEqual(signals(cls(), full), signals(cls(), shifted), cls.DEFINITION.id)


class Options(unittest.TestCase):
    def setUp(self):
        self.days = weekdays(dt.date(2024, 7, 8), 420)
        self.path = [20000.0 + 600 * math.sin(k / 45.0) + 3 * k * (1 if k < 250 else -1) for k in range(420)]
        self.bars = [{"d": d, "c": f, "raw_c": f, "o": f, "h": f + 5, "l": f - 5} for d, f in zip(self.days, self.path)]
        thursdays = [d for d in (self.days[0] + dt.timedelta(days=n) for n in range(660)) if d.weekday() == 3]
        rows = []
        for d, f in zip(self.days, self.path):
            rows += rows_for([d], [f], [e for e in thursdays if d <= e <= d + dt.timedelta(days=45)], lot=50, n=20)
        self.chain = OC.Chain(rows)

    def run_it(self, cls):
        return OS.run_options(cls(), {"NIFTY": self.bars}, self.chain)[0]

    def test_long_option_buys_the_years_direction_and_can_lose_only_the_premium(self):
        for t in self.run_it(OL.OptTsmomLongOption):
            i = t["entry_index"] - 1
            up = self.path[i] > self.path[i - 252]
            self.assertEqual(t["direction"], "long_call" if up else "long_put")
            legs = t["strikes"].split(",")
            self.assertEqual(len(legs), 1)
            self.assertTrue(legs[0].startswith("+1" + ("CE" if up else "PE")))
            self.assertAlmostEqual(t["risk"], t["entry"], places=2)
            self.assertGreater(t["r"], -1.0001)
            self.assertLess(t["exit_date"], t["expiry"])
        self.assertTrue(self.run_it(OL.OptTsmomLongOption))

    def test_debit_spread_has_a_bought_atm_and_a_sold_further_leg(self):
        tr = self.run_it(OL.OptTsmomDebitSpread)
        self.assertTrue(tr)
        for t in tr:
            bought, sold = t["strikes"].split(",")
            kb, ks = float(bought[4:]), float(sold[4:])
            self.assertEqual(bought[:2], "+1")
            self.assertEqual(sold[:2], "-1")
            if t["direction"] == "bull_call_spread":
                self.assertGreater(ks, kb)
            else:
                self.assertEqual(t["direction"], "bear_put_spread")
                self.assertLess(ks, kb)
            self.assertGreater(t["entry"], 0)                     # a debit
            self.assertAlmostEqual(t["risk"], t["entry"], places=2)

    def test_breakout_needs_a_close_beyond_the_channel(self):
        tr = self.run_it(OL.OptBreakoutLongWeekly)
        self.assertTrue(tr)
        for t in tr:
            i = t["entry_index"] - 1
            w = self.path[i - 20:i]
            self.assertTrue(self.path[i] > max(w) if t["direction"] == "long_call" else self.path[i] < min(w))
            self.assertEqual(OC.weekdays_after(t["exit_date"], t["expiry"]), 1)

    def test_expiry_day_trades_open_and_close_on_the_expiry_session(self):
        for cls, label, legs in ((OL.OptExpiryDayCondor, "iron_condor", 4), (OL.OptExpiryStraddle, "long_straddle", 2)):
            tr = self.run_it(cls)
            self.assertGreater(len(tr), 40, cls.DEFINITION.id)
            for t in tr:
                self.assertEqual(t["direction"], label)
                self.assertEqual(t["entry_date"], t["expiry"])
                self.assertEqual(t["exit_date"], t["expiry"])
                self.assertEqual(t["exit_why"], "planned")
                self.assertEqual(len(t["strikes"].split(",")), legs)

    def test_strangle_variant_moves_each_leg_away_from_the_money(self):
        base = R.variant("opt_expiry_straddle", {"otm_mult": 0.5})
        tr, _ = OS.run_options(base, {"NIFTY": self.bars}, self.chain)
        self.assertTrue(tr)
        for t in tr:
            c, p = t["strikes"].split(",")
            self.assertGreater(float(c[4:]), float(p[4:]))

    def test_engine_records_rupees_traded(self):
        for t in self.run_it(OL.OptExpiryStraddle):
            self.assertGreater(t["turnover_inr"], 0)


class HoldoutCut(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_development_dataset_holds_no_cash_close_after_its_end(self):
        import pyarrow as pa
        import pyarrow.parquet as pq
        protocol, _ = R.load_protocol()
        rows = []
        for s in ("NIFTY", "BANKNIFTY"):
            rows += [dict(r, symbol=s) for r in contracts(start=dt.date(2025, 7, 1), n=120)]
        os.makedirs(os.path.join(self.tmp, "processed"))
        pq.write_table(pa.Table.from_pylist(rows), os.path.join(self.tmp, "processed", "futidx.parquet"))
        store = RawStore(self.tmp)
        days = sorted({r["date"] for r in rows})
        ts = [int(dt.datetime(d.year, d.month, d.day, 9, 15, tzinfo=D.IST).timestamp()) for d in days]
        doc = {"chart": {"result": [{"timestamp": ts, "indicators": {"quote": [{"close": [100.0 + k for k in range(len(ts))]}]}}]}}
        for pre in ("NSEI_", "NSEBANK_"):
            store.put("yahoo", "index", pre + "x.json", json.dumps(doc).encode(), "test")
        ds = D.load_futures(self.tmp, protocol, "development")
        end = D.periods(protocol)["development"][2]
        for bl in ds.bars.values():
            self.assertTrue(bl)
            self.assertLessEqual(bl[-1]["d"], end)
            self.assertTrue(all(b["spot"] is not None for b in bl))
        self.assertTrue(days[-1] > end)
        self.assertEqual(sorted(ds.manifest["spot"]), ["BANKNIFTY", "NIFTY"])

    def test_missing_spot_data_stops_the_run(self):
        store = RawStore(self.tmp)
        with self.assertRaises(D.DataError):
            D.read_index(store, "NSEBANK_")


if __name__ == "__main__":
    unittest.main()
