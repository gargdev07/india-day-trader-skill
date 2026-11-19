"""The look-ahead audit: it catches each planted cheat, passes clean rules, and checks every strategy kind."""

import datetime as dt
import json
import os
import random
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.options import chain as OC  # noqa: E402
from india_quant.options.sim import Leg, Structure  # noqa: E402
from india_quant.research import causality as C  # noqa: E402
from india_quant.research import data as D  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import futures_library as FL  # noqa: E402
from india_quant.strategy import library as L  # noqa: E402
from india_quant.strategy import options_library as OL  # noqa: E402
from india_quant.strategy import registry, sim  # noqa: E402
from india_quant.strategy.base import ExitPlan  # noqa: E402

SEED = 7000                                       # outside the study's seeds


def market(**kw):
    a = dict(seed=SEED, stocks=12, event_prob=0.015)
    a.update(kw)
    return Y.market_dataset(Y.Market(**a))[0]


class Cheats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol, _ = R.load_protocol()
        cls.ds = market()

    def test_every_planted_cheat_is_flagged_and_names_the_right_test(self):
        where = {"syn_peek_feature": "feature", "syn_peek_bars": "signal", "syn_peek_context": "signal", "syn_peek_filter": "signal",
                 "syn_peek_exit": "exit", "syn_peek_global": "feature", "syn_peek_cross": "signal"}
        self.assertEqual(set(where), set(Y.CHEATS))
        for sid, cls in Y.CHEATS.items():
            r = C.audit(cls(), self.ds, self.protocol)
            self.assertFalse(r["clean"], sid)
            self.assertIn(where[sid], r["by_test"], (sid, r["by_test"]))

    def test_clean_rules_are_not_flagged(self):
        for cls in Y.SYNTHETIC.values():
            r = C.audit(cls(), self.ds, self.protocol, R.run)
            self.assertTrue(r["clean"], r["shown"][:3])
            self.assertGreater(r["cuts"], 20)
            self.assertGreater(r["engine_trades_compared"], 20)

    def test_the_audit_repeats_exactly(self):
        a = C.audit(Y.SynPeekFilter(), self.ds, self.protocol)
        b = C.audit(Y.SynPeekFilter(), self.ds, self.protocol)
        self.assertEqual(a, b)

    def test_the_gate_fails_a_cheat_whose_numbers_look_great(self):
        s = Y.SynPeekFeature()
        _, st, checks, verdict = R.judge_development(s, self.ds, self.protocol, look_ahead=False)
        self.assertEqual(verdict, "PASS")                 # the performance checks alone are fooled
        self.assertGreater(st["avg_r_net"], 0.3)
        _, _, checks, verdict = R.judge_development(s, self.ds, self.protocol)
        self.assertEqual(verdict, "FAIL")
        self.assertEqual([c["name"] for c in checks if not c["pass"]], ["no look-ahead"])

    def test_the_gate_passes_the_audit_on_a_clean_rule_and_says_so(self):
        _, st, checks, _ = R.judge_development(Y.SynEventStrategy(), self.ds, self.protocol)
        self.assertTrue([c for c in checks if c["name"] == "no look-ahead"][0]["pass"])
        self.assertTrue(st["look_ahead_audit"]["clean"])


class PriceLevels(unittest.TestCase):
    def test_an_absolute_price_rule_is_flagged_as_scale_dependent(self):
        class Level(Y.SynEventStrategy):
            def signal_at(self, i, bars, f, ctx):
                s = super().signal_at(i, bars, f, ctx)
                return s if s is not None and bars[i]["c"] > 400 else None
        r = C.audit(Level(), market(stocks=20, event_prob=0.02), R.load_protocol()[0])
        self.assertIn("price scale", r["by_test"])

    def test_a_futures_rule_reading_the_adjusted_level_is_flagged(self):
        class LevelFut(FL.FutTSMOM):
            def signal_at(self, i, bars, f, ctx):
                s = super().signal_at(i, bars, f, ctx)
                return s if s is not None and int(bars[i]["c"] / 500) % 2 == 0 else None
        ds = _futures_ds()
        self.assertIn("price shift", C.audit(LevelFut(), ds, R.load_protocol()[0])["by_test"])

    def test_the_real_tsmom_rule_is_not(self):
        self.assertTrue(C.audit(FL.FutTSMOM(), _futures_ds(), R.load_protocol()[0])["clean"])


