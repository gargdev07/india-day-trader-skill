"""The option chain recorder (india_quant.broker.kotak.chain, fix plan B14): request shape, the documented fields,
the store, errors not stopping the run, the gap report and the token never leaking. No network."""

import datetime as dt
import io
import json
import tempfile
import unittest
import urllib.error
import urllib.parse
from pathlib import Path

from india_quant.broker.kotak import chain as C
from india_quant.broker.kotak import history as H

TOKEN = "SECRET-ACCESS-TOKEN-456"
IST = H.IST
DAY = dt.date(2026, 11, 19)


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _leg(t, k, ltp):
    return {"instrument": {"neoSymbol": "nse_fo|%d%s" % (k, t), "symbol": "NIFTY%d%s" % (k, t), "optionType": t,
                           "strikePrice": k, "moneyness": "ATM" if k == 24000 else "OTM"},
            "quote": {"ltp": ltp, "open": ltp, "high": ltp + 5, "low": ltp - 5, "prevClose": ltp - 1, "close": None,
                      "volume": 1000},
            "openInterest": {"current": 5000, "previous": 4800, "change": 200, "changePct": 4.17}}


class Fake:
    def __init__(self, fail_chain=False):
        self.urls, self.headers, self.fail_chain = [], [], fail_chain

    def __call__(self, req):
        self.urls.append(req.full_url)
        self.headers.append(dict(req.header_items()))
        u = urllib.parse.urlparse(req.full_url)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path.endswith("/expiries"):
            body = {"exchange": "nse_fo", "underlying": q["underlying"],
                    "expiries": ["2026-11-18", "2026-11-25", "2026-11-20", "2026-12-30"]}
        else:
            if self.fail_chain:
                raise urllib.error.HTTPError(req.full_url, 503, "busy " + TOKEN, {}, io.BytesIO(TOKEN.encode()))
            body = {"common_data": {"mktLot": 75, "expiryDt": q["expiry"]},
                    "call": [_leg("CE", 24000, 120.5)], "put": [_leg("PE", 24000, 98.0)]}
        return _Resp(json.dumps(body).encode())


def client(fake):
    return H.Client(TOKEN, opener=fake, sleep=lambda s: None, retries=0)


