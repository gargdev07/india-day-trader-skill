"""Phase 3 research engine: holdout discipline, universe, statistics, registry, gates."""

import datetime as dt
import json
import os
import random
import shutil
import sys
import tempfile
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.research import data as D  # noqa: E402
from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import stats as S  # noqa: E402
from india_quant.strategy import registry, sim  # noqa: E402
from india_quant.strategy.base import ExitPlan  # noqa: E402

PROTOCOL = json.loads(R.PROTOCOL.read_text(encoding="utf-8"))


def sessions(start, n):
    d, out = start, []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def _read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def _write(p, text):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def trade(sig, exit_, r_net, symbol="A", r=None):
    return {"symbol": symbol, "signal_date": sig, "entry_date": sig, "exit_date": exit_, "r": r_net if r is None else r,
            "r_net": r_net, "net": r_net * 1000, "costs": 50.0, "gross": r_net * 1000 + 50, "risk": 10.0,
            "shares": 100, "exit_why": "stop"}


class TestProtocol(unittest.TestCase):
    def test_periods_do_not_overlap_and_holdout_is_last(self):
        p = D.periods(PROTOCOL)
        dev, hold = p["development"], p["holdout"]
        self.assertLess(dev[2], hold[0])                 # development bars end before the holdout starts
        self.assertLessEqual(dev[1], dev[2])
        self.assertEqual(hold[2].isoformat(), PROTOCOL["data"]["last_bar"])

    def test_lock_detects_a_change(self):
        tmp = tempfile.mkdtemp()
        try:
            p, lk = os.path.join(tmp, "p.json"), os.path.join(tmp, "lock.json")
            _write(p, json.dumps({"version": "1", "x": 1}))
            R.lock_protocol(p, lk)
            R.load_protocol(p, lk)
            _write(p, json.dumps({"version": "1", "x": 2}))
            with self.assertRaises(R.ResearchError):
                R.load_protocol(p, lk)
            with self.assertRaises(R.ResearchError):     # same version, other content
                R.lock_protocol(p, lk)
            _write(p, json.dumps({"version": "2", "x": 2}))
            R.lock_protocol(p, lk)
            R.load_protocol(p, lk)
        finally:
            shutil.rmtree(tmp)

    def test_the_repository_protocol_is_locked(self):
        R.load_protocol()

    def test_grids_name_real_parameters_and_include_the_base(self):
        for sid, grid in PROTOCOL["grids"].items():
            p = registry.get(sid).definition.p
            for k, vals in grid.items():
                self.assertIn(k, p, sid)
                self.assertIn(p[k], vals, "%s: the base value of %s must be in its grid" % (sid, k))
            vs = R.grid_variants(sid, PROTOCOL)
            self.assertEqual(vs[0], ("base", {}))
            n = 1
            for vals in grid.values():
                n *= len(vals)
            self.assertEqual(len(vs), n)


def cols(rows):
    """[(date, close, volume)] -> (dates, closes, traded values), the loader's layout."""
    return [r[0] for r in rows], [r[1] for r in rows], [r[1] * r[2] for r in rows]


class TestUniverse(unittest.TestCase):
    def test_point_in_time_and_ranked_by_traded_value(self):
        cal = sessions(dt.date(2020, 1, 1), 140)
        raw = {"BIG": cols([(d, 100.0, 10000) for d in cal]), "MID": cols([(d, 100.0, 5000) for d in cal]),
               "CHEAP": cols([(d, 20.0, 10 ** 6) for d in cal]),         # under the minimum price
               "NEW": cols([(d, 100.0, 10 ** 6) for d in cal[100:]])}    # too little history at first
        u = D.liquid_universe(raw, cal, size=2, lookback=63, min_price=50.0)
        months = sorted(u)
        early = [m for m in months if m < cal[63]]
        for m in early:
            self.assertEqual(u[m], {})                   # nobody has 63 sessions yet
        m = [m for m in months if cal[63] <= m <= cal[100]][-1]
        self.assertEqual(u[m], {"BIG": 1, "MID": 2})
        last = months[-1]
        if (cal.index(last) - 100) >= 63:
            self.assertEqual(u[last].get("NEW"), 1)

    def test_a_future_volume_spike_does_not_change_the_past(self):
        cal = sessions(dt.date(2020, 1, 1), 200)
        raw = {"A": cols([(d, 100.0, 10000) for d in cal]), "B": cols([(d, 100.0, 9000) for d in cal])}
        u1 = D.liquid_universe(raw, cal, 1, 63, 50.0)
        raw2 = {"A": raw["A"], "B": cols([(d, 100.0, 9000 if k < 150 else 10 ** 7) for k, d in enumerate(cal)])}
        u2 = D.liquid_universe(raw2, cal, 1, 63, 50.0)
        for m in u1:
            if m <= cal[150]:
                self.assertEqual(u1[m], u2[m])


