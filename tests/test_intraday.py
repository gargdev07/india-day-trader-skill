"""The intraday paper pipeline: ticks, candles, strategies, the runtime, the dry-run Kotak order adapter. Offline only."""

import asyncio
import ast
import copy
import datetime as dt
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from india_quant import calendar as cal
from india_quant.broker import feed as F
from india_quant.broker import journal as J
from india_quant.broker import orders as O
from india_quant.broker.kotak import dryrun as D
from india_quant.engine.engine import Engine, SimClock, load_config
from india_quant.engine.models import MarketEvent, Signal
from india_quant.intraday import fixtures as FX
from india_quant.intraday import strategies as S
from india_quant.intraday.candles import Candle, CandleBuilder, CandleStore, bucket
from india_quant.intraday.runtime import InstrumentMaster, IntradayRuntime, load_intraday_config
from india_quant.intraday.ticks import ExchangeClock, NormalizedTick, TickValidator

ROOT = Path(__file__).resolve().parents[1]
IST = cal.ist()
DAY = dt.date(2026, 11, 16)


def at(h, m, s=0.0, d=DAY):
    return dt.datetime.combine(d, dt.time(h, m), IST) + dt.timedelta(seconds=s)


def tick(sym="AAA", ex=None, px=100.0, vol=None, recv=None, bid=None, ask=None, upd=None, ltq=1, bands=(None, None)):
    ex = ex or at(9, 30)
    return NormalizedTick(sym, "nse_cm", "1", recv or ex + dt.timedelta(seconds=0.2), ex, upd, px, vol, ltq, bid, ask,
                          10 if bid else None, 10 if ask else None, bands[0], bands[1],
                          raw_exchange_time=int(ex.timestamp()), raw_update_time=int(upd.timestamp()) if upd else None)


def good(t, v=None):
    return (v or TickValidator()).check(t)


# ---------------------------------------------------------------- ticks

class Ticks(unittest.TestCase):
    def test_exchange_clock_units_offset_and_never(self):
        s = int(at(9, 30).timestamp())
        self.assertEqual(ExchangeClock("seconds").to_datetime(s), at(9, 30))
        self.assertEqual(ExchangeClock("milliseconds").to_datetime(s * 1000), at(9, 30))
        self.assertEqual(ExchangeClock("seconds", offset_seconds=315513000).to_datetime(s - 315513000), at(9, 30))
        self.assertIsNone(ExchangeClock().to_datetime(0))
        self.assertIsNone(ExchangeClock().to_datetime(-2209008600))
        with self.assertRaises(ValueError):
            ExchangeClock("minutes")
        self.assertEqual(ExchangeClock.from_config(load_intraday_config()).status.split(":")[0], "assumed")

    def test_every_rejection_has_its_reason(self):
        v = TickValidator()
        cases = [(tick(sym=None), "unknown instrument"), (tick(px=0), "malformed"), (tick(bid=101, ask=100), "malformed"),
                 (tick(px=130, bands=(120, 80)), "malformed"),
                 (NormalizedTick("AAA", "nse_cm", "1", at(9, 30), None, None, 100.0), "no exchange time"),
                 (tick(ex=at(9, 30, 10), recv=at(9, 30)), "from the future")]
        for t, why in cases:
            self.assertEqual((v.check(t).status, t.reason.split(":")[0]), ("rejected", why), t.reason)

    def test_duplicate_out_of_order_and_volume_regression(self):
        v = TickValidator()
        self.assertTrue(good(tick(vol=100), v).usable)
        self.assertEqual(v.check(tick(vol=100)).reason.split(":")[0], "duplicate")
        self.assertEqual(v.check(tick(ex=at(9, 29, 59), vol=150)).reason.split(":")[0], "out of order")
        self.assertEqual(v.check(tick(ex=at(9, 30, 5), vol=90)).reason.split(":")[0], "out of order")
        self.assertTrue(v.check(tick(ex=at(9, 30, 5), vol=110)).trade)

    def test_trade_book_fresh_and_stale(self):
        v = TickValidator(max_lag_seconds=10)
        first = good(tick(vol=100, bid=99.9, ask=100.1), v)
        self.assertTrue(first.trade and first.fresh)
        book = v.check(tick(vol=100, bid=99.95, ask=100.1, upd=at(9, 30, 3), recv=at(9, 30, 3.2)))
        self.assertTrue(book.usable)
        self.assertFalse(book.trade)                                   # same trade time and volume: the book moved
        stale = v.check(tick(ex=at(9, 30, 4), vol=120, recv=at(9, 30, 40)))
        self.assertTrue(stale.usable and stale.trade)
        self.assertFalse(stale.fresh)
        self.assertEqual(stale.lag_seconds, 36.0)
        self.assertEqual(v.counts["stale"], 1)

    def test_lite_ticks_without_volume_are_trades_by_price_or_quantity(self):
        v = TickValidator()
        good(tick(vol=None, ltq=5), v)
        self.assertTrue(v.check(tick(ex=at(9, 30), vol=None, px=100.1, ltq=5)).trade)


