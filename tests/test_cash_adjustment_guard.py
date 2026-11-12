"""Regression guard: the cash workflow must never publish an unadjusted dataset because its corporate-action source
(Yahoo split events) was unavailable. Unavailable means the request failed (network down, server error, rate limit,
access refused), as opposed to an answer saying the symbol has no splits."""

import datetime as _dt
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from test_process_columnar import D, _Yahoo, _have_pyarrow, _synthetic, _write_validated


class _Down:
    """A split source that fails every request the way nse.Fetcher reports it after its retries."""

    def __init__(self, message):
        self.message, self.calls = message, 0

    def get(self, url):
        self.calls += 1
        from india_quant.data import nse
        raise nse.NSEDataError("%s for %s" % (self.message, url))


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


@unittest.skipUnless(_have_pyarrow(), "pyarrow not installed")
class SplitSourceUnavailable(unittest.TestCase):
    def setUp(self):
        from india_quant.data.store import RawStore
        self.tmp = tempfile.mkdtemp()
        self.days, by = _synthetic()
        for d, rows in by.items():
            _write_validated(self.tmp, d, rows)
        self.store = RawStore(self.tmp)
        self.cash = Path(self.tmp) / "processed" / "cash_eq_adjusted.parquet"
        self.good = _Yahoo({"SPLITCO": [(self.days[7], 2, 1)]})

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _publish_good(self):
        from india_quant.data import pipeline as P
        out = P.process_cash(self.tmp, store=self.store, fetcher=self.good)
        self.assertEqual(out["splits_confirmed"], 1)
        return _sha(self.cash)

    def _fresh_store(self):
        from india_quant.data.store import RawStore
        shutil.rmtree(Path(self.tmp) / "raw" / "yahoo", ignore_errors=True)
        return RawStore(self.tmp)

    def _assert_refused(self, message):
        """With no stored answers, a failing source must stop processing and leave the published file as it was."""
        from india_quant.data import pipeline as P
        before = self._publish_good()
        store = self._fresh_store()
        down = _Down(message)
        with self.assertRaises(Exception):
            P.process_cash(self.tmp, store=store, fetcher=down)
        self.assertGreater(down.calls, 0)
        self.assertEqual(_sha(self.cash), before, "an unadjusted cash dataset was published while the split source was %s" % message)

    def test_network_down_publishes_nothing(self):
        self._assert_refused("network error: timed out")

    def test_server_error_publishes_nothing(self):
        self._assert_refused("HTTP 503")

    def test_rate_limited_publishes_nothing(self):
        self._assert_refused("HTTP 429")

    def test_access_refused_publishes_nothing(self):
        self._assert_refused("HTTP 403")

    def test_a_failed_request_is_not_stored_as_an_answer(self):
        """A failure must not be remembered as 'no splits': the next run with a working source must adjust."""
        from india_quant.data import pipeline as P
        store = self._fresh_store()
        try:
            P.process_cash(self.tmp, store=store, fetcher=_Down("HTTP 429"))
        except Exception:
            pass
        out = P.process_cash(self.tmp, store=store, fetcher=self.good)
        self.assertEqual(out["splits_confirmed"], 1, "a rate-limited request was stored and reused as 'no splits'")

    def test_the_daily_step_always_gives_processing_a_split_source(self):
        """The daily nse step must call process_cash with a fetcher: without one nothing is adjusted by design."""
        from india_quant.data import pipeline as P
        from india_quant.live import daily
        seen = {}

        def record(root, **kw):
            seen.update(kw)
            raise RuntimeError("stop after recording")

        saved = (P.ingest, P.fetch_symbol_changes, P.build, P.process_cash)
        try:
            P.ingest = lambda *a, **k: (0, {})
            P.fetch_symbol_changes = lambda *a, **k: None
            P.build = lambda *a, **k: {}
            P.process_cash = record
            with self.assertRaises(RuntimeError):
                daily.step_nse(self.tmp, _dt.date(2025, 1, 20), [])
        finally:
            P.ingest, P.fetch_symbol_changes, P.build, P.process_cash = saved
        self.assertIsNotNone(seen.get("fetcher"))
        self.assertIsNotNone(seen.get("store"))


