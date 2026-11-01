"""trader-scanner on NSE data: the universe, IST and the calendar, symbols, daily and orb scans.
Fixtures: NSE's EQUITY_L.csv (a slice) and Yahoo spark / v8 answers for Fri Oct 30 2026."""

import datetime
import json
import os
import tempfile
import unittest

from _load import fx, load, run, run_json

scan = load("trader-scanner", "scan")
DT = datetime.datetime


class Clock(unittest.TestCase):
    def test_ist_is_utc_plus_five_thirty_all_year(self):
        for month in (1, 6, 11):
            utc = DT(2026, month, 2, 3, 45)
            self.assertEqual(scan.to_ist(utc), DT(2026, month, 2, 9, 15))
            self.assertEqual(scan.ist_to_utc(DT(2026, month, 2, 9, 15)), utc)

    def test_now_without_a_zone_is_ist(self):
        self.assertEqual(scan.parse_now("2026-10-30 10:00"), DT(2026, 10, 30, 4, 30))
        self.assertEqual(scan.parse_now("2026-10-30T04:30:00Z"), DT(2026, 10, 30, 4, 30))

    def test_nse_session_and_holidays(self):
        self.assertEqual(scan.session(datetime.date(2026, 10, 30)),
                         (datetime.time(9, 15), datetime.time(15, 30)))
        for d, why in ((datetime.date(2026, 11, 10), "Diwali"), (datetime.date(2026, 1, 15), "Election"),
                       (datetime.date(2026, 11, 1), "weekend")):
            ok, reason = scan.trading_day(d)
            self.assertFalse(ok)
            self.assertIn(why.lower(), reason.lower())


class Symbols(unittest.TestCase):
    def test_yahoo_symbols_round_trip(self):
        self.assertEqual(scan.to_yahoo("RELIANCE"), "RELIANCE.NS")
        self.assertEqual(scan.to_yahoo("M&M"), "M%26M.NS")
        self.assertEqual(scan.to_yahoo("BAJAJ-AUTO"), "BAJAJ-AUTO.NS")
        self.assertEqual(scan.to_yahoo("^NSEI"), "%5ENSEI")
        for s in ("RELIANCE", "M&M", "BAJAJ-AUTO"):
            self.assertEqual(scan.from_yahoo(scan.to_yahoo(s)), s)

    def test_spark_maps_back_to_nse_symbols(self):
        with open(fx("scan", "spark-5m-2026-10-30.json"), encoding="utf-8") as fh:
            got = scan.parse_spark(fh.read())
        self.assertEqual(len(got), 10)
        self.assertIn("M&M", got)
        self.assertIn("BAJAJ-AUTO", got)


class Universe(unittest.TestCase):
    def test_eq_series_only(self):
        with open(fx("scan", "EQUITY_L.csv"), encoding="utf-8") as fh:
            text = fh.read()
        kept, counts, _ = scan.build_universe({"EQUITY_L.csv": text})
        series = [r.split(",")[2].strip() for r in text.splitlines()[1:]]
        syms = dict(kept)
        for s in ("M&M", "BAJAJ-AUTO", "RELIANCE", "3MINDIA"):
            self.assertIn(s, syms)
        self.assertEqual(syms["M&M"], "Mahindra & Mahindra Limited")
        self.assertEqual(len(kept), series.count("EQ"))
        self.assertEqual(counts.get("series BE (not EQ)"), series.count("BE"))
        self.assertEqual(counts.get("series BZ (not EQ)"), series.count("BZ"))
        self.assertGreater(series.count("BZ"), 0)

    def test_cli_writes_symbol_and_name(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "universe.txt")
            code, text, _ = run(scan, ["universe", "--offline", fx("scan"), "--out", out])
            self.assertEqual(code, 0)
            with open(out, encoding="utf-8") as fh:
                lines = fh.read().splitlines()
        self.assertIn("BAJAJ-AUTO|Bajaj Auto Limited", lines)
        self.assertIn("EQ series", text)


class Scans(unittest.TestCase):
    def test_orb_finds_tcs_and_bajaj_auto(self):
        code, doc = run_json(scan, ["orb", "--offline", fx("scan", "v8"), "--now", "2026-10-30 10:30",
                                    "--min-price", "0", "--no-write", "--json"])
        self.assertEqual(code, 0)
        hits = {h["symbol"]: h for h in doc["hits"]}
        self.assertEqual(hits["TCS"]["at"], "9:35 AM")
        b = hits["BAJAJ-AUTO"]
        self.assertEqual((b["at"], b["price"], b["or_high"], b["or_low"], b["pct_over"]),
                         ("9:45 AM", 10402.0, 10386.0, 10314.0, 0.15))

    def test_orb_before_the_range_is_one_plain_line(self):
        code, _, err = run(scan, ["orb", "--offline", fx("scan", "v8"), "--now", "2026-10-30 09:28",
                                  "--no-write"])
        self.assertEqual(code, 1)
        self.assertIn("9:15", err)

    def test_daily_closes(self):
        code, doc = run_json(scan, ["daily", "--offline", fx("scan", "spark-1d-3mo-2026-10-30.json"),
                                    "--now", "2026-11-01 10:00", "--min-volume", "0", "--no-write", "--json"])
        self.assertEqual(code, 0)
        setups = {h["symbol"]: h["setups"] for h in doc["hits"]}
        self.assertIn("breakout_20d", setups["INFY"])
        self.assertIn("bull_flag", setups["TCS"])
        self.assertEqual(doc["as_of"], "2026-10-30 close")


if __name__ == "__main__":
    unittest.main()
