"""Phase 5: option chains, the forward, defined-risk structures, the options engine and strategies."""

import dataclasses
import datetime as dt
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.options import chain as OC  # noqa: E402
from india_quant.options import sim as OS  # noqa: E402
from india_quant.options.sim import Leg, Structure  # noqa: E402
from india_quant.strategy import options_library as OL  # noqa: E402
from india_quant.strategy import registry  # noqa: E402


def weekdays(start, n):
    d, out = start, []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def price(kind, k, f, t):
    """A simple smooth option price: intrinsic plus time value decaying with |K - F|."""
    width = max(f * 0.05 * math.sqrt(max(t, 1) / 30.0), 1.0)
    tv = width * 0.4 * math.exp(-abs(k - f) / width)
    return max(f - k, 0) + tv if kind == "CE" else max(k - f, 0) + tv


def rows_for(days, path, expiries, step=100.0, n=25, lot=None, sym="NIFTY", contracts=500, skip=()):
    out = []
    for d, f in zip(days, path):
        for e in expiries:
            if e < d:
                continue
            atm = round(f / step) * step
            for j in range(-n, n + 1):
                k = atm + j * step
                for kind in ("CE", "PE"):
                    p = price(kind, k, f, (e - d).days)
                    c = 0 if (d, e, k, kind) in skip else contracts
                    out.append({"date": d, "symbol": sym, "expiry": e, "strike": k, "option_type": kind,
                                "open": p if c else 0.0, "high": p * 1.1, "low": p * 0.9, "close": p, "settle": p,
                                "contracts": c, "oi": 1000, "lot": lot})
    return out


D0 = dt.date(2024, 7, 8)


class Chain(unittest.TestCase):
    def setUp(self):
        self.days = weekdays(D0, 30)
        self.e1, self.e2 = dt.date(2024, 7, 25), dt.date(2024, 8, 29)
        self.path = [20000.0 + 10 * k for k in range(30)]
        self.ch = OC.Chain(rows_for(self.days, self.path, [dt.date(2024, 7, 18), self.e1, self.e2]))

    def test_forward_from_put_call_parity(self):
        for d, f in list(zip(self.days, self.path))[:5]:
            self.assertAlmostEqual(self.ch.forward("NIFTY", d, self.e1), f, places=6)

    def test_forward_needs_both_sides_traded(self):
        d = self.days[0]
        rows = rows_for([d], [20000.0], [self.e1], n=1,
                        skip={(d, self.e1, k, "PE") for k in (19900.0, 20000.0, 20100.0)})
        self.assertIsNone(OC.Chain(rows).forward("NIFTY", d, self.e1))

    def test_monthlies_are_the_last_expiry_of_each_month(self):
        self.assertEqual(self.ch.monthlies("NIFTY", self.days[0]), [self.e1, self.e2])

    def test_an_early_weekly_is_not_a_monthly_before_later_weeklies_are_listed(self):
        d = self.days[0]
        early = dt.date(2024, 8, 1)                                    # the month's only listed expiry so far
        ch = OC.Chain(rows_for([d], [20000.0], [self.e1, early]))
        self.assertEqual(ch.monthlies("NIFTY", d), [self.e1])

    def test_pick_respects_liquidity(self):
        d = self.days[0]
        skip = {(d, self.e1, 20500.0, "CE")}
        ch = OC.Chain(rows_for([d], [20000.0], [self.e1], skip=skip))
        self.assertIn(ch.pick("NIFTY", d, self.e1, "CE", 20500.0, 100), (20400.0, 20600.0))

    def test_a_redated_expiry_is_followed_only_from_the_change(self):
        new = self.e1 + dt.timedelta(days=-1)
        cut = self.days[10]
        rows = [dict(r, expiry=new) if r["expiry"] == self.e1 and r["date"] >= cut else r
                for r in rows_for(self.days, self.path, [self.e1, self.e2])]
        ch = OC.Chain(rows)
        self.assertEqual(ch.resolve("NIFTY", self.e1, self.days[9]), self.e1)     # not known yet
        self.assertEqual(ch.resolve("NIFTY", self.e1, cut), new)
        self.assertIsNotNone(ch.quote("NIFTY", cut, self.e1, 20000.0, "CE"))

    def test_a_new_expiry_entering_the_window_is_not_a_redate(self):
        rows = rows_for(self.days, self.path, [self.e1])
        rows += rows_for(self.days[5:], self.path[5:], [self.e2])
        self.assertEqual(OC.Chain(rows).moves["NIFTY"], {})