def _body(symbol, splits=(), timestamps=True):
    ev = {str(i): {"date": int(_dt.datetime.combine(d, _dt.time(9)).timestamp()), "numerator": n, "denominator": m}
          for i, (d, n, m) in enumerate(splits)}
    res = {"meta": {"symbol": symbol + ".NS"}, "events": {"splits": ev} if ev else {}}
    if timestamps:
        res["timestamp"] = [1, 2, 3]
    return json.dumps({"chart": {"result": [res], "error": None}}).encode()


class _Script:
    """Answers each request with the next scripted reply (the last one repeats): an int HTTP status, raised the way
    nse.Fetcher raises it; a (status, body) pair; or an exception."""

    def __init__(self, *replies):
        self.replies, self.calls = list(replies), 0

    def get(self, url):
        self.calls += 1
        r = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        if isinstance(r, Exception):
            raise r
        if isinstance(r, int):
            from india_quant.data import nse
            e = nse.NSEDataError("HTTP %d for %s" % (r, url))
            e.http_status = r
            raise e
        return r


@unittest.skipUnless(_have_pyarrow(), "pyarrow not installed")
class SplitAnswers(unittest.TestCase):
    """The answer / failure distinction at the Yahoo layer, and the cache that keeps only answers."""

    def setUp(self):
        from india_quant.data.store import RawStore
        self.tmp = tempfile.mkdtemp()
        self.store = RawStore(self.tmp)
        self.lo, self.hi = D(2016, 1, 1), D(2025, 1, 20)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ask(self, fetcher, need=None, symbol="ABC"):
        from india_quant.data import yahoo
        return yahoo.answer(self.store, fetcher, symbol, self.lo, self.hi, need_through=need or self.hi,
                            index=yahoo.stored_index(self.store))

    def stored(self):
        return self.store.latest_metas("yahoo", "splits")

    def failures(self):
        p = Path(self.tmp) / "diagnostics" / "yahoo_splits_failures.jsonl"
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []

    def test_429_and_403_are_failures_never_no_splits_and_never_cached(self):           # coverage 1, 2, 3
        from india_quant.data import yahoo
        for code, kind in ((429, "rate_limited"), (403, "refused"), (401, "refused"), (503, "unavailable"), (418, "http_error")):
            with self.assertRaises(yahoo.YahooUnresolved) as cm:
                self.ask(_Script(code))
            self.assertEqual((cm.exception.kind, cm.exception.http_status), (kind, code))
        with self.assertRaises(yahoo.YahooUnresolved) as cm:
            self.ask(_Script(OSError("timed out")))
        self.assertEqual(cm.exception.kind, "unavailable")
        self.assertEqual(self.stored(), {})                                              # nothing cached as an answer
        self.assertEqual([f["kind"] for f in self.failures()],
                         ["rate_limited", "refused", "refused", "unavailable", "http_error", "unavailable"])

    def test_malformed_or_incomplete_200_is_a_failure(self):
        from india_quant.data import yahoo
        bodies = (b"<html>busy</html>", b'{"chart": {"result": null, "error": {"code": "x"}}}',
                  b'{"chart": {"result": [{}]}}', _body("OTHER"),
                  json.dumps({"chart": {"result": [{"meta": {"symbol": "ABC.NS"}, "timestamp": [1],
                                                    "events": {"splits": {"1": {"date": 1}}}}]}}).encode())
        for body in bodies:
            with self.assertRaises(yahoo.YahooUnresolved) as cm:
                self.ask(_Script((200, body)))
            self.assertEqual(cm.exception.kind, "malformed")
        self.assertEqual(self.stored(), {})

    def test_answers_are_distinguishable(self):                                         # coverage 7
        a = self.ask(_Script((200, _body("ABC"))), symbol="ABC")
        self.assertEqual((a["kind"], a["splits"], a["from"]), ("no_splits", [], "yahoo"))
        self.assertEqual(self.ask(_Script((200, _body("NOH", timestamps=False))), symbol="NOH")["kind"], "no_coverage")
        self.assertEqual(self.ask(_Script((404, b"")), symbol="GONE")["kind"], "unknown_symbol")
        self.assertEqual(self.ask(_Script(404), symbol="GONE2")["kind"], "unknown_symbol")          # raised the way a fetcher may
        e = self.ask(_Script((200, _body("SPL", [(D(2024, 5, 2), 2, 1)]))), symbol="SPL")
        self.assertEqual((e["kind"], e["splits"]), ("splits", [(D(2024, 5, 2), 0.5)]))
        self.assertEqual(self.stored()["GONE_2016-01-01_2025-01-20.json"]["http_status"], 404)
        never = _Script(AssertionError("asked again"))
        for sym, kind in (("ABC", "no_splits"), ("NOH", "no_coverage"), ("GONE", "unknown_symbol"), ("GONE2", "unknown_symbol"),
                          ("SPL", "splits")):
            got = self.ask(never, symbol=sym)                                             # every answer is reused
            self.assertEqual((got["kind"], got["from"]), (kind, "cache"))
        self.assertEqual(never.calls, 0)
        self.assertEqual(self.failures(), [])

    def test_a_covering_answer_is_reused_and_a_short_one_is_not(self):                  # coverage 4
        from india_quant.data import yahoo
        self.ask(_Script((200, _body("ABC", [(D(2020, 1, 6), 5, 1)]))))
        never = _Script(AssertionError("asked again"))
        got = yahoo.answer(self.store, never, "ABC", self.lo, D(2025, 3, 1), need_through=D(2025, 1, 20),
                           index=yahoo.stored_index(self.store))
        self.assertEqual((never.calls, got["from"], got["splits"]), (0, "cache", [(D(2020, 1, 6), 0.2)]))
        later = _Script((200, _body("ABC", [(D(2020, 1, 6), 5, 1), (D(2025, 2, 3), 2, 1)])))
        got = yahoo.answer(self.store, later, "ABC", self.lo, D(2025, 3, 1), need_through=D(2025, 2, 4),
                           index=yahoo.stored_index(self.store))
        self.assertEqual((later.calls, got["from"], len(got["splits"])), (1, "yahoo", 2))

    def test_a_legacy_not_published_marker_without_its_http_status_is_asked_again(self):
        from india_quant.data.store import STATUS_NOT_PUBLISHED
        self.store.put("yahoo", "splits", "ABC_2016-01-01_2025-01-20.json", b"", "old", STATUS_NOT_PUBLISHED)
        s = _Script((200, _body("ABC", [(D(2022, 3, 1), 2, 1)])))
        got = self.ask(s)
        self.assertEqual((s.calls, got["kind"]), (1, "splits"))
        self.assertEqual(self.ask(_Script(AssertionError("again")))["from"], "cache")

    def test_a_cached_body_that_no_longer_validates_is_not_an_answer(self):
        self.store.put("yahoo", "splits", "ABC_2016-01-01_2025-01-20.json", b'{"chart": {"result": []}}', "old")
        s = _Script((200, _body("ABC")))
        self.assertEqual(self.ask(s)["kind"], "no_splits")
        self.assertEqual(s.calls, 1)


