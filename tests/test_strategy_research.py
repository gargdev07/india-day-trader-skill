"""The intraday research candidates: look-ahead safety, the conservative bar simulation, costs, and that the live
runtime never lets an unapproved candidate trade."""

import copy
import datetime as dt
import random
import unittest

from india_quant.intraday import research as RS
from india_quant.intraday import strategies as S

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
DAY = dt.date(2026, 11, 16)


def bar(k, o, h, l, c, v=1000):
    return {"start": dt.datetime.combine(DAY, dt.time(9, 15), IST) + dt.timedelta(minutes=5 * k), "o": o, "h": h, "l": l,
            "c": c, "v": v, "quality": []}


def walk(seed, n=75, px=100.0):
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        o = px
        c = round(px * (1 + rnd.gauss(0, 0.004)), 2)
        h, l = round(max(o, c) * (1 + abs(rnd.gauss(0, 0.002))), 2), round(min(o, c) * (1 - abs(rnd.gauss(0, 0.002))), 2)
        out.append(bar(k, o, h, l, c, rnd.randint(500, 5000)))
        px = c
    return out


ORB = dict(range_minutes=15, vol_mult=1.5, min_range_pct=0.3, max_range_pct=2.5, last_entry="13:30", target_r=2.0,
           timeframe="5m")
VWAP = dict(not_before="09:45", last_entry="14:00", lookback=6, dev_pct=0.4, min_risk_pct=0.2, max_risk_pct=2.0,
            target_r=1.5, timeframe="5m")


class LookAhead(unittest.TestCase):
    def test_no_decision_depends_on_a_later_bar(self):
        """For every bar k: the decision on bar k with the true history equals the decision after every later bar is
        replaced by noise; and the harness's trade (signal time) is unchanged up to the signal."""
        for rule, p in ((S.orb_volume_rule, ORB), (S.vwap_reclaim_rule, VWAP)):
            for seed in range(40):
                bars = walk(seed)
                decided = [rule(bars[k], bars[:k], p) for k in range(len(bars))]
                for k in range(0, len(bars), 7):
                    noisy = bars[:k + 1] + walk(1000 + seed, len(bars) - k - 1, bars[k]["c"])
                    for j in range(k + 1):
                        self.assertEqual(rule(noisy[j], noisy[:j], p), decided[j])

    def test_the_harness_only_hands_completed_history(self):
        seen = []

        def spy(c, prior, p):
            seen.append((c["start"], [x["start"] for x in prior]))
            self.assertTrue(all(x["start"] < c["start"] for x in prior))
            return None
        RS.simulate_day(spy, {}, walk(1))
        self.assertEqual(len(seen), 75)
        self.assertEqual(seen[10][1], [s for s, _ in seen[:10]])

    def test_signals_found_in_random_walks(self):
        n = sum(1 for seed in range(300) if RS.simulate_day(S.vwap_reclaim_rule, VWAP, walk(seed)))
        self.assertGreater(n, 0)                                              # the rules are not vacuous


