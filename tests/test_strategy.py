"""india_quant.strategy: causal features, definitions and the lock, every strategy's rules, the engine,
the registry. Series marked SYNTHETIC are made-up test data (a seeded random walk), never research data."""

import dataclasses
import datetime as dt
import gzip
import json
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from _load import fx, load  # noqa: E402
from india_quant.strategy import base, features as F, library as L, registry as R, sim  # noqa: E402

D = dt.date


def SYNTHETIC_walk(n=420, seed=7, start=100.0):
    rng = random.Random(seed)
    bars, c = [], start
    d = D(2024, 1, 1)
    for i in range(n):
        o = c * (1 + rng.gauss(0, 0.006))
        c = o * (1 + rng.gauss(0.0004, 0.015))
        h, l = max(o, c) * (1 + abs(rng.gauss(0, 0.005))), min(o, c) * (1 - abs(rng.gauss(0, 0.005)))
        bars.append({"d": d + dt.timedelta(days=i), "o": o, "h": h, "l": l, "c": c, "v": rng.randint(100000, 1000000)})
    return bars


def bars_from(rows, start=D(2024, 1, 1)):
    out = []
    for i, r in enumerate(rows):
        o, h, l, c, v = r if len(r) == 5 else (*r, 1000)
        out.append({"d": start + dt.timedelta(days=i), "o": o, "h": h, "l": l, "c": c, "v": v})
    return out


class Features(unittest.TestCase):
    def setUp(self):
        self.b = SYNTHETIC_walk()
        self.c = [x["c"] for x in self.b]

    def test_no_look_ahead_in_any_feature(self):
        series = {
            "sma": lambda b: F.sma([x["c"] for x in b], 20), "ema": lambda b: F.ema([x["c"] for x in b], 20),
            "rsi": lambda b: F.rsi([x["c"] for x in b], 14), "atr": lambda b: F.atr(b, 14),
            "highest": lambda b: F.highest([x["c"] for x in b], 20, False),
            "lowest": lambda b: F.lowest([x["c"] for x in b], 20),
            "macd": lambda b: F.macd([x["c"] for x in b])[2], "boll": lambda b: F.bollinger([x["c"] for x in b])[1],
            "adx": lambda b: F.adx(b)[0], "supertrend": lambda b: F.supertrend(b)[0],
            "donchian": lambda b: F.donchian(b)[0], "rvol": lambda b: F.relative_volume(b),
            "gap": F.gap_pct, "rv": lambda b: F.realized_vol([x["c"] for x in b]),
            "vwap": lambda b: F.session_vwap(b, lambda x: x["d"].isocalendar()[1]),
            "ret": lambda b: F.trailing_return([x["c"] for x in b], 252, 21), "nr7": F.narrowest_range,
        }
        for name, fn in series.items():
            full = fn(self.b)
            self.assertEqual(len(full), len(self.b), name)
            for cut in (30, 120, 260, 400):
                part = fn(self.b[:cut])
                for i in range(cut):
                    a, b = full[i], part[i]
                    if isinstance(a, float) and isinstance(b, float):
                        self.assertAlmostEqual(a, b, places=9, msg="%s leaks at %d" % (name, i))
                    else:
                        self.assertEqual(a, b, "%s leaks at %d" % (name, i))

    def test_matches_the_tools_the_strategies_were_published_with(self):
        bt, scan = load("trader-backtest", "backtest"), load("trader-scanner", "scan")
        self.assertEqual(F.sma(self.c, 200), bt.sma_series(self.c, 200))
        self.assertEqual(F.atr(self.b, 14), bt.atr_series(self.b, 14))
        for i in (20, 100, 300):
            self.assertAlmostEqual(F.rsi(self.c[:i + 1], 14)[-1], scan.rsi(self.c[:i + 1], 14), places=12)
        for i in range(63, 400, 7):
            w = self.c[i - 62:i + 1]
            self.assertEqual(L.find_setups(w), scan.find_setups(w)[0], i)

    def test_known_values(self):
        self.assertEqual(F.sma([1, 2, 3, 4], 2), [None, 1.5, 2.5, 3.5])
        self.assertEqual(F.highest([3, 1, 2, 5], 2, include_current=False), [None, None, 3, 2])
        self.assertAlmostEqual(F.gap_pct(bars_from([(100, 101, 99, 100), (102, 103, 101, 102)]))[1], 2.0)
        self.assertEqual(F.narrowest_range(bars_from([(10, 12, 8, 10)] * 6 + [(10, 10.5, 9.5, 10)]))[-1], True)