@unittest.skipUnless(_have_pyarrow(), "pyarrow not installed")
class RepeatedFailures(unittest.TestCase):                                              # coverage 8
    def _resolve(self, fetcher, n):
        from india_quant.data import pipeline as P
        from india_quant.data.store import RawStore
        with tempfile.TemporaryDirectory() as tmp:
            need = {"S%02d" % i: D(2025, 1, 10) for i in range(n)}
            with self.assertRaises(P.SplitSourceUnresolved) as cm:
                P.resolve_splits(RawStore(tmp), fetcher, need, D(2016, 1, 1), D(2025, 1, 20), {"_meta": {}}, tmp)
            return cm.exception.details

    def test_requests_stop_after_a_refusal_or_a_rate_limit(self):
        for code in (403, 429):
            s = _Script(code)
            d = self._resolve(s, 20)
            self.assertEqual(s.calls, 1)
            self.assertEqual(len(d["unresolved_symbols"]), 20)
            self.assertEqual(d["by_kind"].get("not_requested"), 19)
            self.assertIn(str(code), d["requests_stopped"])

    def test_requests_stop_after_three_failures_in_a_row(self):
        s = _Script(503)
        d = self._resolve(s, 10)
        self.assertEqual(s.calls, 3)
        self.assertEqual(d["by_kind"], {"unavailable": 3, "not_requested": 7})

    def test_a_success_resets_the_failure_streak(self):
        s = _Script(503, 503, (200, _body("S02")), 503, 503, (200, _body("S05")))
        d = self._resolve(s, 6)
        self.assertEqual(s.calls, 6)
        self.assertEqual(sorted(d["unresolved_symbols"]), ["S00", "S01", "S03", "S04"])

    def test_the_fetcher_retries_429_a_bounded_number_of_times_honouring_retry_after(self):
        import urllib.error
        from email.message import Message
        from india_quant.data import nse
        for header, expect in (("7", [7.0, 7.0, 7.0]), ("999", [120.0, 120.0, 120.0]), (None, [5.0, 10.0, 15.0])):
            calls, slept = [], []

            def opener(req, header=header):
                calls.append(1)
                h = Message()
                if header:
                    h["Retry-After"] = header
                raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", h, None)
            f = nse.Fetcher(pause=0, backoff=5.0, opener=opener, sleep=slept.append)
            with self.assertRaises(nse.NSEDataError) as cm:
                f.get("https://example.invalid/x")
            self.assertEqual((len(calls), cm.exception.http_status), (4, 429))          # 1 + 3 retries, then give up
            self.assertEqual(slept, expect)

    def test_the_fetcher_does_not_retry_a_refusal(self):
        import urllib.error
        from india_quant.data import nse
        calls, slept = [], []

        def opener(req):
            calls.append(1)
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)
        f = nse.Fetcher(pause=0, backoff=5.0, opener=opener, sleep=slept.append)
        with self.assertRaises(nse.NSEDataError) as cm:
            f.get("https://example.invalid/x")
        self.assertEqual((len(calls), slept, cm.exception.http_status), (1, [], 403))


