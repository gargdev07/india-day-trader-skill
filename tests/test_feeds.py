"""The read-only skills on saved Indian sources: alerts, news, analyst, flows (Nov 1 2026)."""

import datetime
import os
import tempfile
import unittest

from _load import fx, load, run, run_json

alerts = load("trader-alerts", "alerts")
news = load("trader-news", "news")
facts = load("trader-analyst", "facts")
flows = load("trader-flows", "flows")
DT = datetime.datetime


class Alerts(unittest.TestCase):
    def test_market_status_in_ist(self):
        st = alerts.market_status(alerts.parse_now("2026-10-30 10:00"))
        self.assertTrue(st["open"])
        st = alerts.market_status(alerts.parse_now("2026-11-09 16:00"))  # Monday after the close
        self.assertFalse(st["open"])
        self.assertEqual(st["next_open"], "2026-11-11 09:15")  # Nov 10 is Diwali Balipratipada

    def test_quote_offline(self):
        code, text, _ = run(alerts, ["quote", "BAJAJ-AUTO", "--offline", fx("alerts")])
        self.assertEqual(code, 0)
        self.assertIn("BAJAJ-AUTO", text)
        self.assertIn("₹", text)


class News(unittest.TestCase):
    def test_short_names(self):
        self.assertEqual(news.short_name("Reliance Industries Limited"), "Reliance Industries")
        self.assertEqual(news.short_name("Mahindra & Mahindra Ltd."), "Mahindra & Mahindra")

    def test_nse_time_is_ist(self):
        self.assertEqual(news.parse_nse_time("01-Nov-2026 14:29:46"),
                         DT(2026, 11, 1, 8, 59, 46, tzinfo=datetime.timezone.utc))

    def test_announcements_match_by_company_name(self):
        with open(fx("news", "nse-announcements.xml"), "rb") as fh:
            items = news.parse_nse_announcements(fh.read(), {"QUESS": "Quess Corp Limited"})
        self.assertTrue(items)
        self.assertTrue(all(i["ticker"] == "QUESS" and i["kind"] == "filing" for i in items))

    def test_offline_check(self):
        with tempfile.TemporaryDirectory() as d:
            code, doc = run_json(news, ["--tickers", "M&M", "--offline", fx("news"), "--state",
                                        os.path.join(d, "s.json"), "--universe", os.path.join(d, "none.txt"),
                                        "--now", "2026-11-01T09:30:00Z", "--hours", "48", "--json"])
        self.assertEqual(doc["moves"][0]["ticker"], "M&M")
        heads = [i for i in doc["items"] if i["kind"] == "headline"]
        self.assertTrue(heads)
        self.assertLessEqual(len(heads), 8)
        self.assertTrue(all(i["touches"] == ["M&M"] for i in heads))


class Analyst(unittest.TestCase):
    def test_reliance_quarters(self):
        code, doc = run_json(facts, ["RELIANCE", "--offline", fx("analyst"), "--json"])
        r = doc["RELIANCE"]
        q = r["latest"]
        self.assertEqual(q["label"], "Sep 2026")
        self.assertEqual((q["sales"], q["net_profit"], q["eps"]), (330601.0, 29550.0, 18.88))
        self.assertEqual((q["sales_yoy"], q["net_profit_yoy"]), (29.8, 33.8))
        self.assertFalse(r["lender"])

    def test_a_bank_is_read_as_a_lender(self):
        code, doc = run_json(facts, ["HDFCBANK", "--offline", fx("analyst"), "--json"])
        self.assertTrue(doc["HDFCBANK"]["lender"])
        self.assertTrue(any("lender" in c for c in doc["HDFCBANK"]["changes"]))


class Flows(unittest.TestCase):
    def test_deals_merge_block_and_bulk(self):
        code, doc = run_json(flows, ["deals", "--offline", fx("flows"), "--symbols", "SWIGGY", "--json"])
        tencent = [d for d in doc["deals"] if d["client"].startswith("TENCENT")]
        self.assertEqual(len(tencent), 1)
        self.assertEqual(tencent[0]["kind"], "block+bulk")
        self.assertAlmostEqual(tencent[0]["value_cr"], 981.79, places=2)
        s = doc["by_symbol"][0]
        self.assertAlmostEqual(s["buy_cr"], s["sell_cr"], places=1)

    def test_fii_cash_and_positioning(self):
        code, doc = run_json(flows, ["fii", "--offline", fx("flows"), "--days", "3",
                                     "--now", "2026-11-01 14:00", "--json"])
        self.assertEqual(doc["fpi_cash"]["date"], "30-Oct-2026")
        self.assertEqual(doc["fpi_cash"]["net_cr"], -812.73)
        latest = doc["positioning"][0]
        self.assertEqual(latest["date"], "2026-10-30")
        self.assertEqual(latest["FII"]["idx_fut_net"], -240753)
        self.assertEqual(latest["FII"]["idx_fut_net_chg"], -2730)
        self.assertEqual(latest["FII"]["idx_fut_long_pct"], 11.1)

    def test_sast_flags_a_stale_insider_feed(self):
        code, text, _ = run(flows, ["sast", "--offline", fx("flows"), "--hours", "96",
                                    "--universe", fx("scan", "EQUITY_L.csv"), "--now", "2026-11-01 14:00"])
        self.assertIn("SAST Reg 29", text)
        self.assertIn("STALE", text)

    def test_trading_days_skip_weekends_and_holidays(self):
        days = flows.trading_days_back(datetime.date(2026, 11, 11), 3)
        self.assertEqual([d.isoformat() for d in days], ["2026-11-11", "2026-11-09", "2026-11-06"])


if __name__ == "__main__":
    unittest.main()
