"""Daily forward run reliability (docs/DAILY_RUN_AUDIT_2026-11-11.md, F1-F9): failure injection on a temporary data root."""

import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from india_quant.data import atomic, nse, pipeline  # noqa: E402
from india_quant.data.store import RawStore  # noqa: E402
from india_quant.live import daily as DL  # noqa: E402
from india_quant.live import runtime as RT  # noqa: E402
from india_quant.research import runner as R  # noqa: E402

FX = os.path.join(ROOT, "tests", "fx", "nse")
D = dt.date
TODAY = D(2026, 11, 10)


def fx(name):
    with open(os.path.join(FX, name), "rb") as fh:
        return fh.read()


def write_dates(path, dates, extra=None):
    rows = [dict({"date": d, "symbol": "X", "series": "EQ"}, **(extra or {})) for d in dates]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows), path)


def put_index(root, prefix, dates):
    ts = [int(dt.datetime(d.year, d.month, d.day, 4, tzinfo=dt.timezone.utc).timestamp()) for d in dates]
    RawStore(root).put("yahoo", "index", "%s2015-01-01_test.json" % prefix, json.dumps({"chart": {"result": [
        {"timestamp": ts, "indicators": {"quote": [{"close": [100.0] * len(ts)}]}}]}}).encode(), "test")


def put_nse_index(root, dates, bank_dates=None):
    """processed/index_eod.parquet (protocol v19) as india_quant.data.index_eod publishes it, for the given sessions."""
    rows, cov = [], {}
    for sym, name, ds, level in (("NIFTY", "NIFTY 50", dates, 25000.0), ("BANKNIFTY", "NIFTY BANK", bank_dates or dates, 55000.0)):
        rows += [{"date": d, "index": name, "symbol": sym, "close": level, "contracts": 3, "source_file": "validated/fo/%s.parquet" % d,
                  "raw_sha256": "x"} for d in ds]
        cov[name] = {"first": str(min(ds)), "last": str(max(ds)), "sessions": len(ds), "missing": []}
    path = Path(root) / "processed" / "index_eod.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows).replace_schema_metadata({"coverage": json.dumps(cov), "source": "test"}), path)


SESSIONS = [D(2026, 11, 2), D(2026, 11, 3), D(2026, 11, 4), D(2026, 11, 5), D(2026, 11, 6), D(2026, 11, 8), D(2026, 11, 9)]


def make_root(cash=SESSIONS, futures=SESSIONS, index=SESSIONS, bank=None):
    root = tempfile.mkdtemp()
    write_dates(os.path.join(root, "processed", "cash_eq_adjusted.parquet"), cash)
    write_dates(os.path.join(root, "processed", "cash_exit_series_adjusted.parquet"), cash)
    if futures is not None:
        write_dates(os.path.join(root, "processed", "futidx.parquet"), futures)
    if index is not None:
        put_nse_index(root, index, bank)
    return root


def fake_track(last_cash="2026-11-09", last_fut="2026-11-09"):
    def track(root, ids, protocol):
        return {"cash_x@1": {"status": "REJECTED", "kind": "cross_sectional", "last_session": last_cash, "summary": {"trades": 0},
                             "integrity": {"fills": {}, "costs": {}}, "next_session_signals": [], "open_positions": []},
                "fut_x@1": {"status": "REJECTED", "kind": "futures", "last_session": last_fut, "summary": {"trades": 0},
                            "integrity": {"fills": {}, "costs": {}}, "next_session_signals": [], "open_positions": []}}
    return track


def ok_nse(settled="2026-11-09"):
    return lambda root, today, w: {"files_fetched": 2, "settled_through": settled, "fetch_failed": {}, "fetch_failed_past_days": {},
                                   "settle_problems": []}


