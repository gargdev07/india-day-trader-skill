"""Phase 4: index-futures series, roll rule, engine and strategies."""

import datetime as dt
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.futures import series as FS  # noqa: E402
from india_quant.futures import sim as FSim  # noqa: E402
from india_quant.strategy import futures_library as FL  # noqa: E402
from india_quant.strategy import registry  # noqa: E402
from india_quant.strategy.base import ExitPlan  # noqa: E402


def last_thursday(y, m):
    d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)
    while d.weekday() != 3:
        d -= dt.timedelta(days=1)
    return d


def contracts(start=dt.date(2020, 7, 6), n=700, seed=3, carry=0.006, lot=None, skip=()):
    """Synthetic NIFTY-like contract rows: near, next and far month, each traded every weekday."""
    rng = random.Random(seed)
    spot, d, rows, k = 12000.0, start, [], 0
    while k < n:
        if d.weekday() < 5:
            spot *= 1 + rng.gauss(0.0003, 0.011)
            exps = sorted({last_thursday(d.year, d.month), last_thursday(*((d.year, d.month + 1) if d.month < 12 else (d.year + 1, 1))),
                           last_thursday(*((d.year, d.month + 2) if d.month < 11 else (d.year + 1, d.month - 10)))})
            for e in exps:
                if e < d or (d, e) in skip:
                    continue
                px = spot * (1 + carry * (e - d).days / 30)
                rows.append({"date": d, "symbol": "NIFTY", "expiry": e, "open": px * (1 - 0.002), "high": px * 1.008,
                             "low": px * 0.99, "close": px, "settle": px, "contracts": 1000, "oi": 10 ** 6, "lot": lot})
            k += 1
        d += dt.timedelta(days=1)
    return rows


class Roll(unittest.TestCase):
    def setUp(self):
        self.rows = contracts()
        self.bars = FS.continuous(self.rows, 3)

    def test_weekdays_after(self):
        self.assertEqual(FS.weekdays_after(dt.date(2024, 1, 1), dt.date(2024, 1, 5)), 4)    # Mon -> Fri
        self.assertEqual(FS.weekdays_after(dt.date(2024, 1, 5), dt.date(2024, 1, 8)), 1)    # Fri -> Mon

    def test_holds_the_near_contract_until_3_weekdays_before_expiry(self):
        for b in self.bars:
            self.assertGreater(FS.weekdays_after(b["d"], b["expiry"]), 3)
            near = min(r["expiry"] for r in self.rows if r["date"] == b["d"] and r["expiry"] >= b["d"]
                       and FS.weekdays_after(b["d"], r["expiry"]) > 3)
            self.assertEqual(b["expiry"], near)

    def test_roll_days_and_one_contract_changes(self):
        rolls = [k for k, b in enumerate(self.bars) if b["roll"]]
        self.assertGreater(len(rolls), 25)
        for k in rolls:
            self.assertNotEqual(self.bars[k]["expiry"], self.bars[k + 1]["expiry"])
            self.assertEqual(self.bars[k]["next_expiry"], self.bars[k + 1]["expiry"])
        for k in range(1, len(self.bars)):
            a, b = self.bars[k - 1], self.bars[k]
            # every day-to-day change of the adjusted series is a change in ONE contract
            same = next(r["close"] for r in self.rows if r["date"] == a["d"] and r["expiry"] == b["expiry"])
            self.assertAlmostEqual(b["c"] - a["c"], b["raw_c"] - same, places=6)

    def test_the_last_segment_is_unadjusted(self):
        last = self.bars[-1]
        self.assertAlmostEqual(last["c"], last["raw_c"])

    def test_rolls_on_the_latest_session_both_months_traded(self):
        roll = next(b for b in self.bars if b["roll"])
        rows = contracts(skip={(roll["d"], roll["next_expiry"])})
        bars = FS.continuous(rows, 3)
        early = next(b for b in bars if b["roll"])
        self.assertLess(early["d"], roll["d"])
        self.assertEqual(early["next_expiry"], roll["next_expiry"])
        for b in bars:                                        # the next day's bar is the new month
            if b["roll"]:
                self.assertIsNotNone(b["next_raw_c"])

    def test_no_common_session_is_an_error(self):
        rows = contracts(n=60)
        first = next(b for b in FS.continuous(rows, 3) if b["roll"])
        bad = [r for r in rows if not (r["expiry"] == first["next_expiry"] and r["date"] <= first["d"])]
        with self.assertRaises(FS.SeriesError):
            FS.continuous(bad, 3)

    def test_a_redated_contract_is_not_a_roll(self):
        # like BANKNIFTY January 2025: the live contract's expiry moves within its month
        rows = contracts()
        e = sorted({r["expiry"] for r in rows})[3]
        cut = e - dt.timedelta(days=20)
        moved = [dict(r, expiry=e + dt.timedelta(days=-1)) if r["expiry"] == e and r["date"] >= cut else r for r in rows]
        a, b = FS.continuous(rows, 3), FS.continuous(moved, 3)
        self.assertEqual(sum(x["roll"] for x in a), sum(x["roll"] for x in b))
        same = [x for x in b if x["d"] == cut or x["d"] == cut + dt.timedelta(days=1)]
        self.assertTrue(same)
        self.assertFalse(any(x["d"] < cut and x["roll"] and x["next_expiry"] == e - dt.timedelta(days=1) and
                             x["expiry"].month == e.month for x in b))

    def test_weekly_futures_are_not_the_monthly_contract(self):
        # like FINNIFTY: weekly futures listed and traded beside the monthly
        rows = contracts()
        weekly = []
        for r in rows:
            if r["expiry"] > r["date"] + dt.timedelta(days=8):
                w = dict(r, expiry=r["expiry"] - dt.timedelta(days=7), close=r["close"] + 50, open=r["open"] + 50,
                         high=r["high"] + 50, low=r["low"] + 50)
                weekly.append(w)
        with_weekly = FS.continuous(rows + weekly, 3)
        plain = FS.continuous(rows, 3)
        self.assertEqual([(b["d"], b["expiry"], b["raw_c"]) for b in plain],
                         [(b["d"], b["expiry"], b["raw_c"]) for b in with_weekly])
        # and an untraded monthly is not replaced by a traded weekly
        day = plain[100]["d"]
        untraded = [dict(r, contracts=0, open=0.0) if r["date"] == day and r["expiry"] == plain[100]["expiry"] else r
                    for r in rows + weekly]
        self.assertNotIn(day, [b["d"] for b in FS.continuous(untraded, 3)])


