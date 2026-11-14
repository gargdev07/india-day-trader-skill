"""Nifty 50 / Nifty Bank closes from NSE's F&O bhavcopy (protocol v19, india_quant.data.index_eod) and their use in the
forward period: parsing, mapping, validation, coverage, incremental builds, failure safety and signal suppression."""

import datetime as dt
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from india_quant.data import index_eod as I  # noqa: E402
from india_quant.data import pipeline as P  # noqa: E402
from india_quant.data.atomic import publish_parquet  # noqa: E402

D = dt.date


def write_fo(root, d, nifty=25000.0, bank=55000.0, fmt="udiff", rows_date=None, extra=()):
    """A validated F&O day: index futures and options of both indices with the given underlying prices
    (None leaves the column empty, as the legacy format does), plus one stock future."""
    schema = P._schema(pa, "fo")
    rd = rows_date or d
    rows = []
    for sym, und in (("NIFTY", nifty), ("BANKNIFTY", bank)):
        for inst, strike, opt in (("FUTIDX", None, None), ("OPTIDX", 1.0, "CE"), ("OPTIDX", 2.0, "PE")):
            rows.append({"date": rd, "symbol": sym, "instrument": inst, "expiry": D(2030, 1, 1), "strike": strike, "option_type": opt,
                         "close": 1.0, "contracts": 5, "underlying": und, "lot": 75, "lot_source": fmt, "flags": "", "valid": True})
    rows.append({"date": rd, "symbol": "RELIANCE", "instrument": "FUTSTK", "expiry": D(2030, 1, 1), "close": 1.0, "contracts": 5,
                 "underlying": 3000.0, "flags": "", "valid": True})
    rows += list(extra)
    t = pa.Table.from_pylist([{k: r.get(k) for k in schema.names} for r in rows], schema=schema)
    t = t.replace_schema_metadata({"source_format": fmt, "raw_sha256": "sha-%s" % d})
    out = Path(root) / "validated" / "fo" / ("%s.parquet" % d.isoformat())
    out.parent.mkdir(parents=True, exist_ok=True)
    publish_parquet(t, out)