@unittest.skipUnless(_have_pyarrow(), "pyarrow not installed")
class RecoveryAndProtection(unittest.TestCase):
    def setUp(self):
        from india_quant.data.store import RawStore
        self.tmp = tempfile.mkdtemp()
        self.days, by = _synthetic()
        for d, rows in by.items():
            _write_validated(self.tmp, d, rows)
        self.store = RawStore(self.tmp)
        self.cash = Path(self.tmp) / "processed" / "cash_eq_adjusted.parquet"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_later_success_recovers_from_403_and_429(self):                          # coverage 5
        from india_quant.data import pipeline as P
        good = _Yahoo({"SPLITCO": [(self.days[7], 2, 1)]})
        for code in (403, 429):
            shutil.rmtree(Path(self.tmp) / "raw" / "yahoo", ignore_errors=True)
            with self.assertRaises(P.SplitSourceUnresolved):
                P.process_cash(self.tmp, store=self.store, fetcher=_Script(code))
            out = P.process_cash(self.tmp, store=self.store, fetcher=good)
            self.assertEqual((out["splits_confirmed"], out["candidates_unconfirmed"] > 0), (1, True))
            self.assertTrue(self.cash.exists())

    def test_an_unresolved_check_in_the_daily_run_keeps_the_cash_data_and_the_watermark(self):   # coverage 6
        det = self._daily_with(403)
        self.assertEqual(det["by_kind"].get("refused"), 1)

    def test_a_generic_400_in_the_daily_run_keeps_the_cash_data_and_the_watermark(self):
        det = self._daily_with(400)
        self.assertEqual(det["by_kind"].get("bad_request"), 3)                     # three in a row, then no more requests
        self.assertIn("SPLITCO", det["unresolved_symbols"])

    def _daily_with(self, http_status):
        import test_daily_reliability as TR
        from india_quant.data import nse
        from india_quant.data import pipeline as P
        from india_quant.live import daily as DL
        P.process_cash(self.tmp, store=self.store, fetcher=_Yahoo({"SPLITCO": [(self.days[7], 2, 1)]}))
        man = Path(self.tmp) / "processed" / "manifest.json"
        man.write_text(json.dumps({"complete_through": str(self.days[-2]), "run_id": "earlier"}), encoding="utf-8")
        before = (_sha(self.cash), self.cash.stat().st_mtime_ns, man.read_text(encoding="utf-8"))
        TR.put_index(self.tmp, "NSEI_", self.days)
        TR.put_index(self.tmp, "NSEBANK_", self.days)
        shutil.rmtree(Path(self.tmp) / "raw" / "yahoo", ignore_errors=True)        # no stored answer: Yahoo must be asked
        saved = (P.ingest, P.fetch_symbol_changes, P.build, nse.Fetcher)
        try:
            P.ingest = lambda *a, **k: (0, {})
            P.fetch_symbol_changes = lambda *a, **k: None
            P.build = lambda *a, **k: {}
            nse.Fetcher = lambda *a, **k: _Script(http_status)
            code, doc = DL.daily(self.tmp, True, steps=TR.steps(nse=DL.step_nse), today=self.days[-1] + _dt.timedelta(days=1),
                                 argv=["test"])
        finally:
            P.ingest, P.fetch_symbol_changes, P.build, nse.Fetcher = saved
        self.assertEqual(code, DL.FAILED)
        self.assertEqual((_sha(self.cash), self.cash.stat().st_mtime_ns, man.read_text(encoding="utf-8")), before)
        err = [e for e in doc["errors"] if "split check unresolved" in e]
        self.assertTrue(err and err[0].startswith("required: nse"), doc["errors"])
        det = doc["steps"]["nse"]["details"]
        self.assertIn("SPLITCO", det["unresolved_symbols"])
        self.assertEqual(det["last_published_cash_date"], str(self.days[-1]))
        rec = json.loads((Path(self.tmp) / "live" / "runs.jsonl").read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual(rec["status"], "FAILED")
        self.assertIn("details", rec["records"]["nse"])
        self.assertEqual(self.store.latest_metas("yahoo", "splits"), {})          # no failure stored as an answer
        return det


@unittest.skipUnless(_have_pyarrow(), "pyarrow not installed")
class Http400(unittest.TestCase):
    """HTTP 400 is never an answer. No Yahoo 400 body on record (fixtures, stored answers, tests) reliably tells an
    invalid symbol from a bad request, so every 400 stays unresolved, whatever its body says; the body is kept in the
    diagnostics. Only a 404 establishes an unknown symbol."""

    def setUp(self):
        from india_quant.data.store import RawStore
        self.tmp = tempfile.mkdtemp()
        self.store = RawStore(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ask(self, fetcher, symbol="ABC"):
        from india_quant.data import yahoo
        return yahoo.answer(self.store, fetcher, symbol, D(2016, 1, 1), D(2025, 1, 20), need_through=D(2025, 1, 20),
                            index=yahoo.stored_index(self.store))

    def _400(self, body):
        from india_quant.data import nse
        e = nse.NSEDataError("HTTP 400 for https://query2.finance.yahoo.com/v8/finance/chart/ABC.NS")
        e.http_status, e.body = 400, body
        return e

    def failures(self):
        p = Path(self.tmp) / "diagnostics" / "yahoo_splits_failures.jsonl"
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []

    def test_a_generic_400_is_a_failure_and_never_cached(self):                        # 2, 3
        from india_quant.data import yahoo
        for reply in (400, self._400(b""), self._400(b'{"chart":{"result":null,"error":{"code":"Bad Request",'
                                                       b'"description":"Invalid input - interval=1x is not supported"}}}')):
            with self.assertRaises(yahoo.YahooUnresolved) as cm:
                self.ask(_Script(reply))
            self.assertEqual((cm.exception.kind, cm.exception.http_status), ("bad_request", 400))
        self.assertEqual(self.store.latest_metas("yahoo", "splits"), {})
        self.assertEqual([f["kind"] for f in self.failures()], ["bad_request"] * 3)
        self.assertIn("Invalid input", self.failures()[-1]["detail"])              # the body is kept for diagnostics

    def test_a_400_that_names_the_symbol_is_still_not_an_unknown_symbol(self):          # 1: no signature is trusted
        from india_quant.data import yahoo
        with self.assertRaises(yahoo.YahooUnresolved) as cm:
            self.ask(_Script(self._400(b'{"chart":{"result":null,"error":{"code":"Not Found",'
                                       b'"description":"No data found, symbol may be delisted"}}}')))
        self.assertEqual(cm.exception.kind, "bad_request")
        self.assertEqual(self.store.latest_metas("yahoo", "splits"), {})

    def test_a_stored_400_marker_is_not_trusted(self):                                  # 3: nothing cached earlier counts
        from india_quant.data.store import STATUS_NOT_PUBLISHED
        self.store.put("yahoo", "splits", "ABC_2016-01-01_2025-01-20.json", b"", "earlier", STATUS_NOT_PUBLISHED,
                       extra={"http_status": 400})
        s = _Script((200, _body("ABC")))
        self.assertEqual((self.ask(s)["kind"], s.calls), ("no_splits", 1))

    def test_a_later_success_recovers_after_a_400(self):                                # 4, 6
        from india_quant.data import yahoo
        with self.assertRaises(yahoo.YahooUnresolved):
            self.ask(_Script(400))
        got = self.ask(_Script((200, _body("ABC"))))
        self.assertEqual((got["kind"], got["from"]), ("no_splits", "yahoo"))
        again = self.ask(_Script(AssertionError("asked again")))                      # a no-split answer is cached
        self.assertEqual((again["kind"], again["from"]), ("no_splits", "cache"))

    def test_404_is_still_an_unknown_symbol_with_its_status_recorded(self):            # 5
        got = self.ask(_Script((404, b"")), symbol="GONE")
        self.assertEqual(got["kind"], "unknown_symbol")
        self.assertEqual(self.store.latest_metas("yahoo", "splits")["GONE_2016-01-01_2025-01-20.json"]["http_status"], 404)
        self.assertEqual(self.ask(_Script(AssertionError("asked again")), symbol="GONE")["from"], "cache")

    def test_the_fetcher_keeps_a_400_body_and_does_not_retry(self):
        import io
        import urllib.error
        from india_quant.data import nse
        calls = []

        def opener(req):
            calls.append(1)
            raise urllib.error.HTTPError(req.full_url, 400, "Bad Request", {}, io.BytesIO(b'{"chart":{"error":{"code":"x"}}}'))
        f = nse.Fetcher(pause=0, backoff=5.0, opener=opener, sleep=lambda s: None)
        with self.assertRaises(nse.NSEDataError) as cm:
            f.get("https://example.invalid/x")
        self.assertEqual((len(calls), cm.exception.http_status, cm.exception.body), (1, 400, b'{"chart":{"error":{"code":"x"}}}'))


if __name__ == "__main__":
    unittest.main()