class Chain(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.now = dt.datetime(2026, 11, 19, 9, 20, tzinfo=IST)

    def test_request_shape_and_the_nearest_two_future_expiries(self):
        f = Fake()
        got = C.snapshot(client(f), self.home, self.now, underlyings=("NIFTY",))
        self.assertEqual(got, {"NIFTY": 4})                                  # 2 expiries x (1 call + 1 put)
        chain_qs = [dict(urllib.parse.parse_qsl(urllib.parse.urlparse(u).query)) for u in f.urls if "option-chain" in u]
        self.assertEqual([q["expiry"] for q in chain_qs], ["2026-11-20", "2026-11-25"])   # the 18th has passed
        self.assertTrue(all(q["count"] == "40" and q["exchange"] == "nse_fo" for q in chain_qs))
        self.assertTrue(all(u.startswith(H.BASE_URL + "/market-data/1.0/watchlist/") for u in f.urls))
        self.assertEqual(f.headers[0]["Authorization"], TOKEN)

    def test_rows_keep_the_documented_fields_and_invent_nothing(self):
        C.snapshot(client(Fake()), self.home, self.now, underlyings=("NIFTY",))
        lines = (self.home / "chain" / "2026-11-19" / "NIFTY.jsonl").read_text(encoding="utf-8").splitlines()
        r = json.loads(lines[0])
        self.assertEqual((r["type"], r["strike"], r["ltp"], r["oi"], r["oi_prev"], r["lot"]), ("CE", 24000, 120.5, 5000, 4800, 75))
        self.assertNotIn("iv", r)
        self.assertNotIn("bid", r)

    def test_the_live_short_keys_are_read(self):
        """Kotak's real response (20 Nov 2026) uses short keys; the first live recording kept only ltp and lot."""
        body = {"common_data": {"mktLot": "65", "expiryDt": "2026-11-23", "unlSymbol": "NIFTY"},
                "call": [{"inst": {"neoSymbol": "nse_fo|64477", "symbol": "NIFTY26NOV25600CE", "optType": "CE",
                                   "strkPrc": "25600", "exp": "2026-11-23", "moneyness": "itm"},
                          "quote": {"ltp": "193.0000", "o": "45.3", "h": "213.95", "l": "38.05", "pc": "101.9",
                                    "vol": "309067590"},
                          "oi": {"cur": "5679505", "prev": "5377970"}}],
                "put": [], "spot": {"ltp": "25710.15"}}
        r = C.rows(body, "NIFTY", "2026-11-23", "t")[0]
        self.assertEqual((r["type"], r["strike"], r["oi"], r["oi_prev"], r["open"], r["high"], r["low"]),
                         ("CE", "25600", "5679505", "5377970", "45.3", "213.95", "38.05"))
        self.assertEqual((r["prev_close"], r["volume"], r["neo"], r["spot"], r["lot"]),
                         ("101.9", "309067590", "nse_fo|64477", "25710.15", "65"))

    def test_a_failed_snapshot_is_logged_without_the_token_and_the_run_goes_on(self):
        got = C.snapshot(client(Fake(fail_chain=True)), self.home, self.now, underlyings=("NIFTY", "BANKNIFTY"))
        self.assertEqual(got, {"NIFTY": 0, "BANKNIFTY": 0})
        err = (self.home / "chain" / "2026-11-19" / "errors.jsonl").read_text(encoding="utf-8")
        self.assertIn("503", err)
        self.assertNotIn(TOKEN, err)

    def test_record_takes_every_remaining_slot_and_the_gap_report_passes(self):
        t = [dt.datetime(2026, 11, 19, 9, 14, tzinfo=IST)]
        clock = lambda: t[0]

        def sleep(s):
            t[0] = t[0] + dt.timedelta(seconds=s)
        r = C.record(client(Fake()), self.home, until=dt.time(15, 30), clock=clock, sleep=sleep, log=lambda *a: None)
        self.assertEqual(r["snapshots"], len(C.slots(DAY)))                  # 09:15 .. 15:30
        g = C.gaps(self.home, DAY)
        self.assertTrue(all(v["ok"] and v["largest_gap_min"] == 5.0 for v in g.values()), g)

    def test_a_failed_snapshot_is_retried_inside_its_slot(self):
        """20 Nov 2026: the internet dropped for minutes; a failure is retried every 30 s, not left for 5 minutes."""
        t = [dt.datetime(2026, 11, 19, 15, 24, 50, tzinfo=IST)]
        clock = lambda: t[0]

        def sleep(s):
            t[0] = t[0] + dt.timedelta(seconds=s)
        fake = Fake(fail_chain=True)
        real = fake.__call__
        calls = {"n": 0}

        def flaky(req):
            if "/option-chain" in req.full_url:
                calls["n"] += 1
                fake.fail_chain = calls["n"] <= 2                  # the first two chain calls fail, then it is back
            return real(req)
        r = C.record(H.Client(TOKEN, opener=flaky, sleep=lambda s: None, retries=0), self.home, until=dt.time(15, 25),
                     clock=clock, sleep=sleep, log=lambda *a: None, underlyings=("NIFTY",))
        self.assertEqual(r["snapshots"], 1)
        self.assertGreater(r["rows"], 0)                           # recovered inside the 15:25 slot
        rows = (self.home / "chain" / "2026-11-19" / "NIFTY.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertLess(json.loads(rows[0])["at"], "2026-11-19T15:27")

    def test_a_gap_above_ten_minutes_fails_the_report(self):
        for hh, mm in ((9, 15), (9, 20), (9, 45)):
            C.snapshot(client(Fake()), self.home, dt.datetime(2026, 11, 19, hh, mm, tzinfo=IST), underlyings=("NIFTY",))
        g = C.gaps(self.home, DAY, underlyings=("NIFTY",))["NIFTY"]
        self.assertFalse(g["ok"])
        self.assertGreater(g["largest_gap_min"], 10)


if __name__ == "__main__":
    unittest.main()