# ---------------------------------------------------------------- candles

REGULAR = lambda d: cal.Session(d, dt.datetime.combine(d, dt.time(9, 15), IST), dt.datetime.combine(d, dt.time(15, 30), IST))


def trade(b, sym, ex, px, vol=None, fresh=True):
    t = tick(sym=sym, ex=ex, px=px, vol=vol)
    t.trade, t.fresh = True, fresh
    return b.add(t)


class Candles(unittest.TestCase):
    def builder(self, tfs=("1m", "5m", "15m"), session_fn=REGULAR, grace=2.0):
        return CandleBuilder(tfs, grace, session_fn)

    def test_boundaries_from_the_open(self):
        s = REGULAR(DAY)
        self.assertEqual(bucket(at(9, 15), s, 1), (at(9, 15), at(9, 16)))
        self.assertEqual(bucket(at(9, 19, 59.999), s, 5), (at(9, 15), at(9, 20)))
        self.assertEqual(bucket(at(9, 20), s, 5), (at(9, 20), at(9, 25)))
        self.assertEqual(bucket(at(15, 29, 59), s, 15), (at(15, 15), at(15, 30)))
        self.assertEqual(bucket(at(15, 29, 30), s, 1), (at(15, 29), at(15, 30)))
        self.assertIsNone(bucket(at(15, 30), s, 1))
        self.assertIsNone(bucket(at(9, 14, 59), s, 1))

    def test_ohlcv_from_cumulative_volume_and_closing_by_market_time(self):
        b = self.builder(("1m",))
        trade(b, "AAA", at(9, 14, 50), 99.0, 1000)                    # pre-open: the baseline
        for s, px, v in ((1, 100.0, 1010), (20, 101.0, 1030), (40, 99.5, 1060), (59, 100.5, 1100)):
            self.assertEqual(trade(b, "AAA", at(9, 15, s), px, v), ([], []))
        done, _ = trade(b, "BBB", at(9, 16, 1), 50.0, 10)              # market time 09:16:01: within the grace
        self.assertEqual(done, [])
        done, _ = trade(b, "BBB", at(9, 16, 2), 50.0, 20)              # 09:16:02 = end + grace: AAA's candle closes
        c = done[0]
        self.assertEqual((c.instrument, c.start, c.end, c.open, c.high, c.low, c.close, c.volume, c.trades),
                         ("AAA", at(9, 15), at(9, 16), 100.0, 101.0, 99.5, 100.5, 100, 4))
        self.assertEqual(c.quality, [])

    def test_late_ticks_are_never_applied(self):
        b = self.builder(("1m",))
        trade(b, "AAA", at(9, 15, 10), 100.0, 10)
        trade(b, "BBB", at(9, 16, 5), 50.0, 10)                        # closes AAA 09:15
        done, late = trade(b, "AAA", at(9, 15, 50), 500.0, 20)         # arrives after its candle closed
        self.assertEqual(late, ["1m"])
        self.assertEqual(b.late, 1)
        done, _ = trade(b, "BBB", at(9, 18, 0), 50.0, 30)
        nxt = [c for c in done if c.instrument == "AAA"]
        self.assertEqual(nxt, [])                                       # the late trade made no candle of its own

    def test_missing_intervals_are_not_invented(self):
        b = self.builder(("1m",))
        trade(b, "AAA", at(9, 15, 10), 100.0, 10)
        done, _ = trade(b, "AAA", at(9, 19, 10), 101.0, 20)            # 09:16, 09:17, 09:18 had no trade
        self.assertEqual([c.start for c in done], [at(9, 15)])
        later, _ = trade(b, "AAA", at(9, 20, 5), 101.0, 30)
        c = later[0]
        self.assertEqual((c.start, c.missing_before, c.quality, c.volume), (at(9, 19), 3, ["gap_before"], 10))
        first, _ = (lambda b2: (trade(b2, "ZZZ", at(9, 17, 0), 1.0, 5), b2))(self.builder(("1m",)))
        b3 = self.builder(("1m",))
        trade(b3, "ZZZ", at(9, 17, 0), 1.0, 5)
        c3 = b3.finish(at(15, 30))[0]
        self.assertEqual((c3.missing_before, c3.quality), (2, ["gap_before"]))   # nothing at 09:15 and 09:16

    def test_duplicates_cannot_add_volume_and_unknown_volume_is_said(self):
        b = self.builder(("1m",))
        trade(b, "AAA", at(9, 15, 1), 100.0, 1000)
        trade(b, "AAA", at(9, 15, 2), 100.0, 1000)                     # a repeated cumulative: adds nothing
        trade(b, "AAA", at(9, 15, 3), 100.0, 1050)
        c = b.finish(at(15, 30))[0]
        self.assertEqual(c.volume, 1050)                               # from the session start (no pre-open trade)
        b2 = self.builder(("1m",))
        trade(b2, "AAA", at(9, 15, 1), 100.0, None)
        c2 = b2.finish(at(15, 30))[0]
        self.assertEqual((c2.volume, c2.quality), (None, ["volume_unknown"]))

    def test_all_three_timeframes_and_the_session_edges(self):
        b = self.builder()
        allc = []
        for k in range(0, 31):                                         # one trade a minute, 09:15:30 .. 09:45:30
            allc += trade(b, "AAA", at(9, 15) + dt.timedelta(minutes=k, seconds=30), 100.0 + k, 10 * (k + 1))[0]
        allc += trade(b, "AAA", at(15, 30, 1), 999.0, 99999)[0]       # after the close: no candle, but time moves on
        allc += b.finish(at(15, 30))
        self.assertEqual(b.ignored, {"after the close": 1})
        by = {}
        for c in allc:
            by.setdefault(c.timeframe, []).append(c)
        self.assertEqual({k: len(v) for k, v in by.items()}, {"1m": 31, "5m": 7, "15m": 3})
        self.assertEqual([c.start for c in by["15m"]], [at(9, 15), at(9, 30), at(9, 45)])
        f5 = by["5m"][0]
        self.assertEqual((f5.start, f5.end, f5.open, f5.high, f5.low, f5.close, f5.volume), (at(9, 15), at(9, 20), 100.0, 104.0,
                                                                                           100.0, 104.0, 50))
        self.assertTrue(all(c.close != 999.0 for c in allc))

    def test_special_and_closed_days(self):
        unverified = lambda d: cal.Session(d, None, None, "Muhurat (hours not verified)")
        b = self.builder(("1m",), session_fn=unverified)
        trade(b, "AAA", at(18, 5), 100.0, 10)
        self.assertEqual((b.finish(at(23, 0)), b.ignored), ([], {"no verified session": 1}))
        closed = self.builder(("1m",), session_fn=lambda d: None)
        trade(closed, "AAA", at(10, 0), 100.0, 10)
        self.assertEqual(closed.finish(at(23, 0)), [])
        verified = lambda d: cal.Session(d, at(18, 0), at(19, 0), "Muhurat")
        v = self.builder(("5m",), session_fn=verified)
        trade(v, "AAA", at(18, 7), 100.0, 10)
        self.assertEqual(v.finish(at(19, 0))[0].start, at(18, 5))

    def test_feed_outage_and_stale_quality(self):
        b = self.builder(("1m",))
        b.outage(at(9, 16, 20))
        b.outage(at(9, 16, 40), at(9, 16, 40))
        trade(b, "AAA", at(9, 16, 50), 100.0, 10, fresh=False)
        c = b.finish(at(15, 30))[0]
        self.assertIn("feed_outage", c.quality)
        self.assertIn("stale_ticks", c.quality)

    def test_store_once_mismatch_and_a_partial_last_line(self):
        root = tempfile.mkdtemp()
        s = CandleStore(root)
        c = Candle("AAA", "1m", at(9, 15), at(9, 16), 1, 2, 0.5, 1.5, 10, 3, at(9, 15, 1), at(9, 15, 50))
        self.assertTrue(s.add(c))
        self.assertFalse(s.add(c))
        self.assertEqual(s.mismatches, [])
        c2 = copy.deepcopy(c)
        c2.close = 1.6
        self.assertFalse(s.add(c2))
        self.assertEqual(len(s.mismatches), 1)
        with open(s.path(DAY), "a", encoding="utf-8") as fh:
            fh.write('{"instrument": "AAA", "time')
        s2 = CandleStore(root)
        self.assertEqual([x.key for x in s2.load(DAY)], [c.key])

    def test_the_same_ticks_make_the_same_candles(self):
        def build():
            b = self.builder()
            out = []
            for k in range(200):
                done, _ = trade(b, "AAA" if k % 3 else "BBB", at(9, 15) + dt.timedelta(seconds=7 * k), 100 + (k % 13) / 10, k * 5)
                out += done
            return [c.to_dict() for c in out + b.finish(at(15, 30))]
        self.assertEqual(build(), build())


