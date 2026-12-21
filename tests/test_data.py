"""india_quant.data: raw store, NSE parsers (both formats), quality checks, corporate actions,
pipeline. Fixtures in tests/fx/nse are real NSE bhavcopies for 2024-07-05 (the one day NSE
published in both formats), trimmed to a few symbols. Tests marked SYNTHETIC use made-up rows."""

import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant.data import nse, pipeline, quality, yahoo  # noqa: E402
from india_quant.data.store import RawStore, StoreError, STATUS_NOT_PUBLISHED  # noqa: E402

FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx", "nse")
D = dt.date


def fx(name):
    with open(os.path.join(FX, name), "rb") as fh:
        return fh.read()


class Store(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.s = RawStore(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_put_read_and_hash(self):
        m = self.s.put("nse", "cm", "2024-07-05.csv.zip", b"abc", "https://x")
        self.assertEqual(m["sha256"], "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(self.s.read("nse", "cm", "2024-07-05.csv.zip"), b"abc")

    def test_never_overwrites_and_keeps_versions(self):
        self.s.put("nse", "cm", "k", b"one", "u")
        self.assertEqual(self.s.put("nse", "cm", "k", b"one", "u")["version"], 1)   # same bytes: no-op
        m2 = self.s.put("nse", "cm", "k", b"two", "u")
        self.assertEqual((m2["version"], m2["file"]), (2, "k.v2"))
        self.assertEqual(self.s.read("nse", "cm", "k"), b"two")
        self.assertTrue(os.path.exists(os.path.join(self.tmp.name, "raw", "nse", "cm", "k")))

    def test_tampering_is_detected(self):
        self.s.put("nse", "cm", "k", b"one", "u")
        with open(os.path.join(self.tmp.name, "raw", "nse", "cm", "k"), "wb") as fh:
            fh.write(b"edited")
        with self.assertRaises(StoreError):
            self.s.read("nse", "cm", "k")

    def test_not_published_markers(self):
        m = self.s.put("nse", "fo", "2026-01-15.csv.zip", b"", "u", STATUS_NOT_PUBLISHED)
        self.assertEqual((m["status"], m["file"]), ("not_published", None))
        self.assertIsNone(self.s.read("nse", "fo", "2026-01-15.csv.zip"))


class Urls(unittest.TestCase):
    def test_format_switch(self):
        self.assertEqual(nse.url_for("cm", D(2024, 7, 8))[0], "udiff")
        fmt, u = nse.url_for("fo", D(2024, 7, 5))
        self.assertEqual((fmt, u), ("legacy", nse.BASE + "content/historical/DERIVATIVES/2024/JUL/fo05JUL2024bhav.csv.zip"))
        self.assertTrue(nse.url_for("cm", D(2026, 10, 30))[1].endswith("BhavCopy_NSE_CM_0_0_0_20261030_F_0000.csv.zip"))


class Parsers(unittest.TestCase):
    def test_both_cash_formats_agree_on_the_overlap_day(self):
        fu, u = nse.parse_cm(fx("cm_u_20240705.zip"))
        fl, l = nse.parse_cm(fx("cm_l_20240705.zip"))
        self.assertEqual((fu, fl), ("udiff", "legacy"))
        key = lambda r: (r["symbol"], r["series"])
        U, L = {key(r): r for r in u}, {key(r): r for r in l}
        self.assertEqual(set(U), set(L))
        for k in U:
            for f in ("open", "high", "low", "close", "prev_close", "volume", "trades", "isin", "last"):
                self.assertEqual(U[k][f], L[k][f], (k, f))
            self.assertAlmostEqual(U[k]["turnover"], L[k]["turnover"], delta=0.01)

    def test_both_fo_formats_agree_except_lot(self):
        _, u = nse.parse_fo(fx("fo_u_20240705.zip"))
        _, l = nse.parse_fo(fx("fo_l_20240705.zip"))
        k = lambda r: (r["instrument"], r["symbol"], r["expiry"], r["strike"], r["option_type"])
        U, L = {k(r): r for r in u}, {k(r): r for r in l}
        self.assertEqual(set(U), set(L))
        for key in U:
            for f in ("close", "settle", "contracts", "oi", "oi_change"):
                self.assertEqual(U[key][f], L[key][f], (key, f))
            self.assertAlmostEqual(U[key]["value"], L[key]["value"], delta=0.02 * max(1, U[key]["value"]))
            self.assertEqual(U[key]["lot_source"], "exchange")
            self.assertEqual((L[key]["lot"], L[key]["lot_source"]), (None, "unavailable"))
        fin = [r for r in u if r["symbol"] == "FINNIFTY"]
        self.assertEqual({r["lot"] for r in fin}, {25})   # the exchange's lot, per contract

    def test_estimating_legacy_lots_would_be_inexact(self):
        # why legacy lots stay None: value / (contracts x close) is close but not exact
        _, u = nse.parse_fo(fx("fo_u_20240705.zip"))
        _, l = nse.parse_fo(fx("fo_l_20240705.zip"))
        k = lambda r: (r["instrument"], r["symbol"], r["expiry"], r["strike"], r["option_type"])
        U = {k(r): r for r in u}
        fut = [r for r in l if r["instrument"].startswith("FUT") and r["contracts"]]
        errs = [abs(r["value"] / (r["contracts"] * r["close"]) - U[k(r)]["lot"]) / U[k(r)]["lot"] for r in fut]
        self.assertTrue(errs and max(errs) < 0.02)
        self.assertTrue(any(e > 0.001 for e in errs))

    def test_legacy_date_formats(self):
        import datetime as _d
        for x in ("2020-07-13", "13-JUL-2020", "13-Jul-2020", "13-July-2020", "13-Jul-20"):
            self.assertEqual(nse._date(x), _d.date(2020, 7, 13), x)
        with self.assertRaises(nse.NSEDataError):
            nse._date("2020/07/13")

    def test_legacy_date_formats(self):
        import datetime as _d
        for x in ("2020-07-13", "13-JUL-2020", "13-Jul-2020", "13-July-2020", "13-Jul-20"):
            self.assertEqual(nse._date(x), _d.date(2020, 7, 13), x)
        with self.assertRaises(nse.NSEDataError):
            nse._date("2020/07/13")

    def test_instrument_names_are_normalised(self):
        _, u = nse.parse_fo(fx("fo_u_20240705.zip"))
        self.assertTrue({r["instrument"] for r in u} <= {"FUTIDX", "FUTSTK", "OPTIDX"})
        opt = [r for r in u if r["instrument"] == "OPTIDX"]
        self.assertTrue(opt and all(r["option_type"] in ("CE", "PE") and r["strike"] for r in opt))


class Fetching(unittest.TestCase):
    def _fetcher(self, answers):
        calls = []

        def opener(req):
            calls.append(req.full_url)
            a = answers.pop(0)
            if isinstance(a, int):
                raise urllib.error.HTTPError(req.full_url, a, "x", {}, None)
            return _Resp(a)
        return nse.Fetcher(pause=0, backoff=0, opener=opener, sleep=lambda s: None), calls

    def test_retries_on_429_then_succeeds(self):
        f, calls = self._fetcher([429, 503, b"zipbytes"])
        self.assertEqual(f.get("https://example.invalid/u"), (200, b"zipbytes"))
        self.assertEqual(len(calls), 3)

    def test_404_is_an_answer_not_an_error(self):
        f, _ = self._fetcher([404])
        self.assertEqual(f.get("https://example.invalid/u"), (404, b""))

    def test_gives_up_after_retries(self):
        f, _ = self._fetcher([500, 500, 500, 500])
        with self.assertRaises(nse.NSEDataError):
            f.get("https://example.invalid/u")

    def test_one_failing_file_does_not_stop_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = RawStore(tmp)
            f, calls = self._fetcher([500, 500, 500, 500, fx("fo_u_20240705.zip")])     # cm fails 4 times, fo works
            n, failed = pipeline.ingest(store, f, D(2024, 7, 5), D(2024, 7, 5), today=D(2026, 11, 2))
            self.assertEqual((n, list(failed)), (1, ["cm/2024-07-05"]))
            self.assertIsNone(store.meta("nse", "cm", "2024-07-05.csv.zip"))
            self.assertEqual(store.read("nse", "fo", "2024-07-05.csv.zip"), fx("fo_u_20240705.zip"))

    def test_wrong_session_is_never_persisted(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = RawStore(tmp)
            data = fx("cm_u_20240705.zip")
            f, _ = self._fetcher([data])
            with self.assertRaisesRegex(nse.NSEDataError, "expected cm 2024-07-08"):
                nse.fetch(store, f, "cm", D(2024, 7, 8))
            wrong = Path(tmp) / "BhavCopy_NSE_CM_0_0_0_20240708_F_0000.csv.zip"
            wrong.write_bytes(data)
            with self.assertRaisesRegex(nse.NSEDataError, "expected cm 2024-07-08"):
                nse.import_udiff(store, wrong)
            self.assertIsNone(store.meta("nse", "cm", "2024-07-08.csv.zip"))
            correct = wrong.with_name("BhavCopy_NSE_CM_0_0_0_20240705_F_0000.csv (1).zip")
            correct.write_bytes(data)
            self.assertEqual(nse.import_udiff(store, correct)[:2], ("cm", D(2024, 7, 5)))
            self.assertEqual(store.read("nse", "cm", "2024-07-05.csv.zip"), data)

    def test_weekends_are_asked_about_and_nse_decides(self):
        # 2025-02-01 was a Saturday and the Budget session: NSE published it. 2025-02-02 it did not.
        with tempfile.TemporaryDirectory() as tmp:
            store = RawStore(tmp)
            rewritten = io.BytesIO()
            with zipfile.ZipFile(io.BytesIO(fx("cm_u_20240705.zip"))) as original, zipfile.ZipFile(rewritten, "w") as updated:
                name = original.namelist()[0]
                updated.writestr(name, original.read(name).replace(b"2024-07-05", b"2025-02-01"))
            weekend = rewritten.getvalue()
            f, calls = self._fetcher([weekend, 404])
            n, failed = pipeline.ingest(store, f, D(2025, 2, 1), D(2025, 2, 2), segments=("cm",), today=D(2026, 11, 2))
            self.assertEqual((n, failed), (2, {}))
            self.assertEqual(len(calls), 2)
            self.assertEqual(store.read("nse", "cm", "2025-02-01.csv.zip"), weekend)
            self.assertEqual(store.meta("nse", "cm", "2025-02-02.csv.zip")["status"], "not_published")

    def test_never_fetches_today_or_later_and_rechecks_recent_absences(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = RawStore(tmp)
            f, calls = self._fetcher([404] * 12)
            n, failed = pipeline.ingest(store, f, D(2026, 10, 30), D(2026, 11, 6), today=D(2026, 11, 2))
            self.assertEqual((len(calls), n, failed), (6, 6, {}))   # Fri, Sat, Sun, both segments; not today or later
            self.assertIsNone(store.meta("nse", "cm", "2026-11-02.csv.zip"))
            m = store.meta("nse", "cm", "2026-10-30.csv.zip")
            self.assertTrue(pipeline.needs_fetch(dict(m, retrieved_at="2026-10-31T12:00:00+00:00"), D(2026, 10, 30)))
            self.assertFalse(pipeline.needs_fetch(dict(m, retrieved_at="2026-11-05T12:00:00+00:00"), D(2026, 10, 30)))


class _Resp:
    def __init__(self, data):
        self.data = data

    def read(self):
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Quality(unittest.TestCase):
    def test_real_rows_pass(self):
        _, rows = nse.parse_cm(fx("cm_u_20240705.zip"))
        quality.check_cash(rows, D(2024, 7, 5))
        self.assertTrue(all(quality.is_valid(r) for r in rows))

    def test_SYNTHETIC_exchange_close_conventions_are_not_errors(self):
        t0 = {"date": D(2024, 7, 5), "symbol": "X", "series": "T0", "open": 100, "high": 101, "low": 100,
              "close": 103, "prev_close": 100, "volume": 2}
        quality.check_cash([t0], D(2024, 7, 5))
        self.assertEqual(t0["flags"], ["t0_close_is_reference"])
        self.assertTrue(quality.is_valid(t0))
        fut = {"date": D(2024, 7, 5), "instrument": "FUTSTK", "symbol": "X", "expiry": D(2024, 7, 25), "strike": None,
               "option_type": None, "open": 100, "high": 101, "low": 100, "close": 99, "contracts": 3, "lot": 100}
        zero = dict(fut, open=0, high=0, low=0)
        quality.check_fo([fut, zero], D(2024, 7, 5))
        self.assertEqual(fut["flags"], ["close_outside_traded_range"])
        self.assertTrue(quality.is_valid(fut))
        self.assertFalse(quality.is_valid(zero))                 # traded but no prices: excluded

    def test_SYNTHETIC_bad_rows_are_flagged_not_dropped(self):
        base = {"date": D(2024, 7, 5), "symbol": "X", "series": "EQ", "open": 10, "high": 9, "low": 8, "close": 12,
                "prev_close": 10, "volume": 0}
        rows = [dict(base), dict(base), dict(base, date=D(2024, 7, 4), symbol="Y")]
        counts = quality.check_cash(rows, D(2024, 7, 5))
        self.assertEqual(len(rows), 3)
        self.assertIn("open_outside_range", rows[0]["flags"])
        self.assertIn("close_outside_range", rows[0]["flags"])
        self.assertIn("duplicate", rows[1]["flags"])
        self.assertIn("bad_date", rows[2]["flags"])
        self.assertIn("price_change_without_volume", rows[0]["flags"])
        self.assertFalse(quality.is_valid(rows[0]))
        self.assertEqual(counts["duplicate"], 1)

    def test_nse_does_not_adjust_prev_close_on_a_split_day(self):
        # real NESTLEIND 1:10 split, ex-date 2024-01-05: the reported previous close is unadjusted,
        # which is why candidates come from prices and ISINs, not from prev_close
        _, r4 = nse.parse_cm(fx("cm_l_20240104.zip"))
        _, r5 = nse.parse_cm(fx("cm_l_20240105.zip"))
        n4 = next(r for r in r4 if r["symbol"] == "NESTLEIND")
        n5 = next(r for r in r5 if r["symbol"] == "NESTLEIND")
        self.assertEqual(n5["prev_close"], n4["close"])
        self.assertNotEqual(n4["isin"], n5["isin"])

    def test_real_split_is_found_and_confirmed(self):
        rows = {}
        for name in ("cm_l_20240104.zip", "cm_l_20240105.zip"):
            for r in nse.parse_cm(fx(name))[1]:
                rows.setdefault(r["symbol"], []).append((r["date"], r["close"], r["isin"]))
        cands = quality.split_candidates(rows)
        self.assertEqual([(c["symbol"], c["isin_changed"]) for c in cands], [("NESTLEIND", True)])
        y = yahoo.parse(fx("yahoo_splits_NESTLEIND.json"))
        self.assertEqual(y, [(D(2024, 1, 5), 0.1)])
        events, unconfirmed = quality.confirm(cands, {"NESTLEIND": y})
        self.assertEqual((len(events), len(unconfirmed)), (1, 0))
        self.assertEqual((events[0]["factor"], events[0]["kind"]), (0.1, "split_bonus"))
        f = quality.adjustment_factors(rows["NESTLEIND"], events)
        self.assertAlmostEqual(rows["NESTLEIND"][0][1] * f[D(2024, 1, 4)], 2711.64, places=2)

    def test_without_a_second_source_nothing_is_adjusted(self):
        rows = {"X": [(D(2024, 1, 1), 100.0, "A"), (D(2024, 1, 2), 50.0, "A")]}
        events, unconfirmed = quality.confirm(quality.split_candidates(rows), {})
        self.assertEqual((events, len(unconfirmed)), ([], 1))

    def test_SYNTHETIC_follow_on_isin_change_belongs_to_the_event(self):
        rows = {"X": [(D(2024, 1, 1), 100.0, "A"), (D(2024, 1, 2), 20.0, "A"), (D(2024, 1, 3), 20.5, "B")]}
        events, unconfirmed = quality.confirm(quality.split_candidates(rows), {"X": [(D(2024, 1, 2), 0.2)]})
        self.assertEqual(sorted(e["kind"] for e in events), ["isin_change_after_event", "split_bonus"])
        self.assertEqual(unconfirmed, [])

    def test_SYNTHETIC_a_split_plus_bonus_is_confirmed_combined(self):
        # like BAJAJFINSV 2022-09-13: 1:5 split and 1:1 bonus on one day, about 0.104 on NSE prices
        rows = {"X": [(D(2022, 9, 12), 1700.0, "A"), (D(2022, 9, 13), 176.8, "B")]}
        events, unconfirmed = quality.confirm(quality.split_candidates(rows),
                                              {"X": [(D(2022, 9, 13), 0.2), (D(2022, 9, 13), 0.5)]})
        self.assertEqual((len(events), unconfirmed), (1, []))
        self.assertAlmostEqual(events[0]["factor"], 0.1)

    def test_SYNTHETIC_a_volatile_ex_date_is_still_confirmed(self):
        # like ADANIPOWER 2025-09-22: 1:5 split, price up 20 % that day -> ratio 0.24
        rows = {"X": [(D(2025, 9, 19), 600.0, "A"), (D(2025, 9, 22), 144.0, "B")]}
        events, _ = quality.confirm(quality.split_candidates(rows), {"X": [(D(2025, 9, 22), 0.2)]})
        self.assertEqual([e["kind"] for e in events], ["split_bonus"])

    def test_SYNTHETIC_isin_change_without_a_jump_is_information_not_suspect(self):
        rows = {"X": [(D(2022, 9, 1), 100.0, "A"), (D(2022, 9, 2), 100.5, "B")]}
        events, unconfirmed = quality.confirm(quality.split_candidates(rows), {})
        self.assertEqual(([e["kind"] for e in events], unconfirmed), (["isin_change_no_price_effect"], []))

    def test_SYNTHETIC_a_1_for_2_bonus_is_found_and_confirmed(self):
        # like OIL 2018-03-27: a 1:2 bonus, NSE close down 37 % (ratio 0.63), missed by the old 0.6 band
        rows = {"X": [(D(2018, 3, 26), 100.0, "A"), (D(2018, 3, 27), 63.0, "A")]}
        cands = quality.split_candidates(rows)
        self.assertEqual(len(cands), 1)
        events, unconfirmed = quality.confirm(cands, {"X": [(D(2018, 3, 27), 2 / 3)]})
        self.assertEqual(([e["kind"] for e in events], unconfirmed), (["split_bonus"], []))

    def test_SYNTHETIC_an_unconfirmed_large_fall_is_suspect_and_a_normal_one_is_not(self):
        rows = {"X": [(D(2020, 3, 20), 100.0, "A"), (D(2020, 3, 23), 75.0, "A"), (D(2020, 3, 24), 61.0, "A")]}
        events, unconfirmed = quality.confirm(quality.split_candidates(rows), {})
        self.assertEqual([u["date"] for u in unconfirmed], [D(2020, 3, 23)])     # -25 % yes, -18.7 % no

    def test_SYNTHETIC_a_mismatched_ratio_is_not_confirmed(self):
        rows = {"X": [(D(2024, 1, 1), 100.0, "A"), (D(2024, 1, 2), 50.0, "A")]}
        events, unconfirmed = quality.confirm(quality.split_candidates(rows), {"X": [(D(2024, 1, 2), 0.2)]})
        self.assertEqual((len(events), len(unconfirmed)), (0, 1))


class PipelineOffline(unittest.TestCase):
    def test_build_process_and_report_from_real_files(self):
        try:
            import pyarrow  # noqa: F401
        except ImportError:
            self.skipTest("pyarrow not installed")
        with tempfile.TemporaryDirectory() as tmp:
            store = RawStore(tmp)
            d = D(2024, 7, 5)
            store.put("nse", "cm", "2024-07-05.csv.zip", fx("cm_u_20240705.zip"), "fixture")
            store.put("nse", "fo", "2024-07-05.csv.zip", fx("fo_u_20240705.zip"), "fixture")
            store.put("nse", "cm", "2024-07-04.csv.zip", fx("cm_l_20240705.zip"), "fixture")   # wrong-day file
            self.assertEqual(pipeline.build_day(store, tmp, "cm", d)[0], "built")
            self.assertEqual(pipeline.build_day(store, tmp, "cm", d)[0], "cached")
            pipeline.build_day(store, tmp, "fo", d)
            st, counts = pipeline.build_day(store, tmp, "cm", D(2024, 7, 4))
            self.assertEqual(counts.get("bad_date"), 6)          # rows dated 07-05 in the 07-04 slot
            ps = pipeline.process_cash(tmp)                       # no second source: nothing adjusted
            self.assertEqual(ps["symbols"], 5)                   # EQ only, valid rows only
            self.assertEqual(ps["splits_confirmed"], 0)
            fm = pipeline.process_fo_master(tmp)
            self.assertGreater(fm["contracts"], 0)
            comp = pipeline.completeness(store, tmp, D(2024, 7, 4), D(2024, 7, 5))
            self.assertEqual(comp["cm_published"], 2)
            self.assertEqual(comp["anomalies"][0]["issue"], "not fetched")   # fo for 07-04 never fetched
            self.assertEqual(comp["weekend_sessions"], [])
            # a weekend nobody asked NSE about is an anomaly, and a published one is a session
            sat = D(2024, 7, 6)
            self.assertEqual(pipeline.completeness(store, tmp, sat, sat)["anomalies"][0]["issue"], "not fetched")
            store.put("nse", "cm", "2024-07-06.csv.zip", fx("cm_u_20240705.zip"), "fixture")
            store.put("nse", "fo", "2024-07-06.csv.zip", b"", "fixture", status="not_published")
            self.assertEqual(pipeline.completeness(store, tmp, sat, sat)["weekend_sessions"], ["2024-07-06"])
            self.assertEqual(pipeline.build(store, tmp, sat, sat, segments=("cm",))["cm"]["days"].get("built", 0) +
                             pipeline.build(store, tmp, sat, sat, segments=("cm",))["cm"]["days"].get("cached", 0), 2)
            out = pipeline.write_reports(tmp, comp, {"cm": {"days": {}, "flags": counts}}, ps)
            self.assertTrue((out / "completeness.md").exists())
            self.assertIn("bad_date", (out / "completeness.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