def _futures_ds():
    rng = random.Random(3)
    days = Y.sessions(dt.date(2019, 7, 1), dt.date(2025, 10, 31))
    px, bars = 20000.0, []
    for d in days:
        px *= 1 + rng.gauss(0.0003, 0.01)
        bars.append({"d": d, "o": px * 0.999, "h": px * 1.008, "l": px * 0.992, "c": px, "raw_c": px, "expiry": d, "roll": False,
                     "next_raw_c": None, "next_expiry": None, "lot": 65, "month": (d.year, d.month), "spot": px})
    return D.Dataset("development", {"NIFTY": bars}, [], {}, days, {}, set(), {})


class Options(unittest.TestCase):
    def setUp(self):
        self.days = Y.sessions(dt.date(2024, 7, 1), dt.date(2025, 3, 31))
        self.bars = [{"d": d, "c": 24000.0, "raw_c": 24000.0, "o": 24000.0, "h": 24010.0, "l": 23990.0} for d in self.days]
        rows = []
        for k, d in enumerate(self.days):
            e = self.days[min(k + 15, len(self.days) - 1)]
            for s in (24000.0, 24100.0):
                for kind in ("CE", "PE"):
                    rows.append({"date": d, "symbol": "NIFTY", "expiry": e, "strike": s, "option_type": kind, "open": 100.0, "high": 110.0,
                                 "low": 90.0, "close": 100.0 + (k % 3), "settle": 100.0, "contracts": 500, "oi": 1, "lot": 75})
        self.chain = OC.Chain(rows)
        self.ds = D.Dataset("development", {"NIFTY": self.bars}, [], {"chain": self.chain}, self.days, {}, set(), {})

    def test_a_strategy_reading_a_later_chain_date_is_flagged(self):
        class Peek(OL.OptionStrategy):
            DEFINITION = OL.OptMonthlyCondor.DEFINITION

            def structure_at(self, i, bars, f, chain, sym, ctx):
                later = bars[i]["d"] + dt.timedelta(days=7)
                while later.weekday() >= 5:
                    later += dt.timedelta(days=1)
                ex = chain.expiries(sym, bars[i]["d"])
                if not ex or chain.expiries(sym, later) is None:
                    return None
                return Structure("x", ex[0], [Leg(24000.0, "CE", 1)], 24000.0, 1, "peek")
        r = C.audit(Peek(), self.ds, R.load_protocol()[0])
        self.assertIn("signal", r["by_test"])
        self.assertIn("after the cut", r["shown"][0]["detail"])

    def test_a_clean_options_rule_passes(self):
        class Clean(OL.OptionStrategy):
            DEFINITION = OL.OptMonthlyCondor.DEFINITION

            def structure_at(self, i, bars, f, chain, sym, ctx):
                ex = chain.expiries(sym, bars[i]["d"])
                return Structure("x", ex[0], [Leg(24000.0, "CE", 1)], 24000.0, 1, "clean") if ex else None
        self.assertTrue(C.audit(Clean(), self.ds, R.load_protocol()[0])["clean"])

    def test_the_guard_allows_the_cut_date_and_refuses_later(self):
        g = C.GuardedChain(self.chain, self.days[5])
        self.assertTrue(g.expiries("NIFTY", self.days[5]))
        with self.assertRaises(C.LookAheadAccess):
            g.expiries("NIFTY", self.days[6])
        with self.assertRaises(C.LookAheadAccess):
            g.resolve("NIFTY", self.days[20], self.days[6])
        with self.assertRaises(C.LookAheadAccess):
            g.q