class Risk(unittest.TestCase):
    def test_condor_max_loss_is_width_minus_credit(self):
        legs = [Leg(21000, "CE", -1), Leg(21500, "CE", 1), Leg(19000, "PE", -1), Leg(18500, "PE", 1)]
        self.assertAlmostEqual(OS.max_loss(legs, -120.0), 380.0)

    def test_debit_structure_risks_the_debit(self):
        self.assertAlmostEqual(OS.max_loss([Leg(20000, "CE", 1), Leg(20000, "PE", 1)], 600.0), 600.0)

    def test_unlimited_loss_is_refused(self):
        with self.assertRaises(OS.StructureError):
            OS.max_loss([Leg(21000, "CE", -1)], -100.0)
        with self.assertRaises(OS.StructureError):
            OS.max_loss([Leg(21000, "CE", -1), Leg(19000, "PE", -1)], -200.0)

    def test_slippage_is_always_against_you(self):
        self.assertAlmostEqual(OS.slipped(100.0, 1, 100.0), 101.0)
        self.assertAlmostEqual(OS.slipped(100.0, -1, 100.0), 99.0)
        self.assertAlmostEqual(OS.slipped(1.0, 1, 100.0), 1.1)        # minimum 0.10 point
        self.assertAlmostEqual(OS.slipped(0.06, -1, 100.0), 0.05)     # a sale never fills under 0.05


class Engine(unittest.TestCase):
    def setUp(self):
        self.days = weekdays(D0, 20)
        self.exp = self.days[-1]
        self.flat = [20000.0] * 20
        self.legs = [Leg(20500.0, "CE", -1), Leg(21000.0, "CE", 1), Leg(19500.0, "PE", -1), Leg(19000.0, "PE", 1)]

    def st(self, **kw):
        a = dict(label="iron_condor", expiry=self.exp, legs=self.legs, forward=20000.0, exit_left=1)
        a.update(kw)
        return Structure(**a)

    def test_planned_exit_points_and_r_by_hand(self):
        ch = OC.Chain(rows_for(self.days, self.flat, [self.exp], lot=50))
        t = OS.run_structure(ch, "NIFTY", self.days, 0, self.st(), slip_bps=0.0)
        self.assertEqual(t["exit_why"], "planned")
        # the session with 1 weekday left, not expiry
        self.assertEqual(t["exit_date"], self.days[-2])
        v0, v1 = 0.0, 0.0
        for l in self.legs:
            q0 = ch.quote("NIFTY", self.days[1], self.exp, l.strike, l.kind)
            q1 = ch.quote("NIFTY", self.days[-2], self.exp, l.strike, l.kind)
            v0 += l.qty * max(q0.open, 0)
            v1 += l.qty * q1.close
        self.assertLess(t["entry"], 0)                                # a credit
        self.assertAlmostEqual(t["points"], round(v1 - v0, 4), delta=1.0)  # the 0.10-point minimum slippage aside
        self.assertAlmostEqual(t["r"], t["points"] / t["risk"], places=3)
        self.assertGreater(t["points"], 0)                            # flat market, time decay earned

    def test_eight_orders_of_costs(self):
        ch = OC.Chain(rows_for(self.days, self.flat, [self.exp], lot=50))
        t = OS.run_structure(ch, "NIFTY", self.days, 0, self.st(), slip_bps=0.0)
        self.assertGreater(t["costs"], 8 * 20)                        # Rs 20 a leg each way, plus charges
        self.assertLess(t["r_net"], t["r"])

    def test_no_fill_when_a_leg_has_no_open(self):
        skip = {(self.days[1], self.exp, 19000.0, "PE")}
        ch = OC.Chain(rows_for(self.days, self.flat, [self.exp], skip=skip))
        self.assertIsNone(OS.run_structure(ch, "NIFTY", self.days, 0, self.st()))

    def test_a_stop_exits_at_the_next_open_and_the_wing_caps_the_loss(self):
        path = [20000.0] * 5 + [21500.0] * 15                          # a jump through the whole call spread
        ch = OC.Chain(rows_for(self.days, path, [self.exp], lot=50, n=40))
        t = OS.run_structure(ch, "NIFTY", self.days, 0, self.st(stop_mult=1.0, profit_take=0.5), slip_bps=0.0)
        self.assertEqual(t["exit_why"], "stop")
        self.assertEqual(t["exit_index"], 6)                          # marked at day 5's close, out at day 6's open
        self.assertLess(t["r"], 0)
        self.assertGreaterEqual(t["r"], -1.05)                        # the wing caps it

    def test_profit_take(self):
        ch = OC.Chain(rows_for(self.days, self.flat, [self.exp], lot=50))
        t = OS.run_structure(ch, "NIFTY", self.days, 0, self.st(profit_take=0.05), slip_bps=0.0)
        self.assertEqual(t["exit_why"], "profit take")
        self.assertLess(t["exit_index"], 18)

    def test_stale_leg_is_priced_worst_case_and_counted(self):
        d = self.days[-2]
        skip = {(d, self.exp, 19500.0, "PE")}                          # the short put did not trade at the exit
        rows = rows_for(self.days, self.flat, [self.exp], lot=50, skip=skip)
        for r in rows:
            if r["date"] == d and r["expiry"] == self.exp and r["strike"] == 19500.0 and r["option_type"] == "PE":
                r["settle"] = r["close"] * 3
        ch = OC.Chain(rows)
        t = OS.run_structure(ch, "NIFTY", self.days, 0, self.st(), slip_bps=0.0)
        self.assertEqual(t["stale_legs"], 1)
        clean = OS.run_structure(OC.Chain(rows_for(self.days, self.flat, [self.exp], lot=50)), "NIFTY", self.days, 0,
                                 self.st(), slip_bps=0.0)
        self.assertLess(t["points"], clean["points"])                 # buying back at the higher price

    def test_stress_slippage_lowers_the_result(self):
        ch = OC.Chain(rows_for(self.days, self.flat, [self.exp], lot=50))
        a = OS.run_structure(ch, "NIFTY", self.days, 0, self.st(), slip_bps=100.0)
        b = OS.run_structure(ch, "NIFTY", self.days, 0, self.st(), slip_bps=400.0)
        self.assertLess(b["r_net"], a["r_net"])