class Definitions(unittest.TestCase):
    def test_every_definition_is_complete_and_locked(self):
        self.assertEqual(R.check(), [])
        keys = R.keys()
        self.assertEqual(len(keys), len(set(keys)))
        versions = {}
        for k in keys:                                   # a new version only beside its predecessors: 1, 2, ...
            sid, v = k.split("@")
            versions.setdefault(sid, []).append(int(v))
        for sid, vs in versions.items():
            self.assertEqual(sorted(vs), list(range(1, len(vs) + 1)), sid)
        self.assertEqual(len(versions), 42)                      # + momentum v2 (fix plan B9)
        for k in R.keys():
            d = R.REGISTRY[k].DEFINITION
            self.assertTrue(d.hypothesis and d.source and d.entry and d.exit and d.stop, k)

    def test_a_rule_change_without_a_new_version_is_caught(self):
        d = L.RSI2Trend.DEFINITION
        changed = dataclasses.replace(d, params=tuple((n, 15.0 if n == "rsi_below" else v) for n, v in d.params))
        self.assertNotEqual(changed.fingerprint(), d.fingerprint())
        self.assertNotEqual(dataclasses.replace(d, exit=d.exit + " ").fingerprint(), d.fingerprint())
        self.assertEqual(dataclasses.replace(d, risks="new note").fingerprint(), d.fingerprint())   # notes are free
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "lock.json")
            json.dump({k: "0" * 64 for k in R.keys()}, open(p, "w"))
            with self.assertRaises(R.RegistryError):
                R.lock(p)
            self.assertTrue(all("without a new version" in x for x in R.check(p)))

    def test_incomplete_definitions_are_refused(self):
        with self.assertRaises(ValueError):
            base.Definition(id="x", version="1", name="x", hypothesis="", source="s", kind="per_stock",
                            timeframe="daily", universe="u", required_data=(), params=(), entry="e", exit="x", stop="s")


class Causality(unittest.TestCase):
    def test_no_daily_strategy_reads_future_bars(self):
        bars = SYNTHETIC_walk(450, seed=11)
        ctx = {"market_up": {b["d"]: True for b in bars}}
        for cls in (*L.SETUPS.values(), L.RSI2Trend, L.High52Trend, L.TrendPullback, L.RVolBreakout,
                    L.VolatilityExpansion):
            s = cls()
            full_f = s.prepare(bars, ctx)
            fired = 0
            for i in range(0, len(bars) - 1, 3):
                a = s.signal_at(i, bars, full_f, ctx)
                part = bars[:i + 1]
                b = s.signal_at(i, part, s.prepare(part, ctx), ctx)
                self.assertEqual(a is None, b is None, "%s at %d" % (cls.__name__, i))
                if a:
                    fired += 1
                    self.assertAlmostEqual(a.stop_distance, b.stop_distance)
            self.assertGreaterEqual(fired, 0)