# ---------------------------------------------------------------- strategies

def candle_event(sym, tf, start, o, h, l, c, quality=None, ts=None):
    return MarketEvent("C|%s|%s|%s" % (tf, sym, start.isoformat()), "replay", sym, "CANDLE", ts or start + dt.timedelta(minutes=1, seconds=2),
                       c, 100, open=o, high=h, low=l, sector="TEST", timeframe=tf, quality=quality)


class Ctx:
    def __init__(self, held=0):
        self.h = held

    def held(self, s, i):
        return self.h

    def working(self, s, i):
        return []


class Strategies(unittest.TestCase):
    def strat(self, **p):
        cfg = copy.deepcopy([s for s in load_intraday_config()["strategies"] if s["id"] == "intraday_test_breakout"][0])
        cfg["params"].update(p)
        st = S.IntradayTestBreakout(cfg)
        st.last_quote = {"TESTCO": at(10, 0)}
        st.classes_of = lambda sym: "EQUITY"          # the runtime supplies the day's classified universe
        return st

    def feed(self, st, bars, quality=None):
        out = []
        for k, (o, h, l, c) in enumerate(bars):
            start = at(9, 15) + dt.timedelta(minutes=k)
            st.last_quote["TESTCO"] = start + dt.timedelta(minutes=1, seconds=1)
            out.append(st.evaluate(candle_event("TESTCO", "1m", start, o, h, l, c, quality if k == len(bars) - 1 else None), Ctx()))
        return out

    def test_breakout_on_a_completed_candle_with_its_price_and_quality(self):
        res = self.feed(self.strat(), [(100, 100.4, 99.9, 100.2)] * 3 + [(100.3, 100.8, 100.3, 100.8)])
        sigs = res[-1][0]
        self.assertEqual(len(sigs), 1)
        s = sigs[0]
        self.assertEqual((s.side, s.stop_loss, s.price, s.data_quality, s.product, s.test), ("BUY", 100.3, 100.8, "ok", "MIS", True))
        self.assertIn("above the 3-candle high 100.40", s.reason)

    def test_other_timeframes_quotes_and_instruments_are_ignored(self):
        st = self.strat()
        self.assertEqual(st.evaluate(candle_event("TESTCO", "5m", at(9, 15), 1, 2, 0.5, 1.5), Ctx()), ([], []))
        q = MarketEvent("q", "replay", "TESTCO", "QUOTE", at(9, 20), 100.0)
        self.assertEqual(st.evaluate(q, Ctx()), ([], []))
        self.assertEqual(st.evaluate(candle_event("OTHER", "1m", at(9, 15), 1, 2, 0.5, 1.5), Ctx()), ([], []))

    def test_bad_quality_or_no_fresh_quote_is_refused_with_a_note(self):
        res = self.feed(self.strat(), [(100, 100.4, 99.9, 100.2)] * 3 + [(100.3, 100.8, 100.3, 100.8)], quality="feed_outage")
        self.assertEqual(res[-1][0], [])
        self.assertIn("data quality feed_outage", res[-1][1][0])
        st = self.strat()
        self.feed(st, [(100, 100.4, 99.9, 100.2)] * 3)
        st.last_quote["TESTCO"] = at(9, 18, 30)
        sigs, notes = st.evaluate(candle_event("TESTCO", "1m", at(9, 18), 100.3, 100.8, 100.3, 100.8), Ctx())
        self.assertEqual(sigs, [])
        self.assertIn("no fresh quote", notes[0])

    def test_a_replayed_candle_is_never_evaluated_twice(self):
        st = self.strat()
        bars = [(100, 100.4, 99.9, 100.2)] * 3 + [(100.3, 100.8, 100.3, 100.8)]
        self.assertEqual(len(self.feed(st, bars)[-1][0]), 1)
        again = st.evaluate(candle_event("TESTCO", "1m", at(9, 18), 100.3, 100.8, 100.3, 100.8), Ctx())
        self.assertEqual(again, ([], []))

    def test_the_loader_excludes_every_daily_strategy_and_incompatible_timeframes(self):
        icfg = copy.deepcopy(load_intraday_config())
        icfg["strategies"].append(dict(icfg["strategies"][0], id="hourly", timeframe="60m"))
        load, excluded = S.loader(icfg, ["1m", "5m", "15m"])
        loaded = load(load_config())
        self.assertEqual(sorted(loaded), ["intraday_orb", "intraday_orb_volume", "intraday_test_breakout",
                                          "intraday_vwap_reclaim"])
        self.assertIn("timeframe '60m'", excluded["hourly"])
        self.assertIn("daily-engine strategy", excluded["engine_test_threshold"])
        from india_quant.strategy import registry
        for key in registry.keys():
            d = registry.REGISTRY[key]().definition
            self.assertIn("registry intraday research strategy" if d.kind == "intraday" else "never on intraday candles",
                          excluded[d.id])
        no_test = load_config()
        no_test["risk"]["allow_test_strategy"] = False
        load2, ex2 = S.loader(load_intraday_config(), ["1m", "5m", "15m"])
        self.assertEqual(sorted(load2(no_test)), ["intraday_orb", "intraday_orb_volume", "intraday_vwap_reclaim"])
        self.assertIn("allow_test_strategy is false", ex2["intraday_test_breakout"])