class Probe(OL._Condor):
    """Signals on any session up to 20 weekdays out, so a retry can be observed."""
    MONTHLY = False
    WINDOW = 20
    DEFINITION = dataclasses.replace(OL.OptWeeklyCondor.DEFINITION, id="probe", params=(
        ("entry_left", 20), ("exit_left", 1), ("short_mult", 1.0), ("wing_mult", 1.5), ("min_contracts", 100)))


class Retry(unittest.TestCase):
    def test_a_failed_fill_retries_next_session_and_is_counted(self):
        days = weekdays(dt.date(2024, 7, 1), 22)
        exp = dt.date(2024, 7, 25)
        flat = [20000.0] * len(days)
        bars = [{"d": d, "c": f, "raw_c": f, "o": f, "h": f, "l": f} for d, f in zip(days, flat)]
        # every leg misses its open on the first entry day
        rows = rows_for(days, flat, [exp], lot=50, n=20)
        for r in rows:
            if r["date"] == days[1]:
                r["open"] = 0.0
        tr, unfilled = OS.run_options(Probe(), {"NIFTY": bars}, OC.Chain(rows))
        self.assertEqual(unfilled, 1)
        self.assertEqual(len(tr), 1)
        self.assertEqual(tr[0]["entry_date"], days[2])


