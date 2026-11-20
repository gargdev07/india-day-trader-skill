"""Completion-pass checks on the intraday runtime: every subscribed instrument has an explicit status, a connected socket
is never a healthy feed by itself, a reconnect needs fresh acknowledgements, an unclassified or ETF instrument never
reaches an equity strategy, and an unprotected open position is never green."""

import datetime as _dt
import json
import logging
import tempfile
import unittest
from pathlib import Path

from india_quant.broker import journal as J
from india_quant.intraday import fixtures as FX
from india_quant.intraday.runtime import InstrumentMaster, IntradayRuntime

NS = 10 ** 9
REL, ETF, ODD = 2885, 11, 7


def runtime(classes=None):
    m = InstrumentMaster(symbols={"nse_cm|%d" % REL: "RELIANCE", "nse_cm|%d" % ETF: "LIQUIDBEES", "nse_cm|%d" % ODD: "ODDCO"},
                         classes=classes if classes is not None else {"RELIANCE": "EQUITY", "LIQUIDBEES": "ETF"})
    rt = IntradayRuntime(tempfile.mkdtemp(), m)
    rt.start(FX.at(9, 0))
    rt.begin_file("frames-test.jsonl", FX.DAY)
    return rt


class Feeder:
    def __init__(self, rt):
        self.rt, self.n = rt, 0

    def __call__(self, kind, t, data):
        self.n += 1
        return self.rt.feed(kind, int(t.timestamp() * NS), data, {"file": "frames-test.jsonl", "line": self.n})

    def connect(self, t, keys, ack=True):
        self(J.STATUS, t, {"state": "connected"})
        self(J.TEXT, t, {"type": "auth_ok", "dividers": {"1": 100}})
        self(J.SENT, t, json.dumps({"event": "subscribeScrips", "inputtoken": ",".join(keys)}))
        self(J.STATUS, t, {"state": "subscribed"})
        if ack:
            self(J.TEXT, t + _dt.timedelta(seconds=0.2), {"type": "ack", "keys": keys, "symbols": {}})

    def tick(self, t, token, px, vol):
        self(J.BINARY, t, FX.touch(token, (t - _dt.timedelta(seconds=0.1)).timestamp(), px, vol, round(px - 0.05, 2),
                                   round(px + 0.05, 2), 500, 500, bands=(round(px * 1.2, 1), round(px * 0.8, 1))))


KEYS = ["nse_cm|%d" % REL, "nse_cm|%d" % ETF]