# ---------------------------------------------------------------- the engine's intraday additions

class EngineAdditions(unittest.TestCase):
    def test_daily_records_are_unchanged(self):
        ev = MarketEvent("e1", "replay", "TESTCO", "BAR", at(15, 29), 100.0, 10, open=99.0, high=101.0, low=98.0)
        self.assertEqual(sorted(ev.to_dict()), sorted(["event_id", "source", "instrument_id", "kind", "ts", "price", "volume",
                                                       "open", "high", "low", "sector"]))
        sig = Signal("s", "TESTCO", "BUY", "e1", at(15, 29), "r")
        self.assertNotIn("price", sig.to_dict())
        self.assertNotIn("data_quality", sig.to_dict())

    def test_candle_and_quote_validation(self):
        self.assertIn("timeframe", MarketEvent("c", "replay", "X", "CANDLE", at(9, 16), 1.0, 1, open=1.0, high=1.0, low=1.0).problem())
        self.assertIn("crossed", MarketEvent("q", "replay", "X", "QUOTE", at(9, 16), 1.0, bid=1.1, ask=1.0).problem())
        self.assertIsNone(MarketEvent("q", "replay", "X", "QUOTE", at(9, 16), 1.0, bid=0.95, ask=1.05).problem())

    def test_nothing_fills_on_a_candle_and_a_quote_fills_at_its_ask(self):
        icfg = load_intraday_config()
        load, _ = S.loader(icfg, icfg["timeframes"])
        e = Engine(tempfile.mkdtemp(), load_config(), SimClock(), strategy_loader=load)
        e.init_capital(100000.0, at(9, 0))
        e.start("test", now=at(9, 0))
        q = lambda n, t, bid, ask: MarketEvent("q%d" % n, "replay", "TESTCO", "QUOTE", t, round((bid + ask) / 2, 2), 1000 * n,
                                               sector="TEST", bid=bid, ask=ask, bid_size=5000, ask_size=5000)
        e.process(q(1, at(9, 20), 99.95, 100.05))
        sig = Signal("intraday_test_breakout", "TESTCO", "BUY", "q1", at(9, 20, 1), "test", stop_loss=99.0, qty=10,
                     product="MIS", test=True, sector="TEST")
        o = e._on_signal(sig, q(1, at(9, 20), 99.95, 100.05), at(9, 20, 1))
        self.assertEqual(o.state, "SUBMITTED")
        r = e.process(MarketEvent("C|1m|TESTCO|x", "replay", "TESTCO", "CANDLE", at(9, 21, 2), 100.0, 50, open=99.9, high=100.1,
                                  low=99.8, sector="TEST", timeframe="1m"))
        self.assertEqual((r["accepted"], r["fills"]), (True, []))
        r = e.process(q(2, at(9, 21, 5), 100.15, 100.25))
        self.assertEqual(len(r["fills"]), 1)
        self.assertGreaterEqual(r["fills"][0]["price"], 100.25)          # the ask, then slippage against the buyer
        self.assertFalse(r["fills"][0]["modelled_spread"])
        e.broker.ledger.close()


