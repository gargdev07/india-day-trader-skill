"""Kotak Neo historical candles (india_quant.broker.kotak.history): request shape, chunking, parsing, the store, the
token never leaking, and the research harness running every intraday strategy on stored Kotak bars. No network."""

import datetime as dt
import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path

from india_quant.broker.kotak import history as H
from india_quant.intraday import research as RS

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TOKEN = "SECRET-ACCESS-TOKEN-123"


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _day_candles(day, base=100.0, breakout=True):
    """75 five-minute candles: a flat opening range, then (optionally) a breakout at 09:35 and a drift up."""
    out = []
    for k in range(75):
        t = dt.datetime.combine(day, dt.time(9, 15), IST) + dt.timedelta(minutes=5 * k)
        if k < 3:
            o, h, l, c = base, base + 1, base - 1, base + 0.2
        elif k == 4 and breakout:
            o, h, l, c = base + 0.5, base + 1.8, base + 0.4, base + 1.6
        else:
            lvl = base + (1.6 + 0.05 * (k - 4) if breakout and k > 4 else 0.3)
            o, h, l, c = lvl, lvl + 0.3, lvl - 0.2, lvl + 0.1
        out.append([t.strftime("%Y-%m-%dT%H:%M:%S+0530"), o, h, l, c, 1000 + 10 * k, 0])
    return out


class FakeKotak:
    def __init__(self, days, fail_first=0):
        self.days, self.calls, self.fail_first = days, [], fail_first

    def __call__(self, req):
        self.calls.append(req)
        if self.fail_first:
            self.fail_first -= 1
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many", {"Retry-After": "1"}, io.BytesIO(b"{}"))
        q = dict(x.split("=", 1) for x in req.full_url.split("?", 1)[1].split("&"))
        a, b = dt.date.fromisoformat(q["fromdate"]), dt.date.fromisoformat(q["todate"])
        rows = [r for d in self.days if a <= d <= b for r in _day_candles(d)]
        return _Resp(json.dumps({"status": "success", "interval": q["interval"], "data": {"candles": rows}}).encode())


class Request(unittest.TestCase):
    def test_chunks_respect_the_documented_spans(self):
        c = H.chunks(dt.date(2026, 1, 1), dt.date(2026, 3, 31), "5min")
        self.assertTrue(all((b - a).days + 1 <= 30 for a, b in c))
        self.assertEqual(c[0][0], dt.date(2026, 1, 1))
        self.assertEqual(c[-1][1], dt.date(2026, 3, 31))
        self.assertTrue(all(c[i + 1][0] == c[i][1] + dt.timedelta(days=1) for i in range(len(c) - 1)))
        with self.assertRaises(H.HistoryError):
            H.chunks(dt.date(2026, 1, 1), dt.date(2026, 1, 2), "2min")

    def test_request_shape_matches_the_sdk(self):
        fake = FakeKotak([dt.date(2026, 11, 13)])
        cl = H.Client(TOKEN, opener=fake, sleep=lambda s: None)
        rows = cl.candles("nse_cm|2885", "5min", dt.date(2026, 11, 13), dt.date(2026, 11, 13))
        self.assertEqual(len(rows), 75)
        req = fake.calls[0]
        self.assertTrue(req.full_url.startswith("https://mis.kotaksecurities.com/market-data/1.0/historical/details?"))
        self.assertIn("fromdate=2026-11-13", req.full_url)
        self.assertIn("neosymbol=nse_cm%7C2885", req.full_url)
        self.assertEqual(req.get_header("Authorization"), TOKEN)
        self.assertEqual(rows[0]["t"], dt.datetime(2026, 11, 13, 9, 15, tzinfo=IST))

    def test_rate_limit_is_retried(self):
        fake = FakeKotak([dt.date(2026, 11, 13)], fail_first=2)
        waits = []
        rows = H.Client(TOKEN, opener=fake, sleep=waits.append).candles("nse_cm|1", "5min", dt.date(2026, 11, 13),
                                                                        dt.date(2026, 11, 13))
        self.assertEqual(len(rows), 75)
        self.assertEqual(len(fake.calls), 3)

    def test_kotak_error_document_is_an_error_without_the_token(self):
        def opener(req):
            body = json.dumps({"status": "ERROR", "fault": {"code": 400, "message": "Invalid interval " + TOKEN}})
            raise urllib.error.HTTPError(req.full_url, 400, "Bad", {}, io.BytesIO(body.encode()))
        with self.assertRaises(H.HistoryError) as cm:
            H.Client(TOKEN, opener=opener, sleep=lambda s: None).candles("nse_cm|1", "5min", dt.date(2026, 1, 1),
                                                                         dt.date(2026, 1, 2))
        self.assertNotIn(TOKEN, str(cm.exception))
        self.assertNotIn(TOKEN, repr(H.Client(TOKEN)))

    def test_a_dropped_connection_is_retried(self):
        import http.client
        fake = FakeKotak([dt.date(2026, 11, 13)])
        state = {"n": 0}

        def opener(req):
            state["n"] += 1
            if state["n"] == 1:
                raise http.client.RemoteDisconnected("Remote end closed connection without response")
            return fake(req)
        rows = H.Client(TOKEN, opener=opener, sleep=lambda s: None).candles("nse_cm|1", "5min", dt.date(2026, 11, 13),
                                                                            dt.date(2026, 11, 13))
        self.assertEqual(len(rows), 75)

    def test_parse_keeps_order_and_offsets(self):
        rows = H.parse({"status": "SUCCESS", "data": {"candles": [["2026-08-20T09:20:00+0530", 2, 3, 1, 2.5, 10, 0],
                                                                  ["2026-08-20T09:15:00+0530", 1, 2, 0.5, 1.5, 5, 0]]}})
        self.assertEqual([r["t"].minute for r in rows], [15, 20])
        self.assertEqual(H.parse({"status": "SUCCESS", "data": {"candles": []}}), [])