class SubscriptionsAndFeedIntegrity(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)

    def tearDown(self):
        logging.disable(logging.NOTSET)

    def test_every_subscribed_instrument_has_a_status(self):
        rt = runtime()
        f = Feeder(rt)
        f.connect(FX.at(10, 0), KEYS + ["nse_cm|%d" % ODD])
        f.tick(FX.at(10, 0, 5), REL, 1400.0, 1000)
        subs = rt.telemetry()["subscriptions"]["instruments"]
        self.assertEqual(subs["nse_cm|%d" % REL]["status"], "live")
        self.assertEqual(subs["nse_cm|%d" % ETF]["status"], "acknowledged, no tick")
        self.assertEqual(subs["nse_cm|%d" % ETF]["class"], "ETF")
        self.assertEqual(subs["nse_cm|%d" % ODD]["class"], "UNKNOWN")
        self.assertIn("LIQUIDBEES", rt.telemetry()["subscriptions"]["missing_or_silent"])

    def test_a_connected_feed_with_no_accepted_ticks_is_not_healthy(self):
        rt = runtime()
        f = Feeder(rt)
        f.connect(FX.at(10, 0), KEYS)
        f.tick(FX.at(10, 0, 5), REL, 1400.0, 1000)
        self.assertEqual(rt.telemetry()["health"]["status"], "ok")
        # 2 minutes on, the socket is up and frames arrive, but nothing subscribed has an accepted tick
        f.tick(FX.at(10, 2, 5), 999999, 10.0, 5)                       # an unsubscribed token: rejected
        t = rt.telemetry()
        self.assertEqual(t["feed"]["state"], "subscribed")
        self.assertEqual(t["health"]["status"], "degraded")
        self.assertTrue(any("no subscribed instrument has an accepted tick" in r for r in t["health"]["reasons"]))
        self.assertTrue(t["subscriptions"]["instruments"]["nse_cm|%d" % REL]["status"].startswith("silent"))

    def test_an_unacknowledged_subscription_degrades_health(self):
        rt = runtime()
        f = Feeder(rt)
        f.connect(FX.at(10, 0), KEYS, ack=False)
        f.tick(FX.at(10, 0, 45), REL, 1400.0, 1000)
        t = rt.telemetry()
        self.assertEqual(t["subscriptions"]["instruments"]["nse_cm|%d" % REL]["status"], "not acknowledged")
        self.assertTrue(any("not acknowledged after 45 s" in r for r in t["health"]["reasons"]))

    def test_a_reconnect_needs_fresh_acknowledgements(self):
        rt = runtime()
        f = Feeder(rt)
        f.connect(FX.at(10, 0), KEYS)
        f(J.STATUS, FX.at(10, 1), {"state": "disconnected"})
        self.assertEqual(rt.telemetry()["health"]["status"], "degraded")     # feed disconnected
        f.connect(FX.at(10, 1, 2), KEYS, ack=False)                         # resubscribed, not yet acknowledged
        subs = rt.telemetry()["subscriptions"]["instruments"]
        self.assertEqual({s["status"] for s in subs.values()}, {"not acknowledged"})
        f(J.TEXT, FX.at(10, 1, 3), {"type": "ack", "keys": KEYS, "symbols": {}})
        f.tick(FX.at(10, 1, 4), REL, 1400.0, 1000)
        t = rt.telemetry()
        self.assertEqual(t["subscriptions"]["instruments"]["nse_cm|%d" % REL]["status"], "live")
        self.assertEqual(len(t["feed"]["outages"]), 1)
        self.assertIsNotNone(t["feed"]["outages"][0]["to"])

    def test_outside_market_hours_silence_is_not_an_alarm(self):
        rt = runtime()
        f = Feeder(rt)
        f.connect(FX.at(8, 50), KEYS)
        f(J.STATUS, FX.at(8, 55), {"state": "silent"})
        t = rt.telemetry()
        self.assertFalse(t["subscriptions"]["in_market_hours"])
        self.assertEqual(t["health"]["status"], "ok")


class UniverseInTheRuntime(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)

    def tearDown(self):
        logging.disable(logging.NOTSET)

    def _session(self, rt):
        f = Feeder(rt)
        f.connect(FX.at(9, 14), KEYS + ["nse_cm|%d" % ODD])
        vol = {REL: 1000, ETF: 1000, ODD: 1000}
        t = FX.at(9, 15, 1)
        while t < FX.at(9, 41):
            for tok, px in ((REL, 1400.0), (ETF, 1000.0), (ODD, 50.0)):
                vol[tok] += 10
                f.tick(t, tok, px, vol[tok])
            t += _dt.timedelta(seconds=20)
        return rt

    def test_only_classified_equities_reach_an_equity_strategy(self):
        rt = self._session(runtime())
        orb = rt.engine.strategies["intraday_orb"]
        self.assertIn("RELIANCE", orb.history)
        self.assertNotIn("LIQUIDBEES", orb.history)                      # an ETF
        self.assertNotIn("ODDCO", orb.history)                           # unclassified: never treated as a stock
        built = rt.telemetry()["candles"]["last"]["5m"]
        self.assertTrue({"RELIANCE", "LIQUIDBEES", "ODDCO"} <= set(built))  # candles are still built and stored
        u = rt.telemetry()["universe"]
        self.assertEqual(u["unclassified"], ["ODDCO"])
        self.assertIn("LIQUIDBEES", u["not_tradable"])

    def test_without_a_universe_nothing_is_tradable(self):
        rt = self._session(runtime(classes={}))
        self.assertEqual(rt.engine.strategies["intraday_orb"].history, {})


class UnprotectedIsNeverGreen(unittest.TestCase):
    def test_an_open_position_without_a_working_protective_exit_is_not_ok(self):
        logging.disable(logging.WARNING)
        try:
            feed = Path(tempfile.mkdtemp())
            files = FX.write_recording(feed)
            rt = IntradayRuntime(tempfile.mkdtemp(), InstrumentMaster.from_journal_home(feed, FX.DAY))
            rt.start(FX.at(9, 10))
            rt.replay(files)
            snap = rt.engine.snapshot(rt.now)
            self.assertTrue(snap["positions"], "the fixture ends with TESTTHIN open")
            self.assertEqual(rt.telemetry()["paper"]["unprotected_positions"], [])
            # take the protection away: cancel every working protective exit behind the engine's back
            for o in list(rt.engine.state.open_orders()):
                if o.role != "entry":
                    rt.engine.oms.cancel(rt.now, o, "test: protection removed")
            t = rt.telemetry()
            self.assertTrue(t["paper"]["unprotected_positions"])
            self.assertNotEqual(t["health"]["status"], "ok")
            rt.close()
        finally:
            logging.disable(logging.NOTSET)