class Engine(unittest.TestCase):
    def test_a_planted_engine_peek_is_flagged_and_the_real_engine_is_not(self):
        protocol, _ = R.load_protocol()
        ds = market()
        s = Y.SynEventStrategy()
        real = sim.run_daily
        clean, n = C.engine_prefix(s, ds, protocol, R.run)
        self.assertEqual(clean, [])
        self.assertGreater(n, 50)

        def peeking(bars, i, plan, slip_bps=3.0, force_close=False):
            """The bug to catch: quietly leaves at the best close of the next 12 bars."""
            e = i + 1
            if e < len(bars):
                best = max(range(e, min(e + 12, len(bars))), key=lambda j: bars[j]["c"])
                plan = ExitPlan(plan.stop_distance, max_bars=best - e + 1)
            return real(bars, i, plan, slip_bps, force_close)
        with mock.patch.object(sim, "run_daily", peeking):
            flagged, _ = C.engine_prefix(s, ds, protocol, R.run)
        self.assertTrue(flagged)


class Intraday(unittest.TestCase):
    def test_all_real_intraday_rules_are_clean_and_a_cheat_is_not(self):
        sess = Y.intraday_sessions()
        for cls in (L.ORB15, L.VWAPReclaim, L.IntradayMeanReversion, L.GapAndGo):
            r = C.audit_intraday(cls(), sess)
            self.assertTrue(r["clean"], (cls.DEFINITION.id, r["shown"][:2]))
            self.assertGreater(r["cuts"], 100)

        class Peek(L.ORB15):
            def session_signal(self, day, ctx):
                last = [b for b in day if b is not None][-1]
                got = super().session_signal(day, ctx)
                return got if got and last["c"] > day[0]["o"] else None     # only on days that end up
        self.assertFalse(C.audit_intraday(Peek(), sess)["clean"])


class RecordedStudy(unittest.TestCase):
    """The published evidence: it must exist, agree with itself, and cover every real strategy."""

    def test_the_recorded_study_met_its_criteria_from_a_clean_commit(self):
        folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "tester_validation")
        with open(os.path.join(folder, "lookahead_results.json"), encoding="utf-8") as fh:
            doc = json.load(fh)
        self.assertFalse(doc["git_dirty"])
        self.assertTrue(all(c["pass"] for c in doc["criteria"].values()))
        log = os.path.join(folder, "lookahead_experiments.jsonl")
        self.assertEqual(R.X.verify(log), [])
        rows = R.X.read(log)
        self.assertEqual(len(rows), 45)
        self.assertTrue(all(r["flagged"] for r in rows if r["cheat"]))
        self.assertFalse(any(r["flagged"] for r in rows if not r["cheat"]))

    def test_every_real_strategy_has_an_audit_record_and_no_status_moved(self):
        """Validation 2 audited the 34 strategies registered then; none of them has moved since. Later strategies are judged
        with the audit inside their development gate."""
        audits = {r["strategy"]: r for r in R.X.read() if r["kind"] == "causality_audit"}
        later = {"lowvol_momentum@1", "residual_momentum@1", "low_volatility@1", "frog_in_pan@1"}
        later |= {k for k in registry.keys() if not k.endswith("@1")}  # batches 3-5: audited inside their development gate
        later |= {k for k in registry.keys() if k.startswith("mom2_")}  # momentum v2 (B9): the same, inside development
        self.assertEqual(set(audits), set(registry.keys()) - later)

        def version_status(key):                       # a status entry names its version (absent = version 1)
            sid, v = key.split("@")
            mine = [e for e in registry.history(sid) if (e.get("version") or "1") == v]
            return mine[-1]["status"] if mine else None
        self.assertFalse([k for k in audits if version_status(k) in ("VALIDATION", "PAPER_APPROVED", "PAPER_ACTIVE")])

    def test_no_audit_record_holds_pnl(self):
        for r in R.X.read():
            if r["kind"] == "causality_audit":
                self.assertNotIn("avg_r_net", json.dumps(r))


class Boundaries(unittest.TestCase):
    def test_truncate_context_cuts_dated_tables_only(self):
        d0, d1 = dt.date(2024, 1, 1), dt.date(2024, 1, 2)
        ctx = C.truncate_context({"market_up": {d0: True, d1: False}, "industry": {"X": "Banks"}, "n": 3}, d0)
        self.assertEqual(ctx, {"market_up": {d0: True}, "industry": {"X": "Banks"}, "n": 3})

    def test_cheats_stay_out_of_the_registry(self):
        self.assertFalse([k for k in registry.keys() if k.startswith("syn_")])


if __name__ == "__main__":
    unittest.main()