class StoreAndResearch(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        days = [dt.date(2026, 11, 2) + dt.timedelta(days=i) for i in range(12)]
        self.days = [d for d in days if d.weekday() < 5]
        self.client = H.Client(TOKEN, opener=FakeKotak(self.days), sleep=lambda s: None)

    def test_fetch_stores_merges_and_never_writes_the_token(self):
        r = H.fetch(self.client, self.home, "TESTCO", "nse_cm|1", "5min", self.days[0], self.days[-1], log=lambda *a: None)
        self.assertEqual(r["days"], len(self.days))
        n = len(H.read(self.home, "5min", "TESTCO"))
        H.fetch(self.client, self.home, "TESTCO", "nse_cm|1", "5min", self.days[0], self.days[-1], log=lambda *a: None,
                resume=False)
        self.assertEqual(len(H.read(self.home, "5min", "TESTCO")), n)                 # a re-fetch replaces, never duplicates
        self.assertTrue(H.fetch(self.client, self.home, "TESTCO", "nse_cm|1", "5min", self.days[0], self.days[-1],
                                log=lambda *a: None, resume=True).get("skipped"))     # a rerun skips what is stored
        for p in self.home.rglob("*"):
            if p.is_file():
                self.assertNotIn(TOKEN.encode(), p.read_bytes(), p)

    def test_every_intraday_strategy_runs_on_kotak_bars(self):
        H.fetch(self.client, self.home, "TESTCO", "nse_cm|1", "5min", self.days[0], self.days[-1], log=lambda *a: None)
        data, problems = H.load_days(self.home, ["TESTCO", "MISSING"])
        self.assertIn("MISSING", problems)
        self.assertEqual(len(data["TESTCO"]), len(self.days))
        self.assertTrue(all(len(v) == 75 for v in data["TESTCO"].values()))
        for sid in RS.ALL_INTRADAY:
            rule, params = RS.strategy_params(sid)
            trades, skipped = RS.backtest_by_symbol(rule, params, data, {})
            RS.summary(trades, skipped, len(self.days), 1)                            # runs for all seven
        rule, params = RS.strategy_params("orb_15m")
        trades, _ = RS.backtest_by_symbol(rule, params, data, {})
        self.assertEqual(len(trades), len(self.days))                                 # one breakout a day
        self.assertTrue(all(t["signal_at"].strftime("%H:%M") == "09:35" for t in trades))
        self.assertTrue(all(t["entry"] > t["stop"] for t in trades))

    def test_a_later_bar_never_changes_an_earlier_registry_decision(self):
        H.fetch(self.client, self.home, "TESTCO", "nse_cm|1", "5min", self.days[0], self.days[0], log=lambda *a: None)
        bars = H.load_days(self.home, ["TESTCO"])[0]["TESTCO"][self.days[0]]
        rule, p = RS.strategy_params("orb_15m")
        first = [rule(c, [x for x in bars[:k] if x], p) for k, c in enumerate(bars[:10])]
        changed = [dict(b, h=b["h"] * 3, c=b["c"] * 3) for b in bars[10:]]
        again = [rule(c, [x for x in (bars[:10] + changed)[:k] if x], p) for k, c in enumerate(bars[:10])]
        self.assertEqual(first, again)


if __name__ == "__main__":
    unittest.main()