class SessionReport(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.WARNING)

    def tearDown(self):
        logging.disable(logging.NOTSET)

    def _live(self, feed, files, start):
        home = Path(tempfile.mkdtemp())
        rt = IntradayRuntime(home, InstrumentMaster.from_journal_home(feed, FX.DAY))
        rt.start(start)
        rt.replay(files)
        rt.finish(rt.now, upto=rt.builder.market_time)
        rt.close()
        return home

    def test_a_clean_full_session_is_complete(self):
        from india_quant.intraday import session_report as SR
        feed = Path(tempfile.mkdtemp())
        FX.write_full_session(feed, instruments=2, per_frame=2, step_seconds=60)
        home = self._live(feed, J.day_files(feed, FX.DAY), FX.at(9, 0))
        r = SR.session_report(home, feed, FX.DAY, now=FX.at(16, 0))
        self.assertEqual(r["verdict"], "COMPLETE", r["reasons"])
        self.assertEqual(set(r["checks"]), {"feed", "exchange time", "universe", "ledger", "determinism", "candles",
                                             "reconciliation", "health"})
        self.assertIn("SIMULATED", r["fills_are"])

    def test_an_interrupted_short_session_is_incomplete_with_every_reason(self):
        from india_quant.intraday import session_report as SR
        feed = Path(tempfile.mkdtemp())
        files = FX.write_recording(feed)
        home = self._live(feed, files, FX.at(9, 10))
        r = SR.session_report(home, feed, FX.DAY, now=FX.at(16, 0))
        self.assertEqual(r["verdict"], "INCOMPLETE")
        failed = {k for k, c in r["checks"].items() if not c["ok"]}
        self.assertEqual(failed, {"feed", "reconciliation"})                    # crash, outage, early stop; TESTTHIN open
        self.assertTrue(r["checks"]["determinism"]["ok"])
        self.assertTrue(r["checks"]["candles"]["ok"])                           # candles open at the data's end skipped

    def test_a_live_ledger_that_differs_from_the_replay_is_incomplete(self):
        from india_quant.intraday import session_report as SR
        feed = Path(tempfile.mkdtemp())
        files = FX.write_recording(feed)
        home = self._live(feed, files[:1], FX.at(9, 10))                        # the live run missed the second journal
        r = SR.session_report(home, feed, FX.DAY, now=FX.at(16, 0))
        self.assertFalse(r["checks"]["determinism"]["ok"])
        self.assertEqual(r["verdict"], "INCOMPLETE")

    def test_an_earlier_session_in_the_same_ledger_does_not_break_determinism(self):
        """20 Nov 2026: the book's ledger also held 16 Nov; only this session's events are compared."""
        from india_quant.intraday import session_report as SR
        from india_quant.paper.ledger import Ledger
        feed = Path(tempfile.mkdtemp())
        FX.write_full_session(feed, instruments=2, per_frame=2, step_seconds=60)
        home = Path(tempfile.mkdtemp())
        led = Ledger(home / "ledger.sqlite")
        led.append("2026-11-13T10:00:00+05:30", "engine_signal", {"signal_id": "OLD", "instrument_id": "X"})
        led.db.close()
        rt = IntradayRuntime(home, InstrumentMaster.from_journal_home(feed, FX.DAY))
        rt.start(FX.at(9, 0))
        rt.replay(J.day_files(feed, FX.DAY))
        rt.finish(rt.now, upto=rt.builder.market_time)
        rt.close()
        r = SR.session_report(home, feed, FX.DAY, now=FX.at(16, 0))
        self.assertTrue(r["checks"]["determinism"]["ok"], r["checks"]["determinism"])

    def test_no_recording_is_incomplete(self):
        from india_quant.intraday import session_report as SR
        r = SR.session_report(tempfile.mkdtemp(), tempfile.mkdtemp(), FX.DAY)
        self.assertEqual(r["verdict"], "INCOMPLETE")


if __name__ == "__main__":
    unittest.main()