# ---------------------------------------------------------------- the runtime end to end

class Runtime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.feed = Path(tempfile.mkdtemp())
        cls.paths = FX.write_recording(cls.feed)

    def run_rt(self, home, paths=None):
        rt = IntradayRuntime(home, InstrumentMaster.from_journal_home(self.feed, FX.DAY))
        rt.start(FX.at(9, 10))
        rt.replay(paths or self.paths)
        rt.finish(rt.now, upto=rt.builder.market_time)
        return rt

    def test_the_offline_acceptance_demonstration_passes_every_criterion(self):
        from india_quant.intraday import demo
        rep = demo.demonstrate(tempfile.mkdtemp())
        failed = {k: v for k, v in rep["criteria"].items() if not v["ok"]}
        self.assertEqual(failed, {})
        self.assertEqual(len(rep["criteria"]), 10)

    def test_a_replay_is_deterministic(self):
        homes = [Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())]
        out = []
        for h in homes:
            rt = self.run_rt(h)
            led = [(e["kind"], e["at"], {k: v for k, v in e["payload"].items() if k != "pid"}) for e in rt.engine.broker.ledger.events()]
            norm = {p.name: p.read_text(encoding="utf-8") for p in sorted((h / "normalized" / FX.DAY.isoformat()).glob("*"))}
            cand = (h / "candles" / ("%s.jsonl" % FX.DAY)).read_text(encoding="utf-8")
            out.append((led, norm, cand))
            rt.close()
        self.assertEqual(out[0], out[1])

    def test_telemetry_covers_the_control_centre(self):
        h = Path(tempfile.mkdtemp())
        rt = self.run_rt(h)
        rt.write_telemetry()
        t = json.loads((h / "telemetry.json").read_text(encoding="utf-8"))
        for k in ("feed", "ticks", "candles", "strategy", "paper", "errors", "market_time", "exchange_time"):
            self.assertIn(k, t)
        self.assertEqual(t["feed"]["disconnects"], 1)
        self.assertEqual(t["ticks"]["per_instrument"]["TESTCO"]["fresh"], True)
        self.assertIn("age_seconds", t["candles"]["last"]["1m"]["TESTCO"])
        self.assertTrue(t["paper"]["reconciliation"]["clean"])
        self.assertIn("risk_utilization", t["paper"])
        self.assertEqual(t["exchange_time"]["unit"], "seconds")
        rt.close()

    def test_the_cli_refuses_the_daily_engine_home(self):
        from india_quant.intraday.__main__ import main
        with self.assertRaises(SystemExit) as e:
            main(["telemetry", "--home", str(ROOT.parent / "paper_engine")])
        self.assertIn("daily engine's home", str(e.exception))

    def test_a_sink_failure_never_stops_the_recording(self):
        from india_quant.broker.kotak.recorder import Recorder
        import sys
        sys.path.insert(0, str(ROOT / "tests"))
        import test_market_feed as T
        srv = T.FakeServer([[T.mini(2885, T.T0, 1), T.mini(2885, T.T0 + 1, 2), "STOP"]])
        seen = []

        def sink(kind, recv_ns, data, source):
            seen.append((kind, source))
            if kind == "b":
                raise RuntimeError("runtime bug")
        home = Path(tempfile.mkdtemp())
        rec = Recorder(home, T.ok_login()[0], [T.REL], connector=srv.connect, status_every=0.05,
                       feed_kwargs={"backoff": (0,)}, sink=sink)
        orig = rec._main

        async def main_with_stop(stop):
            srv.stop = stop
            return await orig(stop)
        rec._main = main_with_stop
        import contextlib
        with contextlib.redirect_stdout(io.StringIO()), self.assertLogs("india_quant.broker.kotak.recorder", "ERROR"):
            rec.run()
        self.assertEqual(rec.stats["frames"], 2)                         # both frames recorded
        self.assertEqual(sum(1 for k, _ in seen if k == "b"), 1)         # the sink was not called again
        self.assertTrue(all(s["file"].startswith("frames-") and s["line"] >= 1 for _, s in seen))
        entries, _ = J.read(J.day_files(home, dt.datetime.now(IST).date())[0])
        self.assertIn("runtime_failed", [e["d"].get("state") for e in entries if e["k"] == "s"])