def sessions(n, start=D(2026, 10, 1)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def published(root):
    return pq.read_table(Path(root) / "processed" / I.FILE)


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def build(self):
        return I.build(self.root, log=lambda *a: None)


class Parsing(Base):
    def test_both_series_are_parsed_with_the_right_names_and_dates(self):                 # 1, 2
        days = sessions(3)
        for k, d in enumerate(days):
            write_fo(self.root, d, nifty=25000.0 + k, bank=55000.5 + k)
        self.build()
        t = published(self.root).to_pylist()
        self.assertEqual([(r["date"], r["index"], r["symbol"], r["close"]) for r in t if r["symbol"] == "NIFTY"],
                         [(d, "NIFTY 50", "NIFTY", 25000.0 + k) for k, d in enumerate(days)])
        self.assertEqual([(r["date"], r["index"], r["close"]) for r in t if r["symbol"] == "BANKNIFTY"],
                         [(d, "NIFTY BANK", 55000.5 + k) for k, d in enumerate(days)])
        self.assertTrue(all(r["contracts"] == 3 for r in t))                            # one future + two options agreed
        self.assertEqual({r["source_file"] for r in t if r["date"] == days[0]}, {"validated/fo/%s.parquet" % days[0]})
        bars, key = I.read(self.root, "BANKNIFTY")
        self.assertEqual([b["d"] for b in bars], days)
        self.assertTrue(key.startswith("nse:index_eod.parquet:BANKNIFTY:"))
        md = pq.read_metadata(Path(self.root) / "processed" / I.FILE).metadata
        self.assertIn(b"F&O bhavcopy", md[b"source"])
        cov = I.coverage(self.root)
        self.assertEqual(cov["NIFTY 50"], {"first": str(days[0]), "last": str(days[-1]), "sessions": 3, "missing": []})

    def test_swapped_indices_are_refused(self):                                            # 2
        write_fo(self.root, sessions(1)[0], nifty=55000.0, bank=25000.0)
        with self.assertRaises(I.IndexDataError) as cm:
            self.build()
        self.assertIn("swapped", str(cm.exception))


class Validation(Base):
    def test_contracts_that_disagree_stop_the_build(self):                                 # 3
        d = sessions(1)[0]
        write_fo(self.root, d, extra=[{"date": d, "symbol": "NIFTY", "instrument": "OPTIDX", "expiry": D(2030, 2, 1), "strike": 3.0,
                                      "option_type": "CE", "close": 1.0, "contracts": 1, "underlying": 25001.0, "flags": "", "valid": True}])
        with self.assertRaises(I.IndexDataError) as cm:
            self.build()
        self.assertIn("disagree", str(cm.exception))
        self.assertFalse((Path(self.root) / "processed" / I.FILE).exists())

    def test_implausible_levels_and_jumps_stop_the_build(self):                            # 3
        for nifty, bank, word in ((0.0, 55000.0, "plausible"), (float("nan"), 55000.0, "plausible"), (25000.0, 900000.0, "plausible")):
            shutil.rmtree(self.root, ignore_errors=True)
            write_fo(self.root, sessions(1)[0], nifty=nifty, bank=bank)
            with self.assertRaises(I.IndexDataError) as cm:
                self.build()
            self.assertIn(word, str(cm.exception))
        shutil.rmtree(self.root, ignore_errors=True)
        a, b = sessions(2)
        write_fo(self.root, a, nifty=25000.0)
        write_fo(self.root, b, nifty=35000.0)                                             # +40 % in a session
        with self.assertRaises(I.IndexDataError) as cm:
            self.build()
        self.assertIn("moved", str(cm.exception))

    def test_a_mis_dated_row_stops_the_build(self):                                        # 3
        a, b = sessions(2)
        write_fo(self.root, a)
        write_fo(self.root, b, rows_date=a)                                              # the file for b holds rows dated a
        with self.assertRaises(I.IndexDataError) as cm:
            self.build()
        self.assertIn("dated", str(cm.exception))

    def test_duplicate_reports_of_the_same_price_are_one_close(self):                       # 3
        d = sessions(1)[0]
        dup = {"date": d, "symbol": "NIFTY", "instrument": "FUTIDX", "expiry": D(2030, 1, 1), "close": 1.0, "contracts": 5,
               "underlying": 25000.0, "flags": "", "valid": True}
        write_fo(self.root, d, extra=[dup, dup])
        self.build()
        t = [r for r in published(self.root).to_pylist() if r["symbol"] == "NIFTY"]
        self.assertEqual([(r["date"], r["close"], r["contracts"]) for r in t], [(d, 25000.0, 5)])


class Coverage(Base):
    def test_missing_sessions_are_listed_never_filled(self):                               # 4
        a, b, c = sessions(3)
        write_fo(self.root, a)
        write_fo(self.root, b, bank=None)                                                 # NSE gave no Bank Nifty price that day
        write_fo(self.root, c)
        self.build()
        bank = [r["date"] for r in published(self.root).to_pylist() if r["symbol"] == "BANKNIFTY"]
        self.assertEqual(bank, [a, c])
        self.assertEqual(I.coverage(self.root)["NIFTY BANK"]["missing"], [str(b)])
        self.assertEqual(I.coverage(self.root)["NIFTY 50"]["missing"], [])

    def test_legacy_days_are_before_coverage_not_missing(self):                           # 4
        old, new = D(2024, 7, 5), D(2024, 7, 8)
        write_fo(self.root, old, nifty=None, bank=None, fmt="legacy")
        write_fo(self.root, new)
        self.build()
        self.assertEqual(I.coverage(self.root)["NIFTY 50"], {"first": str(new), "last": str(new), "sessions": 1, "missing": []})

    def test_special_sessions_kept_and_holidays_not_invented(self):                       # 5
        days = [D(2026, 11, 6), D(2026, 11, 8), D(2026, 11, 9), D(2026, 11, 11)]      # 11-08 Sunday Muhurat; 11-10 a holiday
        for d in days:
            write_fo(self.root, d)
        self.build()
        got = [b["d"] for b in I.read(self.root, "NIFTY")[0]]
        self.assertEqual(got, days)
        self.assertNotIn(D(2026, 11, 10), got)
        self.assertNotIn(D(2026, 11, 7), got)


class Incremental(Base):
    def test_incremental_equals_a_full_backfill_and_reads_only_new_days(self):             # 6
        days = sessions(6)
        for k, d in enumerate(days[:4]):
            write_fo(self.root, d, nifty=25000.0 + k)
        self.build()
        for k, d in enumerate(days[4:], 4):
            write_fo(self.root, d, nifty=25000.0 + k)
        from india_quant.data import colcache
        real = colcache.table
        read = []

        def spy(*a, **k):
            t, n = real(*a, **k)
            read.append(n)
            return t, n
        with mock.patch.object(colcache, "table", spy):
            self.build()
        self.assertEqual(read, [2])                                                       # the two new days only
        inc = published(self.root).replace_schema_metadata(None)
        shutil.rmtree(Path(self.root) / "processed")
        self.build()                                                                      # backfill from nothing
        full = published(self.root).replace_schema_metadata(None)
        self.assertTrue(inc.equals(full))
        self.assertEqual(I.coverage(self.root)["NIFTY 50"]["last"], str(days[-1]))

    def test_a_failed_build_keeps_the_last_good_file(self):                                # 7
        a, b = sessions(2)
        write_fo(self.root, a)
        self.build()
        path = Path(self.root) / "processed" / I.FILE
        before = (hashlib.sha256(path.read_bytes()).hexdigest(), path.stat().st_mtime_ns)
        time.sleep(0.02)
        write_fo(self.root, b, nifty=-1.0)
        with self.assertRaises(I.IndexDataError):
            self.build()
        self.assertEqual((hashlib.sha256(path.read_bytes()).hexdigest(), path.stat().st_mtime_ns), before)
        self.assertEqual(I.coverage(self.root)["NIFTY 50"]["last"], str(a))           # an old close is not presented as new

    def test_no_file_and_no_udiff_day_publish_nothing(self):
        with self.assertRaises(I.IndexDataError):
            self.build()
        write_fo(self.root, D(2024, 7, 5), nifty=None, bank=None, fmt="legacy")
        with self.assertRaises(I.IndexDataError):
            self.build()
        self.assertFalse((Path(self.root) / "processed" / I.FILE).exists())


class ForwardUse(Base):
    """The forward period reads NSE only; a session without an index close gives no signal that needs it (9)."""

    def _forward_root(self, index_days, cash_days):
        import test_daily_reliability as TR
        rows = [{"date": d, "symbol": s, "open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0 + k, "close_raw": 100.0 + k,
                 "volume": 100000, "suspect_jump": False} for k, d in enumerate(cash_days) for s in ("AAA", "BBB")]
        (Path(self.root) / "processed").mkdir(parents=True, exist_ok=True)
        pq.write_table(pa.Table.from_pylist(rows), Path(self.root) / "processed" / "cash_eq_adjusted.parquet")
        pq.write_table(pa.Table.from_pylist([{"date": cash_days[-1], "symbol": "ZZZ", "series": "BE", "open": 1.0, "high": 1.0,
                                              "low": 1.0, "close": 1.0, "volume": 1, "suspect_jump": False}]),
                       Path(self.root) / "processed" / "cash_exit_series_adjusted.parquet")
        TR.put_nse_index(self.root, index_days)
        from india_quant.data.store import RawStore
        RawStore(self.root).put("nse", "reference", "ind_nifty500list_test.csv", b"Company Name,Industry,Symbol\nA,Banks,AAA\n", "test")

    def test_forward_market_filter_and_index_come_from_nse_and_stop_at_its_last_session(self):   # 9, 10
        from india_quant.research import runner as R
        cash = [D(2026, 11, 5), D(2026, 11, 6), D(2026, 11, 9), D(2026, 11, 11)]
        self._forward_root(cash[:-1], cash)                                              # the index lags by one session
        protocol, _ = R.load_protocol()
        with mock.patch.object(R.D, "read_index", side_effect=AssertionError("Yahoo index read in the forward period")):
            ds = R.D.load(self.root, protocol, "forward")
        self.assertEqual([b["d"] for b in ds.index], cash[:-1])
        self.assertNotIn(cash[-1], ds.context["index_close"])
        self.assertIsNone(ds.context["market_up"].get(cash[-1]))
        self.assertTrue(ds.manifest["index"].startswith("nse:index_eod.parquet:NIFTY:"))

    def test_a_strategy_needing_the_index_signals_nothing_on_a_session_without_it(self):    # 9
        from india_quant.strategy import registry
        s = registry.get("rs_momentum")
        d = D(2026, 11, 11)
        self.assertEqual(s.select(d, {"AAA": (300, [], {})}, {"market_up": {}, "index_close": {}}), [])
        from india_quant.strategy import futures_library as FL
        bars = [{"d": D(2026, 11, 9), "expiry": D(2026, 11, 26), "raw_c": 25100.0, "spot": 25000.0},
                {"d": D(2026, 11, 11), "expiry": D(2026, 11, 26), "raw_c": 25150.0, "spot": None}]
        basis = FL.annualised_basis(bars)
        self.assertIsNotNone(basis[0])
        self.assertIsNone(basis[1])                                                       # no cash close, no basis, no basis signal

    def test_the_forward_futures_spot_comes_from_nse(self):                               # 10
        from india_quant.research import data as RD
        write_fo(self.root, D(2026, 11, 9), nifty=25000.0, bank=55000.0)
        self.build()
        with mock.patch.object(RD, "read_index", side_effect=AssertionError("Yahoo")):
            bars, key = RD.read_forward_index(self.root, "BANKNIFTY")
        self.assertEqual(bars, [{"d": D(2026, 11, 9), "c": 55000.0}])
        with self.assertRaises(RD.DataError):
            RD.read_forward_index(tempfile.mkdtemp(), "NIFTY")


class Boundaries(unittest.TestCase):
    def test_the_daily_reference_step_fetches_the_nifty500_list_and_no_yahoo_index(self):   # 10
        from india_quant.live import daily as DL
        from india_quant.research import data as RD
        urls = []

        class F:
            def get(self, url):
                urls.append(url)
                return 200, b"Company Name,Industry,Symbol\nA,Banks,AAA\n"
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(RD.nse, "Fetcher", lambda *a, **k: F()):
                out = DL.step_reference(tmp, D(2026, 11, 13), [])
        self.assertEqual(urls, [RD.NIFTY500_URL])
        self.assertEqual(set(out), {"industry"})

    def test_development_and_holdout_still_read_the_yahoo_history(self):
        import inspect
        from india_quant.research import data as RD
        src = inspect.getsource(RD.load)
        self.assertIn('read_forward_index(root, "NIFTY") if period == "forward" else read_index(store)', src)

    def test_the_yahoo_split_source_is_untouched(self):                                    # 11
        import subprocess
        diff = subprocess.run(["git", "diff", "--stat", "ad27559", "--", "india_quant/data/yahoo.py", "india_quant/data/nse.py",
                               "india_quant/data/store.py"], cwd=ROOT, capture_output=True, text=True)
        if diff.returncode != 0:
            self.skipTest("git history not available")
        self.assertEqual(diff.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