class Strategies(unittest.TestCase):
    def setUp(self):
        self.days = weekdays(dt.date(2024, 7, 8), 300)
        self.path = [20000.0 + 150 * math.sin(k / 9.0) + 2 * k for k in range(300)]
        self.bars = [{"d": d, "c": f, "raw_c": f, "o": f, "h": f + 5, "l": f - 5} for d, f in zip(self.days, self.path)]
        self.expiries = []
        d = self.days[0]
        while d < self.days[-1] + dt.timedelta(days=40):
            if d.weekday() == 3:
                self.expiries.append(d)
            d += dt.timedelta(days=1)
        rows = []
        for k, (d, f) in enumerate(zip(self.days, self.path)):
            live = [e for e in self.expiries if d <= e <= d + dt.timedelta(days=45)]
            rows += rows_for([d], [f], live, lot=50, n=20)
        self.chain = OC.Chain(rows)

    def test_registered(self):
        for cls in OL.OPTIONS:
            self.assertEqual(cls.DEFINITION.kind, "options")
            self.assertIs(type(registry.get(cls.DEFINITION.id, cls.DEFINITION.version)), cls)

    def test_condors_have_four_defined_risk_legs(self):
        tr, _ = OS.run_options(OL.OptMonthlyCondor(), {"NIFTY": self.bars}, self.chain)
        self.assertGreater(len(tr), 5)
        for t in tr:
            self.assertEqual(t["direction"], "iron_condor")
            self.assertEqual(len(t["strikes"].split(",")), 4)
            self.assertGreater(t["risk"], 0)
            self.assertGreaterEqual(t["r"], -1.0001 - 0.2)            # capped, a gap past the wing aside

    def test_one_trade_per_expiry_and_no_overlap(self):
        for cls in (OL.OptMonthlyCondor, OL.OptWeeklyCondor):
            tr, _ = OS.run_options(cls(), {"NIFTY": self.bars}, self.chain)
            self.assertEqual(len({t["expiry"] for t in tr}), len(tr), cls.DEFINITION.id)
            for a, b in zip(tr, tr[1:]):
                self.assertLessEqual(a["exit_date"], b["entry_date"], cls.DEFINITION.id)

    def test_weekly_exits_the_session_before_expiry(self):
        tr, _ = OS.run_options(OL.OptWeeklyCondor(), {"NIFTY": self.bars}, self.chain)
        self.assertGreater(len(tr), 20)
        for t in tr:
            self.assertLess(t["exit_date"], t["expiry"])

    def test_bull_put_trades_only_above_the_200_day(self):
        fell = [dict(b, c=b["c"] - 2 * k * 3 - 5000 * (k > 250)) for k, b in enumerate(self.bars)]
        tr, _ = OS.run_options(OL.OptBullPutSpread(), {"NIFTY": fell}, self.chain)
        self.assertFalse(any(t["signal_date"] > self.days[250] for t in tr))
        self.assertEqual({t["direction"] for t in tr} - {"bull_put_spread"}, set())

    def test_straddle_rule_compares_implied_with_realised(self):
        calm = OL.OptLongStraddleLowIV()
        f = calm.prepare(self.bars, {})
        self.assertIsNotNone(f["rv"][50])
        wild = [dict(b, c=b["c"] + ((-1) ** k) * 800) for k, b in enumerate(self.bars)]
        tr_wild, _ = OS.run_options(calm, {"NIFTY": wild}, self.chain)
        tr_calm, _ = OS.run_options(calm, {"NIFTY": self.bars}, self.chain)
        self.assertGreater(len(tr_wild), len(tr_calm))                 # high realised makes implied look cheap
        self.assertTrue(all(t["direction"] == "long_straddle" for t in tr_wild))

    def test_signals_do_not_use_later_data(self):
        cut = self.days[200]
        short_chain = OC.Chain([{"date": d, "symbol": "NIFTY", "expiry": k[0], "strike": k[1], "option_type": k[2],
                                 "open": q.open, "high": q.high, "low": q.low, "close": q.close, "settle": q.settle,
                                 "contracts": q.contracts, "oi": 1, "lot": q.lot}
                                for d, day in self.chain.q["NIFTY"].items() if d <= cut for k, q in day.items()])
        short_bars = [b for b in self.bars if b["d"] <= cut]
        for cls in OL.OPTIONS:
            s = cls()
            fa, fb = s.prepare(self.bars, {}), s.prepare(short_bars, {})
            for i in range(0, 195, 3):
                a = s.structure_at(i, self.bars, fa, self.chain, "NIFTY", {})
                b = s.structure_at(i, short_bars, fb, short_chain, "NIFTY", {})
                self.assertEqual(a, b, (cls.DEFINITION.id, i))


if __name__ == "__main__":
    unittest.main()