class Engine(unittest.TestCase):
    def flat(self, n=30, px=1000.0):
        d0 = dt.date(2024, 7, 8)
        return [{"d": d0 + dt.timedelta(days=k), "o": px, "h": px + 5, "l": px - 5, "c": px, "raw_c": px,
                 "expiry": d0 + dt.timedelta(days=60), "roll": False, "next_raw_c": None, "lot": 50} for k in range(n)]

    def test_short_stop_above_and_gap_fill(self):
        bars = self.flat()
        bars[5].update(o=1100, h=1110, l=1090, c=1100)         # gaps up through a short's stop
        t = FSim.run_trade(bars, 1, -1, ExitPlan(stop_distance=20.0), slip_bps=0)
        self.assertGreater(t["stop"], t["entry"])
        self.assertEqual((t["exit_why"], t["exit"], t["direction"]), ("stop (gap)", 1100, "short"))
        self.assertAlmostEqual(t["r"], -5.0)                      # 100 points against, 20 risked

    def test_long_and_short_mirror(self):
        up = self.flat()
        for k, b in enumerate(up):
            if k >= 3:
                b.update(o=1000 + 10 * k, h=1005 + 10 * k, l=995 + 10 * k, c=1000 + 10 * k)
        lt = FSim.run_trade(up, 2, 1, ExitPlan(stop_distance=50.0, max_bars=5), slip_bps=0)
        st = FSim.run_trade(up, 2, -1, ExitPlan(stop_distance=50.0, max_bars=5), slip_bps=0)
        self.assertGreater(lt["r"], 0)
        self.assertLess(st["r"], 0)

    def test_rolls_cost_two_more_orders(self):
        a, b = self.flat(), self.flat()
        b[4].update(roll=True, next_raw_c=1006.0)
        ta = FSim.cost_trade(FSim.run_trade(a, 1, 1, ExitPlan(stop_distance=20.0, max_bars=8), 2.0), a)
        tb = FSim.cost_trade(FSim.run_trade(b, 1, 1, ExitPlan(stop_distance=20.0, max_bars=8), 2.0), b)
        self.assertEqual((ta["rolls"], tb["rolls"]), (0, 1))
        self.assertGreater(tb["costs"], ta["costs"])
        self.assertLess(tb["r"], ta["r"])                         # roll slippage
        # a roll on the exit bar itself is not held over: no roll
        c = self.flat()
        c[9].update(roll=True, next_raw_c=1006.0)             # the exit bar (entry 2, 8 bars)
        tc = FSim.run_trade(c, 1, 1, ExitPlan(stop_distance=20.0, max_bars=8), 2.0)
        self.assertEqual((tc["exit_index"], tc["rolls"]), (9, 0))

    def test_lot_assumption_before_nse_lots(self):
        self.assertEqual(FSim.lot_of({"lot": 75, "raw_c": 20000}), (75, "nse"))
        self.assertEqual(FSim.lot_of({"lot": None, "raw_c": 12000}), (42, "assumed_5_lakh"))

    def test_net_r_includes_costs(self):
        bars = self.flat()
        t = FSim.cost_trade(FSim.run_trade(bars, 1, 1, ExitPlan(stop_distance=20.0, max_bars=3), 2.0), bars)
        self.assertLess(t["r_net"], t["r"])
        self.assertEqual(t["segment"], "futures")