def steps(**over):
    s = {"nse": ok_nse(), "futures": lambda root, today, w: {"futidx_rows": 7},
         "options": lambda root, today, w: {"optidx_rows": 9}, "index": lambda root, today, w: {"rows": 14},
         "reference": lambda root, today, w: {"industry": "ok"},
         "track": fake_track(), "paper": lambda root, cfg, protocol: {"strategies": [], "status": {"capital": 100000.0}}}
    s.update(over)
    return s


def boom(msg):
    def f(*a, **k):
        raise RuntimeError(msg)
    return f


def manifest(root):
    p = Path(root) / "processed" / "manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


class Downloads(unittest.TestCase):
    """F9: interrupted and invalid downloads never block a retry and are never recorded as stored."""

    def test_interrupted_between_data_and_meta_recovers_on_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = RawStore(tmp)
            real = atomic.publish_text
            with mock.patch("india_quant.data.store.publish_text", side_effect=OSError("power cut")):
                with self.assertRaises(OSError):
                    s.put("nse", "cm", "2026-11-09.csv.zip", fx("cm_u_20240705.zip"), "u")
            self.assertIsNone(s.meta("nse", "cm", "2026-11-09.csv.zip"))          # not marked stored
            self.assertTrue((Path(tmp) / "raw" / "nse" / "cm" / "2026-11-09.csv.zip").exists())   # the orphan
            self.assertIs(atomic.publish_text, real)
            m = s.put("nse", "cm", "2026-11-09.csv.zip", fx("cm_u_20240705.zip"), "u")          # same bytes: adopted
            self.assertEqual(m["status"], "ok")
            self.assertEqual(s.read("nse", "cm", "2026-11-09.csv.zip"), fx("cm_u_20240705.zip"))

    def test_orphan_with_different_bytes_is_quarantined_not_trusted(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "raw" / "nse" / "cm" / "2026-11-09.csv.zip"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"half a file")
            s = RawStore(tmp)
            s.put("nse", "cm", "2026-11-09.csv.zip", fx("cm_u_20240705.zip"), "u")
            self.assertEqual(s.read("nse", "cm", "2026-11-09.csv.zip"), fx("cm_u_20240705.zip"))
            self.assertEqual(len(list((target.parent / "quarantine").iterdir())), 1)

    def test_truncated_or_invalid_file_is_refused_and_retried(self):
        good = fx("cm_u_20240705.zip")
        session = D(2024, 7, 5)
        for bad in (good[: len(good) // 2], b"<html>rate limited</html>"):
            with tempfile.TemporaryDirectory() as tmp:
                s = RawStore(tmp)
                f = nse.Fetcher(pause=0, backoff=0, opener=lambda req, b=bad: _Resp(b), sleep=lambda x: None)
                n, failed = pipeline.ingest(s, f, session, session, segments=("cm",), today=TODAY)
                self.assertEqual((n, list(failed)), (0, ["cm/2024-07-05"]))
                self.assertIsNone(s.meta("nse", "cm", "2024-07-05.csv.zip"))
                f2 = nse.Fetcher(pause=0, backoff=0, opener=lambda req: _Resp(good), sleep=lambda x: None)
                self.assertEqual(pipeline.ingest(s, f2, session, session, segments=("cm",), today=TODAY), (1, {}))


class _Resp:
    def __init__(self, data):
        self.data = data

    def read(self):
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Atomic(unittest.TestCase):
    """F8: a crash between staging and publication leaves the last good file and no staging debris."""

    def test_crash_before_replace_keeps_the_last_good_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.parquet"
            atomic.publish_parquet(pa.table({"a": [1, 2, 3]}), p)
            with mock.patch("india_quant.data.atomic.os.replace", side_effect=OSError("killed")):
                with self.assertRaises(OSError):
                    atomic.publish_parquet(pa.table({"a": [9]}), p)
            self.assertEqual(pq.read_table(p)["a"].to_pylist(), [1, 2, 3])
            self.assertEqual([x.name for x in Path(tmp).iterdir()], ["x.parquet"])

    def test_staging_left_by_a_killed_process_is_cleaned(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".x.parquet.staging-99999").write_bytes(b"partial")
            self.assertEqual(atomic.clean_staging(tmp), 1)


class Watermark(unittest.TestCase):
    """F4: settled sessions only; a missing file is never taken for a holiday."""

    def store(self, days):
        tmp = tempfile.mkdtemp()
        s = RawStore(tmp)
        for d, cm, fo in days:
            for seg, st in (("cm", cm), ("fo", fo)):
                if st == "ok":
                    s.put("nse", seg, "%s.csv.zip" % d, fx("%s_u_20240705.zip" % seg), "u")
                elif st == "np":
                    s.put("nse", seg, "%s.csv.zip" % d, b"", "u", status="not_published")
        return s

    def test_catch_up_over_missed_sessions_and_holidays(self):
        s = self.store([("2026-11-05", "ok", "ok"), ("2026-11-06", "ok", "ok"), ("2026-11-07", "np", "np"), ("2026-11-08", "ok", "ok"),
                        ("2026-11-09", "ok", "ok"), ("2026-11-10", "np", "np")])
        self.assertEqual(pipeline.settled_through(s, D(2026, 11, 5), D(2026, 11, 10)), (D(2026, 11, 9), []))

    def test_a_half_published_or_failed_day_stops_the_watermark(self):
        s = self.store([("2026-11-05", "ok", "ok"), ("2026-11-06", "ok", None), ("2026-11-09", "ok", "ok")])
        last, problems = pipeline.settled_through(s, D(2026, 11, 5), D(2026, 11, 9))
        self.assertEqual(last, D(2026, 11, 5))
        self.assertEqual(problems[0]["date"], "2026-11-06")

    def test_calendar_distinguishes_closed_days_from_missing_reports(self):
        from india_quant import calendar
        store = self.store([("2026-11-23", "ok", "ok"), ("2026-11-25", "np", "np")])
        last, problems = pipeline.settled_through(store, D(2026, 11, 23), D(2026, 11, 25),
                                                 scheduled=calendar.primary_session)
        self.assertEqual(last, D(2026, 11, 23))
        self.assertEqual(problems[0]["date"], "2026-11-25")

    def test_today_is_fetched_when_asked(self):
        s = RawStore(tempfile.mkdtemp())
        calls = []
        f = nse.Fetcher(pause=0, backoff=0, opener=lambda req: (calls.append(req.full_url), _Resp(fx("cm_u_20240705.zip")))[1],
                        sleep=lambda x: None)
        session = D(2024, 7, 5)
        pipeline.ingest(s, f, session, session, segments=("cm",), today=session, include_today=True)
        self.assertIsNotNone(s.meta("nse", "cm", "%s.csv.zip" % session))

    def test_unpublished_today_is_not_assumed(self):
        # The raw store stamps each answer with the clock (retrieved_at) and needs_fetch judges a "not published" answer
        # by that stamp against the session date, so the store's clock is frozen at TODAY's evening (IST): the test no
        # longer depends on the machine's date.
        import types

        class Clock(dt.datetime):
            at = dt.datetime(TODAY.year, TODAY.month, TODAY.day, 21, 30, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=30)))

            @classmethod
            def now(cls, tz=None):
                return cls.at.astimezone(tz) if tz else cls.at.replace(tzinfo=None)
        frozen = types.SimpleNamespace(datetime=Clock, timezone=dt.timezone, timedelta=dt.timedelta, date=dt.date)
        s = RawStore(tempfile.mkdtemp())
        calls = []

        def opener(req):
            calls.append(req.full_url)
            raise urllib.error.HTTPError(req.full_url, 404, "x", {}, None)
        f = nse.Fetcher(pause=0, backoff=0, opener=opener, sleep=lambda x: None)
        with mock.patch("india_quant.data.store._dt", frozen):
            pipeline.ingest(s, f, TODAY, TODAY, segments=("cm", "fo"), today=TODAY, include_today=True)
            self.assertEqual(pipeline.settled_through(s, TODAY, TODAY), (None, []))                  # nothing assumed
            for seg in ("cm", "fo"):
                m = s.meta("nse", seg, "%s.csv.zip" % TODAY)
                self.assertEqual((m["status"], m["retrieved_at"][:10]), ("not_published", "2026-11-10"))
                self.assertTrue(pipeline.needs_fetch(m, TODAY))                                     # asked again next run
            asked = len(calls)
            pipeline.ingest(s, f, TODAY, TODAY, segments=("cm", "fo"), today=TODAY + dt.timedelta(days=1))   # the next run
            self.assertEqual(len(calls), asked + 2)
            self.assertEqual(pipeline.settled_through(s, TODAY, TODAY), (None, []))


