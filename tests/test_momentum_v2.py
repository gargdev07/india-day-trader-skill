"""Momentum v2 (fix plan B9, research/PREREGISTRATION_MOMENTUM_V2.md, E00336): the frozen rules on synthetic charts.
No market data."""

import dataclasses
import datetime as dt
import unittest

from india_quant.research import runner as RN
from india_quant.strategy import momentum_v2 as M
from india_quant.strategy import registry
from india_quant.strategy import sim


def calendar(n=400, start=dt.date(2023, 1, 2)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def chart(cal, drift, wobble=0.0, crash_at=None, turn_at=None):
    bars, px = [], 100.0
    for k, d in enumerate(cal):
        px *= 1 + (drift if turn_at is None or k < turn_at else -0.02) + (wobble if k % 2 else -wobble)
        if crash_at is not None and k == crash_at:
            px *= 0.7                                                          # a 30 % fall: no stop may sell it
        bars.append({"d": d, "o": px, "h": px * 1.01, "l": px * 0.99, "c": px, "v": 100000, "u": True})
    return bars


def strat(cls=M.Mom2Plain, **params):
    s = cls()
    if params:
        d = dataclasses.replace(s.DEFINITION, params=tuple((k, params.get(k, v)) for k, v in s.DEFINITION.params))
        s = type("Variant", (cls,), {"DEFINITION": d})()
    return s


class Rules(unittest.TestCase):
    def setUp(self):
        self.cal = calendar()
        # UP leads, falls 30 % in one day (no stop may sell it), then turns down and is sold at a rebalance
        self.charts = {"UP": chart(self.cal, 0.002, 0.001, crash_at=300, turn_at=340), "FLAT": chart(self.cal, 0.0004, 0.004),
                       "DOWN": chart(self.cal, -0.001, 0.001)}
        self.ctx = {"market_up": {d: True for d in self.cal}}

    def trades(self, s=None, ctx=None):
        return sim.run_cross_sectional(s or strat(top=1), self.charts, self.cal, ctx or self.ctx)[0]

    def test_a_name_kept_at_every_rebalance_is_one_trade_with_no_stop(self):
        t = [x for x in self.trades() if x["symbol"] == "UP"]
        self.assertEqual(len(t), 1)                                           # one trade, not one a month
        self.assertEqual(t[0]["exit_why"], "rebalance")                       # sold when it left the top 1
        self.assertGreater(t[0]["rebalances_held"], 3)
        self.assertNotIn("stop", t[0]["exit_why"])                            # the 30 % fall did not sell it
        self.assertIsNone(t[0]["stop"])

    def test_one_r_is_ten_percent_of_the_entry_value(self):
        t = self.trades()[0]
        self.assertAlmostEqual(t["risk"], t["entry"] * 0.10, places=2)
        self.assertAlmostEqual(t["r"], (t["exit"] - t["entry"]) / t["risk"], places=3)

    def test_the_regime_filter_sells_everything_and_buys_nothing_in_a_down_market(self):
        firsts = M._first_sessions(self.cal)
        down_from = next(d for d in firsts if d > self.cal[275])
        ctx = {"market_up": {d: d < down_from for d in self.cal}}
        on = self.trades(strat(top=1, regime_filter=True), ctx)
        self.assertTrue(on)
        next_session = self.cal[self.cal.index(down_from) + 1]
        self.assertEqual(max(x["exit_date"] for x in on), next_session)
        self.assertTrue(all(x["signal_date"] < down_from for x in on))
        off = self.trades(strat(top=1, regime_filter=False), ctx)                 # the base ignores the market
        self.assertTrue(any(x["exit_date"] > down_from for x in off))

    def test_inverse_volatility_weights_favour_the_calmer_name_and_sum_to_one(self):
        d = [x for x in M._first_sessions(self.cal) if x < self.cal[290]][-1]     # before the fall
        s = strat(top=2, weighting="inverse_vol")
        snap = {k: (b.index(next(x for x in b if x["d"] == d)), b, s.prepare(b, {})) for k, b in self.charts.items()}
        sigs = s.select(d, snap, self.ctx)
        w = {x.instrument: x.features["weight"] for x in sigs}
        self.assertAlmostEqual(sum(w.values()), 1.0, places=5)
        self.assertGreater(w["UP"], w["FLAT"])                                 # UP wobbles less than FLAT

    def test_every_family_scores_and_ranks_without_inventing_data(self):
        idx = {d: 1000 * (1.0005 ** k) for k, d in enumerate(self.cal)}
        for cls in M.MOMENTUM_V2:
            t = sim.run_cross_sectional(strat(cls, top=1), self.charts, self.cal, dict(self.ctx, index_close=idx))[0]
            self.assertTrue(t, cls.DEFINITION.id)
        t = sim.run_cross_sectional(strat(M.Mom2Residual, top=1), self.charts, self.cal, self.ctx)[0]
        self.assertEqual(t, [])                                                # no index: residuals are not computed


class Registered(unittest.TestCase):
    def test_four_new_versions_with_the_frozen_base_and_the_v23_grid(self):
        protocol, _ = RN.load_protocol()
        for sid in ("mom2_plain", "mom2_high52", "mom2_lowvol", "mom2_residual"):
            s = registry.get(sid, "1")
            self.assertEqual({k: s.definition.p[k] for k in ("top", "weighting", "regime_filter")},
                             {"top": 15, "weighting": "equal", "regime_filter": False})
            v = RN.variants_for(s, protocol["grids"][sid])
            self.assertEqual(len(v), 12)
            self.assertFalse(RN.pbo_gated(s, protocol))                        # registered after v22's date: reported
            status = registry.status_for(s.definition)
            self.assertIn(status, ("SUSPENDED", "REJECTED", "PAPER_ACTIVE"))
            if status == "PAPER_ACTIVE":
                record = registry.history(sid)[-1]
                self.assertEqual(record["fingerprint"], s.definition.fingerprint())
                self.assertTrue(record.get("evidence"))

    def test_the_daily_shadow_book_does_not_trade_them(self):
        from india_quant.engine import shadow as SH
        self.assertFalse([k for k in SH.candidates() if k.startswith("mom2")])


if __name__ == "__main__":
    unittest.main()


class PeriodEnd(unittest.TestCase):
    def test_a_name_held_when_the_data_ends_is_closed_at_the_last_close_not_dropped(self):
        cal = calendar()
        charts = {"UP": chart(cal, 0.002, 0.001), "FLAT": chart(cal, 0.0004, 0.004)}
        t = sim.run_cross_sectional(strat(top=1), charts, cal, {"market_up": {d: True for d in cal}})[0]
        self.assertEqual(len(t), 1)
        self.assertEqual((t[0]["symbol"], t[0]["exit_why"], t[0]["exit_date"]), ("UP", "data ended", cal[-1]))


class AccountReplay(unittest.TestCase):
    def test_a_weighted_trade_without_a_stop_is_sized_to_its_weight(self):
        from india_quant.research import portfolio as PF
        cal = calendar(60)
        t = {"n": 0, "symbol": "AAA", "entry_date": cal[1], "exit_date": cal[30], "signal_date": cal[0],
             "entry": 100.0, "stop": None, "exit": 110.0, "risk": 10.0, "weight": 0.25}
        lim = {"max_positions": None, "risk_per_trade_pct": 100.0, "max_position_pct": 100.0, "min_cash_buffer_pct": 0.0,
               "max_order_value": None, "max_open_risk_pct": None, "max_gross_exposure_pct": None}
        closes = {"AAA": ([d for d in cal], [100.0] * 60)}
        r = PF.simulate([t], closes, cal, lim, capital=100000.0)
        self.assertEqual(r["fills"][0]["shares"], 250)                         # 25 % of Rs 1,00,000 at Rs 100
        self.assertEqual(r["fills"][0]["binding"], "weight")


class WalkForwardChronology(unittest.TestCase):
    def test_variant_choice_uses_only_completed_outcomes(self):
        start = dt.date(2020, 1, 1)
        cutoff = dt.date(2021, 1, 1)
        closed = {"signal_date": start, "exit_date": cutoff - dt.timedelta(days=1), "r_net": 0.1}
        overlapping = dict(closed, exit_date=cutoff, r_net=99.0)
        terminal_mark = dict(closed, exit_why="data ended", r_net=99.0)
        base = [closed] * 30
        candidate = [dict(closed, r_net=0.2)] * 29
        selected = []
        for future_r in (99.0, -99.0):
            variants = {"base": base, "candidate": candidate + [dict(overlapping, r_net=future_r), terminal_mark]}
            _, _, chosen, counts = RN._walk_forward(variants, base, start, [2021])
            self.assertEqual(counts[2021], {"base": 30, "candidate": 29})
            selected.append(chosen[2021])
        self.assertEqual(selected, ["base", "base"])


class Forward(unittest.TestCase):
    def test_the_forward_test_tracks_only_the_families_that_passed_and_approves_nothing(self):
        from india_quant.research import mom2_forward as MF
        self.assertEqual(MF.FAMILIES, ("mom2_plain", "mom2_high52", "mom2_lowvol"))
        doc = {"generated": "x", "forward_from": "2026-11-02", "data_to": "2026-11-17", "protocol": "23",
               "families": {"mom2_plain": {"status": "SUSPENDED", "trades": 1, "closed": 0, "open": 1,
                                           "avg_r_net_marked": 0.1, "closed_avg_r_net": None,
                                           "holdings": [{"symbol": "AAA", "since": "2026-11-03", "entry": 1, "mark": 1.01,
                                                         "r_net_marked": 0.1, "weight": 0.0667}]}}}
        text = MF.render(doc)
        self.assertIn("Nothing here approves a strategy", text)
        self.assertIn("| AAA |", text)


class SplitCheck(unittest.TestCase):
    def test_an_exact_one_for_five_split_is_undone(self):
        from india_quant.research import portfolio as PF
        xs = [(dt.date(2022, 8, 10), 198.93), (dt.date(2022, 8, 11), 39.79), (dt.date(2022, 8, 12), 40.0)]
        out, splits = PF.undo_splits(xs)
        self.assertEqual(len(splits), 1)
        self.assertAlmostEqual(out[dt.date(2022, 8, 10)], 198.93 * 39.79 / 198.93, places=4)