class NewStrategyRules(unittest.TestCase):
    """SYNTHETIC scenarios built to fire (and not fire) each new rule."""

    def test_volatility_expansion(self):
        rows = [(100, 103, 97, 100)] * 20 + [(100, 100.4, 99.8, 100.1), (100.2, 101.5, 100, 101.2)]
        b = bars_from(rows)
        s = L.VolatilityExpansion()
        f = s.prepare(b, {})
        self.assertIsNotNone(s.signal_at(len(b) - 1, b, f, {}))
        b2 = bars_from(rows[:-1] + [(100.2, 100.3, 99, 100.2)])
        self.assertIsNone(s.signal_at(len(b2) - 1, b2, s.prepare(b2, {}), {}))

    def test_rvol_breakout_needs_volume(self):
        rows = [(100, 101, 99, 100, 1000)] * 25 + [(100, 106, 100, 105.8, 3000)]
        b = bars_from(rows)
        s = L.RVolBreakout()
        self.assertIsNotNone(s.signal_at(25, b, s.prepare(b, {}), {}))
        quiet = bars_from(rows[:-1] + [(100, 106, 100, 105.8, 1200)])
        self.assertIsNone(s.signal_at(25, quiet, s.prepare(quiet, {}), {}))

    def test_trend_pullback_needs_the_market_up(self):
        # SYNTHETIC: a steady uptrend, a 5-day dip (RSI(14) 30.6), then a 4 % up day (RSI 47.6, above the 50-day)
        closes = [100 * 1.004 ** i for i in range(260)]
        closes += [closes[-1] * 0.98 ** k for k in range(1, 6)]
        closes += [closes[-1] * 1.04]
        bars = bars_from([(c, c * 1.005, c * 0.995, c) for c in closes])
        s = L.TrendPullback()
        f = s.prepare(bars, {})
        up = {b["d"]: True for b in bars}
        hits = [i for i in range(len(bars)) if s.signal_at(i, bars, f, {"market_up": up})]
        self.assertEqual(hits, [len(bars) - 1])
        self.assertFalse([i for i in range(len(bars)) if s.signal_at(i, bars, f, {"market_up": {}})])

    def test_rs_and_sector_momentum_select(self):
        n = 120
        idx = {D(2024, 1, 1) + dt.timedelta(days=i): 1000 + i for i in range(n)}
        charts = {"FAST": bars_from([(100 + i, 101 + i, 99 + i, 100 + i * 1.5) for i in range(n)]),
                  "SLOW": bars_from([(100, 101, 99, 100 + i * 0.01) for i in range(n)]),
                  "IND2": bars_from([(100, 101, 99, 100 + i * 0.5) for i in range(n)]),
                  "MID": bars_from([(100, 101, 99, 100 + i * 0.1) for i in range(n)])}
        d = D(2024, 1, 1) + dt.timedelta(days=100)
        ctx = {"market_up": {d: True}, "index_close": idx,
               "industry": {"FAST": "A", "SLOW": "A", "IND2": "B", "MID": "C"}}
        snap = {s: (100, b, L.RSMomentum().prepare(b, ctx)) for s, b in charts.items()}
        rs = L.RSMomentum().select(d, snap, ctx)
        self.assertEqual(rs[0].instrument, "FAST")
        self.assertNotIn("SLOW", [x.instrument for x in rs])          # did not beat the index
        snap = {s: (100, b, L.SectorMomentum().prepare(b, ctx)) for s, b in charts.items()}
        sec = L.SectorMomentum().select(d, snap, ctx)
        # industry averages over 63 sessions: A (FAST, SLOW) 0.31, B 0.27, C 0.06: the 2 best are A and B
        self.assertEqual({x.instrument for x in sec}, {"FAST", "SLOW", "IND2"})

    def _day(self, closes, vol=1000, start=100.0):
        out, prev = [], start
        for c in closes:
            out.append({"o": prev, "h": max(prev, c) + 0.05, "l": min(prev, c) - 0.05, "c": c, "v": vol})
            prev = c
        return out + [None] * (75 - len(out))

    def test_gap_and_go(self):
        day = self._day([103.2, 103.4, 103.3, 103.9, 104.2] + [104.3] * 60, start=103.0)
        got = L.GapAndGo().session_signal(day, {"prev_close": 100.0})
        self.assertIsNotNone(got)
        self.assertEqual(got[0], 3)
        self.assertIsNone(L.GapAndGo().session_signal(day, {"prev_close": 102.0}))   # gap under 2 %

    def test_vwap_reclaim(self):
        day = self._day([99, 98.5, 98, 97.8, 97.6, 97.5, 97.4, 97.6, 97.8, 98.5, 99.5, 100.5] + [100.6] * 50)
        got = L.VWAPReclaim().session_signal(day, {})
        self.assertIsNotNone(got)
        self.assertGreaterEqual(got[0], 9)
        self.assertLess(got[1], day[got[0]]["c"])                     # the stop is below the entry

    def test_intraday_mean_reversion(self):
        closes = [100.0] * 16 + [100 - 0.4 * k for k in range(1, 14)]
        got = L.IntradayMeanReversion().session_signal(self._day(closes), {})
        self.assertIsNotNone(got)
        self.assertIsNone(L.IntradayMeanReversion().session_signal(self._day([100.0] * 40), {}))