class Strategies(unittest.TestCase):
    def setUp(self):
        self.bars = FS.continuous(contracts(n=900, seed=11), 3)

    def signals(self, strat, bars):
        f = strat.prepare(bars, {})
        out = []
        for i in range(len(bars) - 1):
            s = strat.signal_at(i, bars, f, {})
            if s:
                out.append((bars[i]["d"], s.direction))
        return out

    def test_registered_and_locked(self):
        for cls in FL.FUTURES:
            d = cls.DEFINITION
            self.assertEqual(d.kind, "futures")
            self.assertIs(type(registry.get(d.id)), cls)

    def test_signals_do_not_depend_on_later_rolls(self):
        """The adjusted level depends on later rolls; signals must not. Rebuild the series on data that
        ends early (different offsets) and on a shifted copy: every signal before the cut is the same."""
        rows = contracts(n=900, seed=11)
        cut = self.bars[700]["d"]
        short = FS.continuous([r for r in rows if r["date"] <= cut], 3)
        shifted = [dict(b, o=b["o"] + 5000, h=b["h"] + 5000, l=b["l"] + 5000, c=b["c"] + 5000) for b in self.bars]
        for cls in FL.FUTURES:
            full = [s for s in self.signals(cls(), self.bars) if s[0] < self.bars[690]["d"]]
            part = [s for s in self.signals(cls(), short) if s[0] < self.bars[690]["d"]]
            self.assertEqual(full, part, cls.DEFINITION.id)
            self.assertEqual(self.signals(cls(), self.bars), self.signals(cls(), shifted), cls.DEFINITION.id)

    def test_tsmom_rebalances_monthly_and_reenters_at_the_same_open(self):
        tr, _ = FSim.run_futures(FL.FutTSMOM(), {"NIFTY": self.bars})
        self.assertGreater(len(tr), 15)
        for a, b in zip(tr, tr[1:]):
            if a["exit_why"] == "exit signal":
                self.assertEqual(a["exit_date"], b["entry_date"])
        self.assertTrue(all(self.bars[t["entry_index"] - 1]["d"].month != self.bars[t["entry_index"] - 2]["d"].month
                            for t in tr))

    def test_turn_of_month_enters_on_the_third_last_weekday(self):
        tr, _ = FSim.run_futures(FL.FutTurnOfMonth(), {"NIFTY": self.bars})
        self.assertGreater(len(tr), 20)
        for t in tr:
            self.assertEqual(t["direction"], "long")
            self.assertEqual(FL.weekdays_left_in_month(t["signal_date"]), 3)
            if t["exit_why"] == "time":
                self.assertEqual(t["exit_index"] - t["entry_index"] + 1, 6)

    def test_donchian_and_rsi2_trade_both_sides(self):
        for cls in (FL.FutDonchian, FL.FutRSI2):
            tr, _ = FSim.run_futures(cls(), {"NIFTY": self.bars})
            self.assertEqual({t["direction"] for t in tr}, {"long", "short"}, cls.DEFINITION.id)


if __name__ == "__main__":
    unittest.main()