class Runs(unittest.TestCase):
    """F3, F5, F6, F7 and the end-to-end behaviour of the daily command."""

    def run_daily(self, root, **st):
        return DL.daily(root, True, steps=steps(**st), today=TODAY, argv=["test"])

    def test_successful_run_reports_every_dataset_date_independently(self):
        root = make_root(futures=SESSIONS[:-1])
        code, doc = self.run_daily(root, track=fake_track(last_fut="2026-11-08"))
        self.assertEqual(doc["dates"]["cash"], "2026-11-09")
        self.assertEqual(doc["dates"]["futures"], "2026-11-08")
        self.assertEqual(doc["dates"]["nse_watermark"], "2026-11-09")
        self.assertEqual(code, DL.FAILED)                                # futures behind the watermark is a required failure
        md = (Path(root) / "live" / "reports" / "latest.md").read_text(encoding="utf-8")
        for k in ("cash", "futures", "options", "index_nifty50", "nse_watermark"):
            self.assertIn("| %s |" % k, md)

    def test_invalid_inbox_stops_daily_before_watermark_update(self):
        from unittest.mock import patch
        root = make_root()
        self.assertEqual(self.run_daily(root)[0], DL.OK)
        before = manifest(root)["complete_through"]
        with patch('india_quant.ops.reference_repair.import_inbox_locked',
                   side_effect=ValueError("Reference inbox rejected")) as intake:
            code, doc = self.run_daily(root)
        intake.assert_called_once()
        self.assertEqual(code, DL.FAILED)
        self.assertIn('Reference inbox rejected', str(doc['errors']))
        self.assertEqual(manifest(root)["complete_through"], before)

    def test_all_fresh_is_ok_and_reproducible(self):
        root = make_root()
        c1, d1 = self.run_daily(root)
        c2, d2 = self.run_daily(root)
        self.assertEqual((c1, c2), (DL.OK, DL.OK))
        self.assertEqual((d1["dates"], d1["forward"]), (d2["dates"], d2["forward"]))
        self.assertEqual(manifest(root)["complete_through"], "2026-11-09")
        runs = (Path(root) / "live" / "runs.jsonl").read_text(encoding="utf-8").splitlines()
        rec = json.loads(runs[-1])
        for k in ("run_id", "started_at", "finished_at", "duration_s", "command", "sources", "dates", "records", "warnings", "errors"):
            self.assertIn(k, rec)
        self.assertTrue((Path(root) / "live" / "logs" / ("%s.log" % rec["run_id"])).exists())

    def test_nse_failure_is_loud_and_does_not_advance_the_watermark(self):
        root = make_root()
        code, doc = self.run_daily(root, nse=boom("nsearchives unreachable"))
        self.assertEqual(code, DL.FAILED)
        self.assertIsNone(manifest(root))
        self.assertTrue(any("nsearchives unreachable" in e for e in doc["errors"]))
        self.assertTrue(list((Path(root) / "live" / "reports").glob("*FAILED*.md")))
        code, _ = self.run_daily(root)                                    # retry after the failed run
        self.assertEqual(code, DL.OK)
        self.assertEqual(manifest(root)["complete_through"], "2026-11-09")

    def test_missing_futures_file_fails_visibly(self):
        root = make_root(futures=None)
        code, doc = self.run_daily(root, futures=boom("no validated fo days"))
        self.assertEqual(code, DL.FAILED)
        self.assertIsNone(doc["dates"]["futures"])
        self.assertTrue(any("futures" in e for e in doc["errors"]))
        self.assertIsNone(manifest(root))

    def test_a_failed_reference_list_degrades_but_does_not_fail(self):
        root = make_root()
        code, doc = self.run_daily(root, reference=boom("nifty500 list HTTP 503"))
        self.assertEqual(code, DL.DEGRADED)
        self.assertTrue(any(w.startswith("optional: reference") for w in doc["warnings"]))
        self.assertEqual(manifest(root)["complete_through"], "2026-11-09")    # required data was fine

    def test_a_late_nse_index_degrades_and_each_index_is_judged_on_its_own(self):
        root = make_root(index=SESSIONS, bank=SESSIONS[:-2])
        code, doc = self.run_daily(root)
        self.assertEqual(code, DL.DEGRADED)
        self.assertTrue(any(w.startswith("degraded: index_niftybank ends 2026-11-06") for w in doc["warnings"]))
        self.assertFalse(any("index_nifty50" in w for w in doc["warnings"]))
        self.assertEqual((doc["index_status"]["NIFTY 50"]["status"], doc["index_status"]["NIFTY BANK"]["status"]), ("current", "stale"))
        self.assertEqual(manifest(root)["datasets"]["index_niftybank"], "2026-11-06")

    def test_a_missing_nse_index_fails(self):
        root = make_root(index=None)
        code, doc = self.run_daily(root)
        self.assertEqual(code, DL.FAILED)
        self.assertTrue(any(e.startswith("required: index_nifty50") for e in doc["errors"]))

    def test_a_failed_index_step_fails_and_keeps_the_watermark(self):
        root = make_root()
        code, doc = self.run_daily(root, index=boom("contracts disagree"))
        self.assertEqual(code, DL.FAILED)
        self.assertTrue(any(e.startswith("required: index") for e in doc["errors"]))
        self.assertIsNone(manifest(root))                                     # the watermark did not advance

    def test_the_daily_run_never_reads_yahoo_index_history(self):
        root = make_root()
        with mock.patch.object(R.D, "read_index", side_effect=AssertionError("Yahoo index read")):
            code, doc = self.run_daily(root)
        self.assertEqual(code, DL.OK)
        self.assertEqual(doc["dates"]["index_nifty50"], "2026-11-09")
        self.assertFalse(list((Path(root) / "raw" / "yahoo").glob("index/*")) if (Path(root) / "raw" / "yahoo").exists() else [])

    def test_stale_tracker_is_never_labelled_current(self):
        root = make_root()
        code, doc = self.run_daily(root, track=fake_track(last_cash="2026-11-06"))
        self.assertEqual(code, DL.DEGRADED)
        self.assertIn("cash_x@1", doc["stale"])
        self.assertIn("**STALE** 2026-11-06", (Path(root) / "live" / "reports" / "latest.md").read_text(encoding="utf-8"))

    def test_incomplete_nse_day_is_a_required_failure(self):
        root = make_root()
        bad = lambda r, t, w: dict(ok_nse("2026-11-05")(r, t, w), settle_problems=[{"date": "2026-11-06", "segments": {"cm": "ok", "fo": None}}])  # noqa: E731
        code, doc = self.run_daily(root, nse=bad)
        self.assertEqual(code, DL.FAILED)
        self.assertTrue(any("incomplete from 2026-11-06" in e for e in doc["errors"]))

    def test_watermark_never_moves_backwards(self):
        root = make_root()
        self.run_daily(root)
        self.run_daily(root, nse=ok_nse("2026-11-05"))
        self.assertEqual(manifest(root)["complete_through"], "2026-11-09")

    def test_a_second_run_exits_without_touching_anything(self):
        root = make_root()
        lock = RT.RunLock(Path(root) / "live" / "daily.lock")
        lock.acquire()                                                     # this live process holds it
        try:
            code, doc = self.run_daily(root)
            self.assertEqual((code, doc), (DL.LOCKED, None))
            self.assertFalse((Path(root) / "live" / "reports").exists())
            self.assertFalse((Path(root) / "live" / "runs.jsonl").exists())
        finally:
            lock.release()

    def test_a_dead_runs_lock_is_moved_aside(self):
        root = make_root()
        p = subprocess.Popen([sys.executable, "-c", "pass"])
        p.wait()
        lock_path = Path(root) / "live" / "daily.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        import platform
        lock_path.write_text(json.dumps({"pid": p.pid, "started": 1, "host": platform.node(), "at": "earlier"}), encoding="utf-8")
        code, doc = self.run_daily(root)
        self.assertEqual(code, DL.DEGRADED)                               # the stale lock is reported
        self.assertTrue(any("stale lock" in w for w in doc["warnings"]))
        self.assertFalse(lock_path.exists())
        self.assertEqual(len(list(lock_path.parent.glob("daily.lock.stale-*"))), 1)

    def test_an_unforeseen_crash_still_reports_and_releases_the_lock(self):
        root = make_root()
        code, doc = self.run_daily(root, track=boom("unexpected"))
        self.assertEqual(code, DL.FAILED)
        self.assertFalse((Path(root) / "live" / "daily.lock").exists())
        self.assertTrue((Path(root) / "live" / "reports" / "latest_status.json").exists())