def bars_from(closes, start=dt.date(2021, 1, 4), u=True):
    out = []
    for d, c in zip(sessions(start, len(closes)), closes):
        out.append({"d": d, "o": c, "h": c * 1.01, "l": c * 0.99, "c": c, "v": 1000, "u": u, "rank": 1})
    return out


class TestEngineAdditions(unittest.TestCase):
    def test_force_close_counts_a_position_the_data_cannot_finish(self):
        bars = bars_from([100.0] * 10)
        plan = ExitPlan(stop_distance=20.0)               # never stopped, no exit rule
        self.assertIsNone(sim.run_daily(bars, 2, plan))
        t = sim.run_daily(bars, 2, plan, force_close=True)
        self.assertEqual(t["exit_why"], "data ended")
        self.assertEqual(t["exit_index"], 9)

    def test_gated_strategy_only_signals_on_members(self):
        class Always:
            definition = registry.get("breakout_20d").definition

            def signal_at(self, i, bars, f, ctx):
                return "signal"
        g = R.Gated(Always())
        bars = bars_from([100.0] * 3)
        bars[1]["u"] = False
        self.assertEqual(g.signal_at(0, bars, {}, {}), "signal")
        self.assertIsNone(g.signal_at(1, bars, {}, {}))

    def test_variant_changes_params_and_version_only(self):
        base = registry.get("trend_pullback")
        v = R.variant("trend_pullback", {"rsi_level": 35.0})
        self.assertEqual(v.definition.p["rsi_level"], 35.0)
        self.assertEqual(base.definition.p["rsi_level"], 40.0)          # the registered one is untouched
        self.assertNotEqual(v.definition.version, base.definition.version)
        self.assertEqual(registry.get("trend_pullback").definition.p["rsi_level"], 40.0)
        with self.assertRaises(R.ResearchError):
            R.variant("trend_pullback", {"no_such": 1})


class TestStats(unittest.TestCase):
    def test_summary(self):
        d = dt.date(2022, 1, 3)
        t = [trade(d, d, 2.0), trade(d, d + dt.timedelta(days=1), -1.0), trade(d, d + dt.timedelta(days=2), -1.0)]
        s = S.summary(t)
        self.assertEqual(s["trades"], 3)
        self.assertAlmostEqual(s["avg_r_net"], 0.0)
        self.assertAlmostEqual(s["profit_factor"], 1.0)
        self.assertAlmostEqual(s["max_drawdown_r"], 2.0)
        self.assertAlmostEqual(s["win_rate"], 0.3333, places=3)

    def test_recost(self):
        t = trade(dt.date(2022, 1, 3), dt.date(2022, 1, 5), 1.0)    # gross 1050, costs 50, risk 1000
        r = S.recost([t], 2.0)[0]
        self.assertAlmostEqual(r["costs"], 100.0)
        self.assertAlmostEqual(r["r_net"], 0.95)
        self.assertEqual(t["costs"], 50.0)                 # the original is not changed

    def test_bootstrap_is_deterministic_and_brackets_the_mean(self):
        rng = random.Random(1)
        start = dt.date(2018, 1, 1)
        tr = [trade(start, start + dt.timedelta(days=rng.randrange(1500)), rng.gauss(0.1, 1.0)) for _ in range(800)]
        a = S.block_bootstrap(tr, 1000, 7)
        b = S.block_bootstrap(tr, 1000, 7)
        self.assertEqual(a, b)
        self.assertLess(a["lower"], a["mean"])
        self.assertGreater(a["upper"], a["mean"])
        self.assertGreater(a["blocks"], 40)

    def test_bootstrap_sees_a_clear_edge_and_no_edge(self):
        start = dt.date(2018, 1, 1)
        rng = random.Random(2)
        good = [trade(start, start + dt.timedelta(days=k), 0.5 + rng.gauss(0, 0.3)) for k in range(0, 1500, 3)]
        bad = [trade(start, start + dt.timedelta(days=k), -0.2 + rng.gauss(0, 0.3)) for k in range(0, 1500, 3)]
        self.assertGreater(S.block_bootstrap(good, 1000)["lower"], 0)
        self.assertGreater(S.block_bootstrap(bad, 1000)["p_le_0"], 0.95)

    def test_pbo_noise_is_overfit_and_a_real_edge_is_not(self):
        start, end = dt.date(2017, 1, 1), dt.date(2024, 12, 31)
        days = (end - start).days

        def make(mu, seed):
            rng = random.Random(seed)
            return [trade(start + dt.timedelta(days=k), start + dt.timedelta(days=k), rng.gauss(mu, 1.0))
                    for k in range(0, days, 4)]
        noise = {"v%d" % k: make(0.0, k) for k in range(8)}
        p_noise = S.pbo_cscv(noise, start, end, 10)
        self.assertEqual(p_noise["splits"], 252)
        self.assertGreater(p_noise["pbo"], 0.3)
        edge = dict(noise, star=make(0.4, 99))
        self.assertLess(S.pbo_cscv(edge, start, end, 10)["pbo"], 0.1)