class Engine(unittest.TestCase):
    def test_stop_target_gap_time_exit_signal_and_rebalance(self):
        flat = [(100, 101, 99, 100)] * 3
        b = bars_from(flat + [(100, 101, 96, 97)])
        self.assertEqual(sim.run_daily(b, 2, base.ExitPlan(3.0), 0)["exit_why"], "stop")
        b = bars_from(flat + [(100, 101, 99.5, 100), (90, 91, 89, 90)])
        self.assertEqual(sim.run_daily(b, 2, base.ExitPlan(3.0), 0)["exit_why"], "stop (gap)")
        b = bars_from(flat + [(100, 107, 99.5, 106)])
        self.assertEqual(sim.run_daily(b, 2, base.ExitPlan(3.0, 2.0), 0)["exit_why"], "target")
        b = bars_from(flat + [(100, 107, 96, 101)])                  # both touched: the stop
        self.assertEqual(sim.run_daily(b, 2, base.ExitPlan(3.0, 2.0), 0)["exit_why"], "stop")
        b = bars_from(flat + [(100, 101, 99.5, 100.5)] * 3)
        self.assertEqual(sim.run_daily(b, 2, base.ExitPlan(3.0, None, max_bars=2), 0)["exit_why"], "time")
        b = bars_from(flat + [(100, 101, 99.5, 100.5), (100.4, 101, 100, 100.8), (101, 102, 100.5, 101)])
        t = sim.run_daily(b, 2, base.ExitPlan(3.0, exit_fn=lambda j: j == 3), 0)
        self.assertEqual((t["exit_why"], t["exit"]), ("exit signal", 100.4))
        t = sim.run_daily(b, 2, base.ExitPlan(3.0, hard_exit_index=4), 0)
        self.assertEqual((t["exit_why"], t["exit"]), ("rebalance", 100.4))
        self.assertIsNone(sim.run_daily(bars_from(flat + [(100, 101, 99.5, 100)]), 2,
                                        base.ExitPlan(3.0, max_bars=5), 0))   # unfinished: not counted

    def test_same_day_exits_are_intraday_costs(self):
        t = {"entry": 100.0, "exit": 97.0, "risk": 3.0, "entry_date": D(2026, 10, 30), "exit_date": D(2026, 10, 30)}
        sim.size_and_cost(t)
        self.assertEqual(t["segment"], "cash_intraday")
        t2 = dict(t, exit_date=D(2026, 11, 2))
        for k in ("segment", "costs", "net", "r_net", "shares", "gross"):
            t2.pop(k)
        sim.size_and_cost(t2)
        self.assertEqual(t2["segment"], "cash_delivery")
        self.assertGreater(t2["costs"], t["costs"])                  # STT both sides + DP

    def test_orb_matches_the_backtester_on_real_bars(self):
        bt = load("trader-backtest", "backtest")
        with gzip.open(fx("tm", "BAJAJ-AUTO-60d5m.json.gz"), "rt", encoding="utf-8") as fh:
            days = bt.sessions(fh.read(), "BAJAJ-AUTO", D(2026, 10, 31))
        sess = {"BAJAJ-AUTO": days}
        old, _ = bt.backtest(sess, dict(bt.DEFAULTS), "or-mid", 2.0, 3.0, True)
        new, sigs = sim.run_intraday_strategy(L.ORB15(), sess, {})
        # the same rule fires on the same days; since fix plan B3 the fill is the live runtime's (the NEXT bar's open,
        # the protection band, slippage on every exit), not the skill's signal-close entry, so R differs by design
        self.assertTrue(new)
        self.assertLessEqual({t["date"] for t in new}, {t["date"] for t in old})
        self.assertGreaterEqual(len(new), len(old) - 3)
        self.assertTrue(all(s.strategy_id == "orb_15m" and s.reason for s in sigs))


class Registry(unittest.TestCase):
    def test_lifecycle_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "status.json")
            R.set_status("trend_pullback", "RESEARCH", "defined", date="2026-11-02", status_path=p)
            with self.assertRaises(R.RegistryError):            # cannot skip to paper
                R.set_status("trend_pullback", "PAPER_APPROVED", "x", "r.md", status_path=p)
            with self.assertRaises(R.RegistryError):            # promotions need evidence
                R.set_status("trend_pullback", "BACKTESTED", "x", status_path=p)
            R.set_status("trend_pullback", "BACKTESTED", "ran", "r.md", status_path=p)
            R.set_status("trend_pullback", "REJECTED", "failed", "r.md", status_path=p)
            with self.assertRaises(R.RegistryError):            # back to research only as a new version
                R.set_status("trend_pullback", "RESEARCH", "again", version="1", status_path=p)
            self.assertEqual([h["status"] for h in R.history("trend_pullback", p)],
                             ["RESEARCH", "BACKTESTED", "REJECTED"])

    def test_the_published_record(self):
        import re
        from india_quant.research import experiments as X
        self.assertEqual(R.status("momentum_12_1"), "REJECTED")
        ids = {r["id"]: r for r in X.read()}
        for k in R.keys():
            sid = k.split("@")[0]
            self.assertIsNotNone(R.status(sid), k)
            for h in R.history(sid):
                m = re.search(r"\((E\d{5})\)", h["reason"])
                if m:                                           # a research-stage change: evidence on record
                    self.assertIn(m.group(1), ids, k)
                    self.assertTrue((R.ROOT / h["evidence"]).exists(), h["evidence"])
            if R.status(sid) in ("PAPER_APPROVED", "PAPER_ACTIVE"):
                self.assertTrue(X.find(kind="holdout", strategy=k), "%s is paper-approved without a holdout" % k)


if __name__ == "__main__":
    unittest.main()