class Simulation(unittest.TestCase):
    def rule_at(self, k, stop, target):
        def rule(c, prior, p):
            return {"entry_ref": c["c"], "stop": stop, "target": target, "reason": "probe"} if len(prior) == k else None
        return rule

    def flat(self, n=75, px=100.0):
        return [bar(k, px, px + 0.1, px - 0.1, px) for k in range(n)]

    def test_entry_is_the_next_open_plus_slippage_and_both_touched_is_the_stop(self):
        bars = self.flat()
        bars[11] = bar(11, 100.2, 100.3, 100.1, 100.2)
        bars[12] = bar(12, 100.2, 103.0, 98.0, 100.0)                          # touches both
        t = RS.simulate_day(self.rule_at(10, 99.0, 102.0), {}, bars, slip_bps=3.0)
        self.assertAlmostEqual(t["entry"], round(100.2 * 1.0003, 2))
        self.assertEqual(t["exit_reason"], "stop")
        self.assertAlmostEqual(t["exit"], round(99.0 * 0.9997, 2))
        self.assertLess(t["net_r"], t["gross_r"])                              # costs always cost

    def test_a_gap_through_the_stop_exits_at_the_open(self):
        bars = self.flat()
        bars[12] = bar(12, 97.0, 97.5, 96.5, 97.2)
        t = RS.simulate_day(self.rule_at(10, 99.0, 102.0), {}, bars, slip_bps=0.0)
        self.assertEqual((t["exit_reason"], t["exit"]), ("stop", 97.0))
        self.assertLess(t["gross_r"], -1.0)                                    # worse than the planned 1 R

    def test_an_entry_opening_below_the_stop_is_not_taken_and_time_exit_at_square_off(self):
        bars = self.flat()
        bars[11] = bar(11, 98.5, 98.6, 98.4, 98.5)
        self.assertIn("skipped", RS.simulate_day(self.rule_at(10, 99.0, 102.0), {}, bars))
        t = RS.simulate_day(self.rule_at(10, 99.0, 102.0), {}, self.flat())
        self.assertEqual(t["exit_reason"], "time")
        self.assertEqual(t["exit_at"].strftime("%H:%M"), "15:10")

    def test_no_signal_after_square_off_and_sizing_risks_the_fixed_amount(self):
        self.assertIsNone(RS.simulate_day(self.rule_at(70, 99.0, 102.0), {}, self.flat()))
        t = RS.simulate_day(self.rule_at(10, 99.0, 102.0), {}, self.flat(), risk_rupees=1000.0, slip_bps=0.0)
        self.assertEqual(t["qty"], 1000)                                       # 1 rupee of risk per share
        t = RS.simulate_day(self.rule_at(10, 99.99, 102.0), {}, self.flat(), risk_rupees=1000.0, capital=50000, slip_bps=0.0)
        self.assertEqual(t["qty"], 500)                                        # capped by the capital

    def test_the_verdict_never_calls_a_short_sample_an_edge(self):
        trades = [{"net_r": 0.5, "gross_r": 0.6, "costs": 10.0, "exit_reason": "target", "date": DAY}] * 50
        self.assertTrue(RS.summary(trades, [], 60, 40)["verdict"].startswith("insufficient evidence"))
        many = trades * 3
        self.assertIn("NOT approval evidence", RS.summary(many, [], 60, 40)["verdict"])


class RulesAndGates(unittest.TestCase):
    def test_orb_volume_needs_volume_a_normal_range_and_only_the_first_breakout(self):
        bars = [bar(0, 100, 100.5, 99.8, 100.2, 1000), bar(1, 100.2, 100.6, 100.0, 100.4, 1000),
                bar(2, 100.4, 100.7, 100.1, 100.3, 1000)]
        weak = bar(3, 100.3, 100.9, 100.3, 100.8, 1200)                         # above the range, 1.2x volume
        strong = bar(3, 100.3, 100.9, 100.3, 100.8, 2000)
        self.assertIsNone(S.orb_volume_rule(weak, bars, ORB))
        d = S.orb_volume_rule(strong, bars, ORB)
        self.assertEqual((d["stop"], d["target"]), (99.8, round(100.8 + 2 * (100.8 - 99.8), 2)))
        self.assertIsNone(S.orb_volume_rule(bar(4, 100.8, 101.5, 100.7, 101.4, 3000), bars + [strong], ORB))
        narrow = [bar(k, 100, 100.05, 99.98, 100.02, 1000) for k in range(3)]
        self.assertIsNone(S.orb_volume_rule(bar(3, 100, 100.2, 100, 100.1, 5000), narrow, ORB))
        flagged = copy.deepcopy(bars)
        flagged[1]["quality"] = ["feed_outage"]
        self.assertIsNone(S.orb_volume_rule(strong, flagged, ORB))
        novol = copy.deepcopy(bars)
        novol[0]["v"] = None
        self.assertIsNone(S.orb_volume_rule(strong, novol, ORB))               # live: strict
        self.assertIsNotNone(S.orb_volume_rule(strong, novol, dict(ORB, allow_missing_volume=1)))

    def test_the_candidates_are_loaded_but_never_approved(self):
        import tempfile
        from india_quant.engine.engine import Engine, SimClock, load_config
        from india_quant.engine import activation as A
        from india_quant.intraday.runtime import load_intraday_config
        icfg = load_intraday_config()
        load, excluded = S.loader(icfg, icfg["timeframes"])
        e = Engine(tempfile.mkdtemp(), load_config(), SimClock(), strategy_loader=load)
        for sid in ("intraday_orb_volume", "intraday_vwap_reclaim"):
            self.assertNotIn(sid, e.strategies)                         # retired (fix plan B12)
        for sid in ("intraday_orb",):                                   # the plumbing probe
            self.assertIn(sid, e.strategies)
            self.assertFalse(e.strategies[sid].test)
            entry = type("O", (), {"role": "entry", "strategy": sid})()
            ok, why = A.allows(e, entry)
            self.assertFalse(ok, "%s must not be active: %s" % (sid, why))
            self.assertNotIn(sid, A.active_ids(e.cfg, e.state.disabled, e.status_fn))
        e.broker.ledger.close()


if __name__ == "__main__":
    unittest.main()