class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "x.jsonl")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_chain_and_tampering(self):
        X.append("development", "a@1", {"verdict": "FAIL"}, self.path, git=("abc", False))
        X.append("development", "b@1", {"verdict": "PASS"}, self.path, git=("abc", False))
        self.assertEqual(X.verify(self.path), [])
        self.assertEqual([r["id"] for r in X.read(self.path)], ["E00001", "E00002"])
        lines = open(self.path, encoding="utf-8").read().splitlines()
        open(self.path, "w", encoding="utf-8").write(lines[0].replace("FAIL", "PASS") + "\n" + lines[1] + "\n")
        self.assertTrue(X.verify(self.path))
        with self.assertRaises(X.RegistryError):
            X.append("development", "c@1", {}, self.path, git=("abc", False))

    def test_deleting_a_record_is_detected(self):
        for k in range(3):
            X.append("development", "s%d@1" % k, {}, self.path, git=("abc", False))
        lines = open(self.path, encoding="utf-8").read().splitlines()
        open(self.path, "w", encoding="utf-8").write("\n".join([lines[0], lines[2]]) + "\n")
        self.assertTrue(X.verify(self.path))


class TestStageGuards(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.exp = os.path.join(self.tmp, "x.jsonl")
        self.status = os.path.join(self.tmp, "status.json")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def _status(self, *chain):
        for st in chain:
            registry.set_status("trend_pullback", st, "test", "test.md", status_path=self.status)

    def test_development_runs_once_from_research(self):
        self._status("RESEARCH", "BACKTESTED")
        with self.assertRaises(R.ResearchError):
            R.development("trend_pullback", self.tmp, exp_path=self.exp, status_path=self.status)

    def test_validation_needs_backtested(self):
        self._status("RESEARCH")
        with self.assertRaises(R.ResearchError):
            R.validation("trend_pullback", self.tmp, exp_path=self.exp, status_path=self.status)

    def test_holdout_needs_validation(self):
        self._status("RESEARCH", "BACKTESTED")
        with self.assertRaises(R.ResearchError):
            R.holdout("trend_pullback", self.tmp, exp_path=self.exp, status_path=self.status, git=("abc", False))
        self.assertEqual(X.read(self.exp), [])            # nothing was opened

    def test_holdout_needs_a_committed_tree(self):
        self._status("RESEARCH", "BACKTESTED", "VALIDATION")
        with self.assertRaises(R.ResearchError):
            R.holdout("trend_pullback", self.tmp, exp_path=self.exp, status_path=self.status, git=("abc", True))
        self.assertEqual(X.read(self.exp), [])

    def _record_validation(self, engine_version):
        s = registry.get("trend_pullback")
        _, psha = R.load_protocol()
        X.append("validation", s.definition.key(), {
            "verdict": "PASS", "engine_version": engine_version, "protocol_sha256": psha,
            "fingerprint": s.definition.fingerprint(),
        }, path=self.exp, git=("abc", False))

    def test_holdout_rejects_superseded_validation(self):
        self._status("RESEARCH", "BACKTESTED", "VALIDATION")
        self._record_validation(R.sim.ENGINE_VERSION - 1)
        with self.assertRaisesRegex(R.ResearchError, "current engine"):
            R.holdout("trend_pullback", self.tmp, exp_path=self.exp, status_path=self.status, git=("abc", False))
        self.assertEqual([r["kind"] for r in X.read(self.exp)], ["validation"])

    def test_holdout_is_opened_once_even_if_the_run_fails(self):
        self._status("RESEARCH", "BACKTESTED", "VALIDATION")
        self._record_validation(R.sim.ENGINE_VERSION)
        with self.assertRaises(Exception):                # no data in the temp root: the run itself fails
            R.holdout("trend_pullback", self.tmp, exp_path=self.exp, status_path=self.status, git=("abc", False))
        self.assertEqual([r["kind"] for r in X.read(self.exp)], ["validation", "holdout_opened"])
        with self.assertRaises(R.ResearchError) as e:
            R.holdout("trend_pullback", self.tmp, exp_path=self.exp, status_path=self.status, git=("abc", False))
        self.assertIn("already used its holdout", str(e.exception))


class TestRunFilters(unittest.TestCase):
    def test_signals_outside_the_period_and_suspect_windows_are_dropped(self):
        class Every10:
            definition = registry.get("breakout_20d").definition

            def prepare(self, bars, ctx):
                return {}

            def signal_at(self, i, bars, f, ctx):
                return types.SimpleNamespace(reason="x") if i % 10 == 5 else None

            def exit_plan(self, i, bars, f, ctx):
                return ExitPlan(stop_distance=5.0, max_bars=2)

        closes = [100.0 + (k % 3) for k in range(400)]
        bars = bars_from(closes, dt.date(2020, 2, 3))     # starts before the period: warm-up only
        bars[205]["rank"] = 150                           # a signal bar (i % 10 == 5)
        ds = D.Dataset("development", {"A": bars}, [], {}, [b["d"] for b in bars], {}, set())
        lo, hi, _ = D.periods(PROTOCOL)["development"]
        tr = R.run(Every10(), ds, PROTOCOL)
        self.assertTrue(tr)
        self.assertTrue(all(lo <= t["signal_date"] <= hi for t in tr))
        self.assertTrue(any(t["half"] == "next100" for t in tr))
        bad_day = bars[300]["d"]
        ds2 = D.Dataset("development", {"A": bars}, [], {}, [b["d"] for b in bars], {"A": {bad_day}}, set())
        tr2 = R.run(Every10(), ds2, PROTOCOL)
        self.assertLess(len(tr2), len(tr))
        kept = R.run(Every10(), ds2, PROTOCOL, keep_suspect=True)     # measured, never silently dropped
        self.assertEqual(len(kept), len(tr))
        self.assertEqual(sum(1 for t in kept if t.get("suspect")), len(tr) - len(tr2))
        for t in tr2:                                      # no kept trade's window touches the bad day
            si = t["entry_index"] - 1
            self.assertFalse(bars[max(0, si - 63)]["d"] <= bad_day <= bars[t["exit_index"]]["d"])


class TestLoader(unittest.TestCase):
    """End to end on a tiny NSE-shaped dataset: the development load holds no holdout bar."""

    def setUp(self):
        import pyarrow as pa
        import pyarrow.parquet as pq
        from india_quant.data.store import RawStore
        self.root = tempfile.mkdtemp()
        cal = sessions(dt.date(2019, 1, 1), 2050)              # runs past the holdout end
        cal = [d for d in cal if d <= dt.date(2026, 10, 30)]
        rows = []
        for sym, vol in (("AAA", 50000), ("BBB", 20000), ("GONE", 90000)):
            for k, d in enumerate(cal):
                if sym == "GONE" and d > dt.date(2023, 3, 1):
                    break                                       # delisted
                c = 100.0 + (k % 7)
                rows.append({"date": d, "symbol": sym, "open": c, "high": c + 1, "low": c - 1, "close": c,
                             "close_raw": c, "volume": vol, "suspect_jump": sym == "BBB" and k == 500})
        os.makedirs(os.path.join(self.root, "processed"))
        pq.write_table(pa.Table.from_pylist(rows), os.path.join(self.root, "processed", "cash_eq_adjusted.parquet"))
        # GONE leaves EQ for BE (exit-only days), including days inside the holdout, which development must never see
        be = [{"date": d, "symbol": "GONE", "series": "BE", "open": 90.0, "high": 91.0, "low": 89.0, "close": 90.0,
               "volume": 1000, "suspect_jump": False} for d in cal if dt.date(2023, 3, 1) < d <= dt.date(2023, 4, 28)
              or dt.date(2026, 1, 1) <= d <= dt.date(2026, 1, 9)]
        pq.write_table(pa.Table.from_pylist(be), os.path.join(self.root, "processed", "cash_exit_series_adjusted.parquet"))
        st = RawStore(self.root)
        ts = [int(dt.datetime(d.year, d.month, d.day, 4, tzinfo=dt.timezone.utc).timestamp()) for d in cal]
        st.put("yahoo", "index", "NSEI_test.json", json.dumps({"chart": {"result": [
            {"timestamp": ts, "indicators": {"quote": [{"close": [20000.0 + k for k in range(len(ts))]}]}}]}}).encode(),
            "test")
        st.put("nse", "reference", "ind_nifty500list_test.csv", b"Company Name,Industry,Symbol\nA,Banks,AAA\n", "test")

    def tearDown(self):
        D.load.__defaults__[0].clear()
        shutil.rmtree(self.root)

    def test_development_never_contains_a_holdout_bar(self):
        proto = dict(PROTOCOL, universe=dict(PROTOCOL["universe"], size=2))
        ds = D.load(self.root, proto, "development")
        dev_end = D.periods(proto)["development"][2]
        self.assertTrue(ds.bars)
        for bl in ds.bars.values():
            self.assertLessEqual(bl[-1]["d"], dev_end)
        self.assertLessEqual(ds.calendar[-1], dev_end)
        self.assertLessEqual(max(ds.context["market_up"]), dev_end)
        self.assertEqual(ds.force_end, {"GONE"})              # its data stops early
        self.assertIn("BBB", ds.suspect)
        self.assertEqual(ds.context["industry"], {"AAA": "Banks"})
        hold = D.load(self.root, proto, "holdout")
        self.assertGreater(max(bl[-1]["d"] for bl in hold.bars.values()), dev_end)
        # the two biggest by traded value are members; membership is per month
        m = [b for b in ds.bars["GONE"] if b["u"]]
        self.assertTrue(m and all(b["rank"] in (1, 2) for b in m))
        # once GONE stops trading it leaves the universe and BBB takes its place
        self.assertTrue(any(b["u"] for b in ds.bars["BBB"] if b["d"] > dt.date(2023, 4, 30)))
        self.assertFalse(any(b["u"] for b in ds.bars["BBB"] if b["d"] < dt.date(2023, 3, 1)))


class TestDataRevision(TestLoader):
    """A revision re-runs a rejected strategy on corrected data, recorded apart, and never moves its status."""

    def test_a_revision_records_apart_and_moves_no_status(self):
        from unittest import mock
        exp = os.path.join(self.root, "x.jsonl")
        status = os.path.join(self.root, "status.json")
        for st in ("RESEARCH", "BACKTESTED", "REJECTED"):
            registry.set_status("trend_pullback", st, "test", "t.md", status_path=status)
        before = registry.history("trend_pullback", status)
        with mock.patch.object(R, "write_report", return_value="r.md"), \
                mock.patch.object(X, "git_state", return_value=("abc", False)):
            with self.assertRaises(R.ResearchError):            # the ordinary stage still refuses
                R.development("trend_pullback", self.root, exp_path=exp, status_path=status)
            rec, _ = R.development("trend_pullback", self.root, exp_path=exp, status_path=status, revision=True)
            self.assertEqual(rec["kind"], "revision_development")
            vrec, _ = R.validation("trend_pullback", self.root, exp_path=exp, status_path=status, revision=True)
            self.assertEqual(vrec["kind"], "revision_validation")
        self.assertEqual(registry.history("trend_pullback", status), before)
        self.assertEqual(X.verify(exp), [])

    def test_revise_runs_once_per_dataset(self):
        from unittest import mock
        exp = os.path.join(self.root, "x.jsonl")
        status = os.path.join(self.root, "status.json")
        with mock.patch.object(R, "write_report", return_value="r.md"), \
                mock.patch.object(X, "git_state", return_value=("abc", False)):
            X.append("development", "trend_pullback@1", {"verdict": "FAIL", "metrics": {"trades": 5, "avg_r_net": -0.1}},
                     exp, git=("abc", False))
            rows = R.revise(self.root, log=lambda *_: None, exp_path=exp, status_path=status)
            self.assertEqual([r["strategy"] for r in rows], ["trend_pullback@1"])
            self.assertEqual(R.revise(self.root, log=lambda *_: None, exp_path=exp, status_path=status), [])

    def test_development_never_contains_a_holdout_bar(self):
        pass                                                     # inherited: covered once, in TestLoader


if __name__ == "__main__":
    unittest.main()