# ---------------------------------------------------------------- the dry-run Kotak order adapter

def req(**kw):
    base = dict(order_id="ORD-TEST-1", symbol="RELIANCE-EQ", segment="nse_cm", side="BUY", qty=10, order_type="LIMIT",
                product="MIS", price=2500.5)
    base.update(kw)
    return O.OrderRequest(**base)


class DryRun(unittest.TestCase):
    def test_place_request_matches_the_documented_fields(self):
        j = D.jdata_place(req())
        self.assertEqual(j, {"am": "NO", "es": "nse_cm", "pc": "MIS", "pt": "L", "rt": "DAY", "pr": "2500.50", "tp": "0",
                             "qt": "10", "dq": "0", "mp": "0", "pf": "N", "ts": "RELIANCE-EQ", "tt": "B", "ig": O.client_tag("ORD-TEST-1")})
        r = D.request("place", j)
        self.assertEqual((r["method"], r["path"]), ("POST", "/quick/order/rule/ms/place"))
        self.assertEqual(r["headers"]["Auth"], "<session token>")
        self.assertEqual(json.loads(r["form"]["jData"]), j)

    def test_market_intent_becomes_a_protected_limit_and_bad_requests_are_refused(self):
        j = D.jdata_place(req(order_type="MARKET", price=None, ltp=1000.0), protection_pct=0.5)
        self.assertEqual((j["pt"], j["pr"]), ("L", "1005.00"))
        self.assertEqual(D.jdata_place(req(side="SELL", order_type="MARKET", price=None, ltp=1000.0))["pr"], "995.00")
        for bad in (dict(order_type="MARKET", price=None), dict(order_type="STOP", trigger=None), dict(validity="GTC"),
                    dict(product="CO"), dict(qty=0), dict(side="SHORT")):
            with self.assertRaises(D.DryRunError):
                D.jdata_place(req(**bad))
        self.assertEqual(D.jdata_place(req(order_type="STOP", price=None, trigger=2400.0, side="SELL"))["pt"], "SL-M")

    def test_tags_are_deterministic(self):
        self.assertEqual(O.client_tag("ORD-X"), O.client_tag("ORD-X"))
        self.assertNotEqual(O.client_tag("ORD-X"), O.client_tag("ORD-Y"))
        self.assertTrue(O.client_tag("ORD-X").startswith("IQ"))
        self.assertEqual(len(O.client_tag("ORD-X")), 18)

    def test_an_accepted_response_is_never_a_fill_and_failures_are_unknown(self):
        ok = D.parse_ack(200, {"stat": "Ok", "nOrdNo": "250720000007242", "stCode": 200}, "IQx")
        self.assertEqual((ok.status, ok.broker_order_id), ("accepted", "250720000007242"))
        self.assertNotEqual(ok.status, O.FILLED)
        self.assertEqual(D.parse_ack(200, {"stat": "Not_Ok", "emsg": "insufficient balance", "stCode": 1004}, "IQx").status, "rejected")
        for code, body in ((None, None), (502, {}), (504, None), (429, {}), (200, {"stat": "Ok"})):
            self.assertEqual(D.parse_ack(code, body, "IQx").status, "unknown", (code, body))

    def test_order_book_rows_statuses_and_unknown_order_recovery(self):
        book = D.order_book({"data": [
            {"nOrdNo": "1", "ordSt": "complete", "fldQty": "10", "qty": "10", "avgPrc": "2500.10", "GuiOrdId": "IQa", "trnsTp": "B"},
            {"nOrdNo": "2", "ordSt": "open", "fldQty": "4", "qty": "10", "GuiOrdId": "IQb"},
            {"nOrdNo": "3", "ordSt": "rejected", "fldQty": "0", "rejRsn": "RMS: margin", "GuiOrdId": "IQc"},
            {"nOrdNo": "4", "ordSt": "after market magic", "fldQty": "0"}]})
        self.assertEqual([o.status for o in book], ["filled", "partially_filled", "rejected", "unknown"])
        self.assertEqual((book[0].avg_price, book[0].side, book[2].reason), (2500.1, "BUY", "RMS: margin"))
        self.assertEqual(O.resolve_unknown("IQb", book).broker_order_id, "2")
        self.assertIsNone(O.resolve_unknown("IQzz", book))

    def test_stream_updates_are_idempotent_and_late_fills_count(self):
        known = {}
        mk = lambda st, f, t: D.stream_message({"type": "order", "data": {"nOrdNo": "9", "ordSt": st, "fldQty": f, "qty": 10,
                                                                         "updRecvTm": t}})[1]
        self.assertEqual(O.apply_update(known, mk("open", 0, 1))[0], 0)
        self.assertEqual(O.apply_update(known, mk("open", 4, 2))[0], 4)
        self.assertEqual(O.apply_update(known, mk("open", 4, 2))[0], 0)          # the same update again
        self.assertEqual(O.apply_update(known, mk("open", 2, 1))[0], 0)          # an older update, late
        self.assertEqual(O.apply_update(known, mk("complete", 10, 5))[0], 6)     # filled after a cancel request
        self.assertEqual(D.stream_message({"type": "position", "data": {"x": 1}})[0], "position")

    def test_positions_reconcile_and_the_protective_stop_warning(self):
        pos = D.positions({"data": [{"trdSym": "RELIANCE-EQ", "flBuyQty": "10", "flSellQty": "4"},
                                    {"trdSym": "TCS-EQ", "flBuyQty": "5", "flSellQty": "5"}]})
        self.assertEqual(pos, {"RELIANCE-EQ": 6})
        self.assertEqual(O.reconcile({"RELIANCE-EQ": 6}, pos), [])
        self.assertEqual(O.reconcile({"RELIANCE-EQ": 10}, pos), [{"symbol": "RELIANCE-EQ", "paper": 10, "broker": 6}])
        r, warn = D.protective_stop("POS-1", "RELIANCE-EQ", "nse_cm", 6, 2400.0, "CNC")
        self.assertEqual(D.jdata_place(r)["pt"], "SL-M")
        self.assertTrue(any("overnight" in w for w in warn))

    def test_the_dry_run_router_sends_nothing(self):
        r = D.DryRunRouter()
        a = r.submit(req())
        self.assertEqual(a.status, "dry_run")
        self.assertEqual(r.cancel("123").request["path"], "/quick/order/cancel")
        j = json.loads(r.modify("123", req(token="2885")).request["form"]["jData"])
        self.assertEqual((j["no"], j["tk"], j["vd"]), ("123", "2885", "DAY"))
        self.assertEqual(len(r.log), 3)

    def test_the_dry_run_module_has_no_network_code(self):
        src = (ROOT / "india_quant" / "broker" / "kotak" / "dryrun.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        imported = {n.names[0].name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import)}
        imported |= {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        for net in ("urllib", "http", "httpx", "requests", "socket", "websockets", "websocket", "aiohttp", "ssl"):
            self.assertNotIn(net, imported)
        import re
        for call in (r"urlopen", r"(?<![A-Za-z_])connect[(]", r"[.]send[(]", r"(?<![A-Za-z])Request[(]"):
            self.assertIsNone(re.search(call, src), call)
        from india_quant import safety
        self.assertFalse(safety.LIVE_TRADING_ENABLED)

    def test_no_engine_or_intraday_module_imports_an_order_router(self):
        for pkg in ("engine", "intraday", "live", "paper"):
            for p in (ROOT / "india_quant" / pkg).rglob("*.py"):
                text = p.read_text(encoding="utf-8")
                self.assertNotIn("dryrun", text, p)
                self.assertNotIn("broker.orders", text, p)


if __name__ == "__main__":
    unittest.main()


class IndexSubscriptionStatus(unittest.TestCase):
    """16 Nov 2026 live: the index subscriptions read 'acknowledged, no tick' while their ticks arrived, because the
    status looked them up by the scrip master's trading symbol ('NIFTY 50-IN') instead of the index name ('NIFTY 50')
    the ticks are filed under."""

    def test_an_index_subscription_finds_its_ticks(self):
        from types import SimpleNamespace
        from india_quant.intraday.runtime import InstrumentMaster, IntradayRuntime
        m = InstrumentMaster(symbols={"nse_cm|Nifty 50": "NIFTY 50-IN", "nse_cm|2885": "RELIANCE"})
        m.add_meta({"indices": [{"key": "nse_cm|Nifty 50", "symbol": "NIFTY 50"}]})
        fake = SimpleNamespace(master=m)
        self.assertEqual(IntradayRuntime._sub_symbol(fake, "nse_cm|Nifty 50"), "NIFTY 50")
        self.assertEqual(IntradayRuntime._sub_symbol(fake, "nse_cm|2885"), "RELIANCE")
