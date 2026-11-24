"""The Kotak store against NSE's bhavcopy (india_quant.broker.kotak.quality, fix plan B13), and the nightly run's
incremental windows. Synthetic data only; no network."""

import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from india_quant.broker.kotak import history as H
from india_quant.broker.kotak import nightly as N
from india_quant.broker.kotak import quality as Q

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
DAY = dt.date(2026, 11, 12)


def candles(day=DAY, n=75, base=100.0, vol=1000.0, start=(9, 15)):
    t0 = dt.datetime.combine(day, dt.time(*start), IST)
    return [{"t": t0 + dt.timedelta(minutes=5 * k), "o": base, "h": base + 1, "l": base - 1, "c": base + 0.5, "v": vol}
            for k in range(n)]


def nse(c, factor=1.0, **kw):
    r = {"open": c[0]["o"], "high": max(x["h"] for x in c), "low": min(x["l"] for x in c), "close": c[-1]["c"] + 0.3,
         "volume": sum(x["v"] for x in c) / factor, "adj_factor": factor}
    r.update(kw)
    r["volume_raw"] = r["volume"] * r["adj_factor"]
    return r


class CheckDay(unittest.TestCase):
    def test_a_clean_day_passes_and_reports_the_close_gap(self):
        c = candles()
        r = Q.check_day(c, nse(c))
        self.assertTrue(r["ok"], r)
        self.assertAlmostEqual(r["checks"]["close_gap"]["gap_pct"], (100.5 / 100.8 - 1) * 100, places=2)

    def test_a_candle_outside_the_days_range_quarantines(self):
        c = candles()
        c[10] = dict(c[10], h=130.0)
        self.assertEqual(Q.check_day(c, nse(candles()))["failed"], ["range"])

    def test_volume_over_nse_fails_and_a_small_shortfall_is_only_reported(self):
        c = candles()
        self.assertEqual(Q.check_day(c, nse(c, volume=sum(x["v"] for x in c) / 1.05))["failed"], ["volume"])
        r = Q.check_day(c, nse(c, volume=sum(x["v"] for x in c) / 0.95))      # Kotak 5 % short: block deals, closing session
        self.assertTrue(r["ok"])
        self.assertTrue(r["checks"]["volume"]["short_over_2_pct"])
        self.assertEqual(Q.check_day(c, nse(c, volume=sum(x["v"] for x in c) / 0.8))["failed"], ["volume"])

    def test_a_truncated_day_is_reported_not_quarantined(self):
        c = candles(n=72)                                                       # to 15:10, as Kotak serves since Aug 2026
        r = Q.check_day(c, nse(c, volume=sum(x["v"] for x in c) / 0.9))
        self.assertTrue(r["ok"], r)
        self.assertTrue(r["checks"]["truncated"]["value"])
        self.assertFalse(r["checks"]["volume"]["judged"])

    def test_too_few_candles_quarantines(self):
        c = candles(n=40)
        self.assertIn("candles", Q.check_day(c, nse(c))["failed"])

    def test_the_open_is_reported_never_judged(self):
        c = candles()
        r = Q.check_day(c, nse(c, open=101.0))                                 # the pre-open auction price differs
        self.assertTrue(r["ok"])
        self.assertFalse(r["checks"]["open"]["within_0_1_pct"])

    def test_adjustment_counts_adjusted_prices_and_raw_volumes(self):
        c = candles(base=20.0)                                                 # Kotak: adjusted price, raw volume
        n = nse(c, factor=0.2)                                                 # qdata: adjusted price and volume
        a = Q.adjustment({DAY: c}, {DAY: n})
        self.assertEqual(a, {"days": 1, "prices_adjusted": 1, "volumes_raw": 1})


class Store(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        rows = candles() + candles(DAY + dt.timedelta(days=1))
        H.write(self.home, "5min", "TESTCO", rows)

    def test_a_quarantined_day_never_reaches_research_and_a_passing_day_is_released(self):
        Q.save_quarantine(self.home, {"TESTCO": {DAY.isoformat(): ["range"]}})
        data, problems = H.load_days(self.home, ["TESTCO"])
        self.assertNotIn(DAY, data["TESTCO"])
        self.assertIn(DAY + dt.timedelta(days=1), data["TESTCO"])
        self.assertEqual(problems["_quarantined"], {"TESTCO": 1})
        self.assertIn(DAY, H.load_days(self.home, ["TESTCO"], quarantine=False)[0]["TESTCO"])
        orig = Q.bhavcopy
        try:
            Q.bhavcopy = lambda root, syms, a, b: {"TESTCO": {d: nse(candles(d)) for d in (DAY, DAY + dt.timedelta(days=1))}}
            r = Q.run(self.home, None, ["TESTCO"], DAY, DAY + dt.timedelta(days=1))
        finally:
            Q.bhavcopy = orig
        self.assertEqual(r["totals"]["quarantined"], 0)
        self.assertEqual(Q.load_quarantine(self.home), {})                      # re-checked and released

    def test_the_nightly_window_starts_after_the_last_stored_day(self):
        self.assertEqual(N.window(self.home, "TESTCO", "5min", DAY + dt.timedelta(days=5)),
                         (DAY + dt.timedelta(days=2), DAY + dt.timedelta(days=5)))
        self.assertIsNone(N.window(self.home, "TESTCO", "5min", DAY + dt.timedelta(days=1)))
        self.assertEqual(N.window(self.home, "NEWCO", "5min", DAY), (DAY - dt.timedelta(days=30), DAY))

    def test_the_quarantine_file_holds_no_secret_and_says_what_it_is(self):
        Q.save_quarantine(self.home, {"TESTCO": {DAY.isoformat(): ["volume"]}})
        doc = json.loads(Q.quarantine_path(self.home).read_text(encoding="utf-8"))
        self.assertIn("never used by research", doc["note"])
        self.assertEqual(doc["days"], {"TESTCO": {DAY.isoformat(): ["volume"]}})


class NightlyDay(unittest.TestCase):
    """24 Nov 2026 00:11: a nightly run caught up after midnight checked Sunday 22 Nov ("yesterday")."""

    def _root(self, through):
        import json as _j
        import tempfile as _t
        from pathlib import Path as _P
        r = _P(_t.mkdtemp())
        (r / "processed").mkdir()
        (r / "processed" / "manifest.json").write_text(_j.dumps({"complete_through": through}), encoding="utf-8")
        return r

    def test_the_newest_published_session_never_a_weekend(self):
        import datetime as _d
        from india_quant.broker.kotak.__main__ import nightly_day
        r = self._root("2026-11-23")
        self.assertEqual(nightly_day(r, _d.date(2026, 11, 24)), _d.date(2026, 11, 23))   # after midnight
        self.assertEqual(nightly_day(r, _d.date(2026, 11, 25)), _d.date(2026, 11, 23))   # 24 Nov: NSE holiday
        self.assertEqual(nightly_day(None, _d.date(2026, 11, 23)), _d.date(2026, 11, 20))  # Monday night: Friday
        self.assertEqual(nightly_day(self._root("2026-11-19"), _d.date(2026, 11, 21)), _d.date(2026, 11, 19))


if __name__ == "__main__":
    unittest.main()