class Calendar(unittest.TestCase):
    """F2: the forward calendar is NSE's own sessions; a special session missing from Yahoo is kept; none is invented."""

    def test_muhurat_session_kept_and_nothing_invented(self):
        root = tempfile.mkdtemp()
        days = [D(2026, 11, 5), D(2026, 11, 6), D(2026, 11, 8), D(2026, 11, 9)]           # 11-08: Sunday (Muhurat)
        rows = [{"date": d, "symbol": s, "open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "close_raw": 100.0,
                 "volume": 100000, "suspect_jump": False} for d in days for s in ("AAA", "BBB")]
        os.makedirs(os.path.join(root, "processed"))
        pq.write_table(pa.Table.from_pylist(rows), os.path.join(root, "processed", "cash_eq_adjusted.parquet"))
        pq.write_table(pa.Table.from_pylist([{"date": D(2026, 11, 9), "symbol": "ZZZ", "series": "BE", "open": 1.0, "high": 1.0, "low": 1.0,
                                              "close": 1.0, "volume": 1, "suspect_jump": False}]),
                       os.path.join(root, "processed", "cash_exit_series_adjusted.parquet"))
        put_nse_index(root, days)                                                       # NSE has the Muhurat session
        put_index(root, "NSEI_", [D(2026, 11, 5), D(2026, 11, 6), D(2026, 11, 9)])          # Yahoo lacks it (never read here)
        RawStore(root).put("nse", "reference", "ind_nifty500list_test.csv", b"Company Name,Industry,Symbol\nA,Banks,AAA\n", "test")
        protocol, _ = R.load_protocol()
        ds = R.D.load(root, protocol, "forward")
        self.assertEqual(ds.calendar, days)
        self.assertNotIn(D(2026, 11, 7), ds.calendar)


class NoBroker(unittest.TestCase):
    def test_no_broker_or_order_path_in_the_daily_run(self):
        import ast
        for mod in ("india_quant/live/daily.py", "india_quant/live/runtime.py", "india_quant/live/forward.py", "india_quant/data/atomic.py"):
            tree = ast.parse(open(os.path.join(ROOT, mod), encoding="utf-8").read())
            names = {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)} | \
                    {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            self.assertFalse({x for x in names if any(b in x.lower() for b in ("kite", "broker_api", "requests"))}, mod)
        from india_quant import safety
        self.assertFalse(safety.LIVE_TRADING_ENABLED)


if __name__ == "__main__":
    unittest.main()
