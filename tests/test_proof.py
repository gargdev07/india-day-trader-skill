"""The proof and validation campaign (docs/PROOF_AND_VALIDATION_REPORT.md): regressions for every defect it found, protocol
boundaries, instrument-master variants, pipeline proofs (live path = replay path, an independent candle oracle, no look-
ahead), paper execution scenarios, strategy safety, and the crash-injection matrix. Offline only."""

import asyncio
import copy
import datetime as dt
import io
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

from india_quant import calendar as cal
from india_quant.broker import feed as F
from india_quant.broker import journal as J
from india_quant.broker import orders as O
from india_quant.broker.kotak import dryrun as D
from india_quant.broker.kotak import instruments as I
from india_quant.broker.kotak import protocol as P
from india_quant.broker.kotak import feed as KF
from india_quant.engine.engine import Engine, SimClock, load_config
from india_quant.engine.models import MarketEvent, Signal
from india_quant.intraday import fixtures as FX
from india_quant.intraday import proof as PR
from india_quant.intraday import strategies as S
from india_quant.intraday.candles import CandleBuilder
from india_quant.intraday.runtime import InstrumentMaster, IntradayRuntime, load_intraday_config
from india_quant.intraday.ticks import TickValidator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import test_intraday as TI          # noqa: E402
import test_market_feed as TM       # noqa: E402

IST = cal.ist()
D1, D2 = dt.date(2026, 11, 16), dt.date(2026, 11, 17)


def at(h, m, s=0.0, d=D1):
    return dt.datetime.combine(d, dt.time(h, m), IST) + dt.timedelta(seconds=s)


# ---------------------------------------------------------------- regressions: defects this campaign found

class Regressions(unittest.TestCase):
    def test_R1_next_day_cumulative_volume_is_not_out_of_order(self):
        v = TickValidator()
        v.check(TI.tick(ex=at(15, 29), vol=5_000_000))
        t = v.check(TI.tick(ex=at(9, 15, 5, d=D2), vol=1_000))
        self.assertEqual((t.status, t.trade), ("accepted", True))
        self.assertEqual(v.check(TI.tick(ex=at(9, 15, 6, d=D2), vol=900)).reason.split(":")[0], "out of order")  # same day

    def test_R2_next_day_candle_volume_uses_that_days_baseline(self):
        b = CandleBuilder(("1m",), 2.0, TI.REGULAR)
        TI.trade(b, "AAA", at(9, 14, 50), 99.0, 1000)
        TI.trade(b, "AAA", at(9, 15, 5), 100.0, 1100)
        b.finish(at(15, 30))
        TI.trade(b, "AAA", at(9, 15, 5, d=D2), 100.0, 300)
        TI.trade(b, "AAA", at(9, 15, 30, d=D2), 100.0, 500)
        self.assertEqual(b.finish(at(15, 30, d=D2))[0].volume, 500)

    def test_R3_a_partial_update_packet_is_refused_not_misread(self):
        pk = bytearray(TM.mini(2885, TM.T0, 250000))
        pk[8] = 4
        ticks, problems = P.decode_frame(bytes(pk), {1: 100}, 1)
        self.assertEqual(ticks, [])
        self.assertIn("bitmask_length 4", problems[0])

    def test_R4_unknown_server_messages_never_journal_a_secret(self):
        srv = TM.FakeServer([[json.dumps({"message_code": 9999, "echo": "sid=%s token=%s" % (TM.SECRET_SID, TM.SECRET_TOKEN)}),
                              "not json %s" % TM.SECRET_SID, "STOP"]])
        entries = []
        TM.run_feed(srv, [TM.REL], entries)
        texts = json.dumps([d for k, d in entries if k == "t"])
        for secret in (TM.SECRET_SID, TM.SECRET_TOKEN, TM.SECRET_ACCESS):
            self.assertNotIn(secret, texts)
        self.assertIn("sid=***", texts)

    def test_R4b_an_auth_failure_message_is_redacted_everywhere(self):
        srv = TM.FakeServer([[]], auth_replies=[{"message_code": 1120, "message": "bad sid %s" % TM.SECRET_SID}])
        s = TM.ok_login()[0]
        entries = []
        f, reason = TM.run_feed(srv, [TM.REL], entries, session=s)
        self.assertNotIn(TM.SECRET_SID, json.dumps([d for k, d in entries if not isinstance(d, bytes)]) + reason + s.invalid_reason)

    def test_R5_modify_sends_the_instrument_token(self):
        r = D.DryRunRouter()
        with self.assertRaises(D.DryRunError):
            r.modify("1", O.OrderRequest("ORD-1", "RELIANCE-EQ", "nse_cm", "BUY", 1, "LIMIT", "MIS", price=2500.0))
        j = json.loads(r.modify("1", O.OrderRequest("ORD-1", "RELIANCE-EQ", "nse_cm", "BUY", 1, "LIMIT", "MIS", price=2500.0,
                                                    token="2885")).request["form"]["jData"])
        self.assertEqual(j["tk"], "2885")

    def test_R6_prices_must_be_on_the_tick_grid_and_caps_round_inward(self):
        with self.assertRaises(D.DryRunError):
            D.jdata_place(O.OrderRequest("O", "X-EQ", "nse_cm", "BUY", 1, "LIMIT", "MIS", price=2500.013))
        with self.assertRaises(D.DryRunError):
            D.jdata_place(O.OrderRequest("O", "X-EQ", "nse_cm", "SELL", 1, "STOP", "MIS", trigger=2400.003))
        buy = D.jdata_place(O.OrderRequest("O", "X-EQ", "nse_cm", "BUY", 1, "MARKET", "MIS", ltp=1003.37), protection_pct=0.5)
        sell = D.jdata_place(O.OrderRequest("O", "X-EQ", "nse_cm", "SELL", 1, "MARKET", "MIS", ltp=1003.37), protection_pct=0.5)
        self.assertLessEqual(float(buy["pr"]), 1003.37 * 1.005)                      # never beyond the cap
        self.assertGreaterEqual(float(sell["pr"]), 1003.37 * 0.995)
        self.assertEqual(D.jdata_place(O.OrderRequest("O", "X-EQ", "nse_cm", "BUY", 1, "MARKET", "MIS", ltp=1000.0))["pr"], "1005.00")

    def test_R7_a_tag_is_submitted_once_and_released_only_when_the_book_lacks_it(self):
        r = D.DryRunRouter()
        q = O.OrderRequest("ORD-3", "RELIANCE-EQ", "nse_cm", "BUY", 1, "LIMIT", "MIS", price=2500.0)
        self.assertEqual(r.submit(q).status, "dry_run")
        again = r.submit(q)
        self.assertEqual(again.status, "rejected")
        self.assertIn("duplicate", again.message)
        in_book = [O.BrokerOrderEvent("9", "working", 0, tag=q.tag)]
        self.assertFalse(r.release(q, in_book))                                      # the broker has it: never resend
        self.assertEqual(r.submit(q).status, "rejected")
        self.assertFalse(r.release(q, None))                                          # no order book: cannot tell
        lookalike = [O.BrokerOrderEvent("8", "working", 0, qty=1, tag=None, symbol="RELIANCE-EQ", side="BUY")]
        self.assertFalse(r.release(q, lookalike))                                     # tag not verified: ambiguous
        self.assertTrue(r.release(q, lookalike, tag_verified=True))                   # a verified tag would settle it
        self.assertEqual(r.submit(q).status, "dry_run")
        self.assertTrue(r.release(q, []))                                             # not at the broker: may resend
        self.assertEqual(r.submit(q).status, "dry_run")
        self.assertEqual(len(r.log), 3)

    def test_order_validation_lots_freeze_segment_and_instrument_tick(self):
        mk = lambda **k: O.OrderRequest(**dict(dict(order_id="O", symbol="X-EQ", segment="nse_cm", side="BUY", qty=10,
                                                    order_type="LIMIT", product="MIS", price=100.0), **k))
        for bad in (dict(qty=10.0), dict(qty=True), dict(qty=0), dict(qty=75, lot_size=50), dict(qty=2000, freeze_qty=1800),
                    dict(segment="nse_xx"), dict(symbol=""), dict(price=100.03, tick=0.05), dict(validity="GTC")):
            with self.assertRaises(D.DryRunError, msg=str(bad)):
                D.jdata_place(mk(**bad))
        self.assertEqual(D.jdata_place(mk(qty=100, lot_size=50, freeze_qty=1800, price=100.05, tick=0.05))["qt"], "100")

    def test_an_unknown_outcome_is_looked_up_never_blindly_retried(self):
        q = O.OrderRequest("ORD-9", "RELIANCE-EQ", "nse_cm", "BUY", 5, "LIMIT", "MIS", price=2500.0)
        self.assertEqual(D.parse_ack(None, None, q.tag).status, O.UNKNOWN)          # a timeout
        self.assertEqual(D.parse_ack(504, {}, q.tag).status, O.UNKNOWN)
        self.assertEqual(D.parse_ack(200, {"stat": "Ok", "nOrdNo": "77"}, q.tag).message, "accepted (not filled)")
        found = [O.BrokerOrderEvent("77", "filled", 5, qty=5, tag=q.tag, symbol="RELIANCE-EQ", side="BUY")]
        self.assertEqual(O.lookup_unknown(q, found)[0], O.FOUND)
        other = [O.BrokerOrderEvent("70", "working", 0, qty=9, tag="IQother", symbol="RELIANCE-EQ", side="BUY")]
        self.assertEqual(O.lookup_unknown(q, other)[0], O.ABSENT)                    # a different order: not a candidate
        self.assertEqual(O.lookup_unknown(q, None)[0], O.AMBIGUOUS)

    def test_R8_a_restart_rebuilds_the_brokers_quotes_and_never_duplicates_a_candle(self):
        out = Path(tempfile.mkdtemp())
        feed = out / "feed"
        paths = FX.write_recording(feed)
        name, setup = PR.injection_points()[3]                     # killed right after the 09:21 candle is stored
        rt = PR._rt(out / "h", feed)
        rt.start(FX.at(9, 10))
        with self.assertRaises(PR.Killed):
            with setup(rt):
                rt.replay(paths)
        rt.close()
        rt = PR._full(out / "h", feed, paths, FX.at(9, 22, 3))
        entry = [o for o in rt.engine.state.orders.values() if o.instrument_id == "TESTCO" and o.role == "entry"][0]
        self.assertEqual((entry.state, entry.avg_price), ("FILLED", 100.89))          # as in the uninterrupted run
        lines = (out / "h" / "candles" / ("%s.jsonl" % D1)).read_text(encoding="utf-8").splitlines()
        keys = [json.loads(x)["key"] for x in lines]
        self.assertEqual(len(keys), len(set(keys)))
        rt.close()

    def test_R9_an_open_position_without_quotes_is_never_healthy(self):
        feed = Path(tempfile.mkdtemp())
        paths = FX.write_recording(feed)
        rt = IntradayRuntime(tempfile.mkdtemp(), InstrumentMaster.from_journal_home(feed, D1))
        rt.start(FX.at(9, 10))
        rt.begin_file(paths[1].name, D1.isoformat())
        rt.replay(paths[:1])
        for e in J.scan(paths[1], []):
            if e["t"] >= FX.OUTAGE[0].timestamp() * 1e9:
                break
            rt.feed(e["k"], e["t"], e["d"], {"file": paths[1].name, "line": e["n"]})
        rt.now = FX.OUTAGE[0] + dt.timedelta(seconds=80)                             # 80 s into the outage, no print
        t = rt.telemetry()
        self.assertIn("TESTTHIN", t["paper"]["positions_without_fresh_quote"])
        self.assertEqual(t["health"]["status"], "degraded")
        stop = [o for o in rt.engine.state.orders.values() if o.instrument_id == "TESTTHIN" and o.condition == "stop"][0]
        self.assertEqual(stop.state, "SUBMITTED")                                   # the protective stop is not abandoned
        rt.close()


# ---------------------------------------------------------------- protocol boundaries

class ProtocolBoundaries(unittest.TestCase):
    def test_every_packet_one_byte_short_is_a_problem(self):
        b = bytearray(9)
        TM._header(b, 9, 6511, 1, 0)
        for name, pkt in (("index", TM.index_pkt(26000, 2450025, "Nifty 50", TM.T0)), ("mini", TM.mini(1, TM.T0, 100)),
                          ("picture", TM.picture(1, TM.T0, 100000)), ("status", TM.status_pkt(1))):
            short = bytearray(pkt[:-1] if name != "picture" else pkt[:143])
            struct.pack_into("<H", short, 0, len(short))
            ticks, problems = P.decode_frame(bytes(short), {1: 100}, 1)
            self.assertEqual(ticks, [], name)
            self.assertTrue(problems, name)
            ok, none = P.decode_frame(pkt, {1: 100}, 1)
            self.assertEqual((len(ok), none), (1, []), name)

    def test_depth_levels_2_and_16_use_the_counts(self):
        for level in (2, 16):
            t = P.decode_packet(TM.picture(1, TM.T0, 100000, level=level, bids=[(99900, 5, 1), (99800, 6, 1)],
                                           asks=[(100100, 7, 1)]), {1: 100}, 1)
            self.assertEqual((len(t.depth["buy"]), len(t.depth["sell"]), t.level), (2, 1, level))

    def test_frame_splitting_edges(self):
        self.assertEqual(P.split_batch(b""), ([], b""))
        self.assertEqual(P.split_batch(b"\x05"), ([], b"\x05"))
        bad = struct.pack("<H", 4) + b"\x00" * 10                                     # a length below the header
        self.assertEqual(P.split_batch(bad)[0], [])
        long_ = struct.pack("<H", 500) + b"\x00" * 20                                 # a length past the frame
        self.assertEqual(P.split_batch(long_)[0], [])
        b = bytearray(9)
        TM._header(b, 9, 6511, 1, 0)
        ticks, problems = P.decode_frame(bytes(b) + TM.mini(1, TM.T0, 100) + bytes(b), {}, 1)
        self.assertEqual([t.kind for t in ticks], ["market_status", "quote", "market_status"])

    def test_scaling_unusual_text_and_unknown_status(self):
        t = P.decode_packet(TM.mini(1, TM.T0, 12345678, exch=3), {3: 10000000}, 1)
        self.assertAlmostEqual(t.ltp, 1.2345678)
        pk = bytearray(TM.index_pkt(26000, 100, "x", TM.T0))
        pk[66:70] = b"\xff\xfe\x00\x00"
        self.assertIsNotNone(P.decode_packet(bytes(pk), {}, 1))                       # undecodable name: replaced
        st = bytearray(TM.status_pkt(1))
        struct.pack_into("<H", st, 9, 77)
        self.assertEqual(P.decode_packet(bytes(st), {}, 1).status, "OPEN")            # unknown code: the wire text

    def test_the_socket_asks_the_websocket_layer_for_pings(self):
        seen = {}

        async def connector(url, **kw):
            seen.update(kw)
            raise OSError("stop here")

        async def go():
            f = KF.KotakFeed(TM.ok_login()[0], lambda *a: None, connector=connector, backoff=(0,))
            stop = asyncio.Event()
            asyncio.get_running_loop().call_later(0.2, stop.set)
            await f.run(stop)
        asyncio.run(go())
        self.assertEqual((seen["ping_interval"], seen["ping_timeout"]), (20.0, 20.0))

    def test_malformed_text_is_journaled_as_invalid_without_crashing(self):
        srv = TM.FakeServer([["{not json", TM.mini(2885, TM.T0, 1), "STOP"]])
        entries = []
        TM.run_feed(srv, [TM.REL], entries)
        self.assertIn("invalid", [d.get("type") for k, d in entries if k == "t"])
        self.assertEqual([k for k, _ in entries].count("b"), 1)


# ---------------------------------------------------------------- instrument master variants

class ScripMaster(unittest.TestCase):
    def write(self, text, name="nse_cm-v1.csv"):
        p = Path(tempfile.mkdtemp()) / name
        p.write_bytes(text.encode("utf-8"))
        return p

    def test_bom_spaces_semicolons_reordered_and_extra_columns(self):
        p = self.write("﻿ pTrdSymbol ; ,lLotSize,pSymbol;,pGroup,pSymbolName,extra\nRELIANCE-EQ,1,2885,EQ,RELIANCE,x\n")
        refs, problems = I.resolve(p, ["RELIANCE"])
        self.assertEqual(([(r.token, r.symbol) for r in refs], problems), ([("2885", "RELIANCE")], {}))

    def test_series_duplicates_and_empty_files(self):
        p = self.write("pSymbol,pTrdSymbol,pSymbolName,pGroup\n"
                       "1,AAA-EQ,AAA,EQ\n1,AAA-EQ,AAA,EQ\n"                       # the same row twice: one token
                       "2,AAA-BE,AAA,BE\n"                                          # its BE series is not EQ
                       "3,BBB-BE,BBB,BE\n")                                         # only a BE series
        refs, problems = I.resolve(p, ["AAA", "BBB"])
        self.assertEqual([(r.token, r.symbol) for r in refs], [("1", "AAA")])
        self.assertIn("not in the scrip master", problems["BBB"])
        with self.assertRaises(I.ScripMasterError):
            I.resolve(self.write(""), ["AAA"])
        self.assertEqual(I.resolve(self.write("pSymbol,pTrdSymbol\n"), ["AAA"])[1], {"AAA": "not in the scrip master as nse_cm series EQ"})

    def test_a_changed_file_resolves_from_the_file_given(self):
        a = self.write("pSymbol,pTrdSymbol\n1,AAA-EQ\n")
        b = self.write("pSymbol,pTrdSymbol\n7,AAA-EQ\n")
        self.assertEqual((I.resolve(a, ["AAA"])[0][0].token, I.resolve(b, ["AAA"])[0][0].token), ("1", "7"))

    def test_an_etf_resolves_to_its_token_and_the_universe_classifies_it_etf(self):
        # the scrip master only maps symbol -> token; the class comes from NSE's ISIN (broker.universe), so an ETF in the
        # EQ series is recorded but never eligible for an equity-stock strategy
        from india_quant.broker import universe as U
        p = self.write("pSymbol,pTrdSymbol,pGroup\n9,LIQUIDBEES-EQ,EQ\n")
        refs, problems = I.resolve(p, ["LIQUIDBEES"])
        self.assertEqual(refs[0].token, "9")
        ref = U.Reference([{"symbol": "LIQUIDBEES", "series": "EQ", "isins": "INF732E01037", "last": dt.date(2026, 11, 13)}])
        u = U.build(["LIQUIDBEES"], refs, problems, ref)
        self.assertEqual(u["instruments"]["nse_cm|9"]["class"], U.ETF)
        self.assertEqual(u["eligible"], [])
        self.assertIn("ETF", u["excluded"]["LIQUIDBEES"])


# ---------------------------------------------------------------- the pipeline

class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.feed = Path(tempfile.mkdtemp())
        cls.paths = FX.write_recording(cls.feed)
        cls.home = Path(tempfile.mkdtemp())
        cls.rt = PR._full(cls.home, cls.feed, cls.paths, FX.at(9, 10))

    @classmethod
    def tearDownClass(cls):
        cls.rt.close()

    def test_an_independent_oracle_rebuilds_every_candle_exactly(self):
        r = PR.candle_oracle(self.home)
        self.assertEqual(r["differences"], [])
        self.assertGreater(r["candles_compared"], 100)

    def test_no_strategy_ever_sees_an_open_candle(self):
        grace = dt.timedelta(seconds=load_intraday_config()["candles"]["grace_seconds"])
        n = 0
        for e in self.rt.engine.broker.ledger.events("engine_market_event"):
            p = e["payload"]
            if p.get("event_kind") != "CANDLE":
                continue
            start = dt.datetime.fromisoformat(p["event_id"].split("|", 3)[3])
            end = start + dt.timedelta(minutes={"1m": 1, "5m": 5, "15m": 15}[p["timeframe"]])
            self.assertGreaterEqual(dt.datetime.fromisoformat(p["ts"]), end, p["event_id"])
            n += 1
        self.assertGreater(n, 100)

    def test_index_candles_are_stored_but_never_reach_the_engine(self):
        stored = [k for k in self.rt.store.known if "|NIFTY 50|" in k]
        self.assertTrue(stored)
        for e in self.rt.engine.broker.ledger.events("engine_market_event"):
            self.assertNotEqual(e["payload"]["instrument_id"], "NIFTY 50")

    def test_every_fill_pays_costs_and_every_signal_says_its_data_quality(self):
        fills = list(self.rt.engine.broker.ledger.events("fill"))
        self.assertTrue(fills and all(f["payload"]["costs"] > 0 for f in fills))
        for s in self.rt.engine.state.signals.values():
            self.assertIn(s.get("data_quality"), ("ok",))
            self.assertIsNotNone(s.get("price"))

    def test_the_live_path_and_the_replay_path_give_the_same_ledger(self):
        """The recorder with the runtime as its sink (live) against a replay of the journal it wrote: the same ledger."""
        from india_quant.broker.kotak.recorder import Recorder
        frames = [(r, b) for r, b in FX._frames() if r < FX.at(9, 30)]
        clock = {"ns": int(FX.at(9, 10).timestamp() * 1e9)}

        class Conn:
            def __init__(self):
                self.q = asyncio.Queue()
                self.sent = []

            async def send(self, text):
                self.sent.append(text)
                if json.loads(text).get("format") == "native_batch":
                    await self.q.put(json.dumps({"message_code": 1117, "exchanges": {"nse_cm": {"divider": 100}}}))
                    await self.q.put(json.dumps({"message_code": 1109, "error_code": 0, "description": "SUBSCRIBED",
                                                 "trading_symbols": {"nse_cm|90001": "TESTCO-EQ", "nse_cm|90002": "TESTTHIN-EQ"}}))
                    for r, b in frames:
                        await self.q.put((r, b))
                    await self.q.put("STOP")

            async def recv(self):
                item = await self.q.get()
                if item == "STOP":
                    stopper.set()
                    await asyncio.sleep(3600)
                if isinstance(item, tuple):
                    clock["ns"] = int(item[0].timestamp() * 1e9)
                    return item[1]
                return item

            async def close(self):
                pass

        async def connector(url, **kw):
            return Conn()
        feed_home, live_home = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        universe = {"instruments": {"nse_cm|%d" % FX.TOKENS[s]: {"symbol": s, "class": "EQUITY", "reason": "synthetic fixture"}
                                    for s in FX.TOKENS}}
        master = InstrumentMaster(symbols={"nse_cm|90001": "TESTCO", "nse_cm|90002": "TESTTHIN"})
        master.add_universe(universe["instruments"])
        live = IntradayRuntime(live_home, master, source="replay")
        live.start(FX.at(9, 10))
        state = {"file": None}

        def sink(kind, recv_ns, data, source):
            if state["file"] != source["file"]:
                live.begin_file(source["file"], D1.isoformat())
                state["file"] = source["file"]
            live.feed(kind, recv_ns, data, source)
        rec = Recorder(feed_home, TM.ok_login(clock=lambda: FX.at(9, 10).timestamp())[0],
                       [F.InstrumentRef("nse_cm", "90001", "TESTCO"), F.InstrumentRef("nse_cm", "90002", "TESTTHIN")],
                       connector=connector, clock_ns=lambda: clock["ns"], status_every=3600, sink=sink,
                       feed_kwargs={"backoff": (0,)}, universe=universe)
        orig = rec._main

        async def main_with_stop(stop):
            global stopper
            stopper = stop
            return await orig(stop)
        rec._main = main_with_stop
        rec.run()
        live.end_file()
        # the replay classifies from the journal's meta (the recorder wrote the universe there), not from memory
        replay_master = InstrumentMaster.from_journal_home(feed_home, D1)
        self.assertEqual(replay_master.classes, {"TESTCO": "EQUITY", "TESTTHIN": "EQUITY"})
        replay = IntradayRuntime(Path(tempfile.mkdtemp()), replay_master, source="replay")
        replay.start(FX.at(9, 10))
        replay.replay(J.day_files(feed_home, D1))

        def ledger(rt):
            return [(e["kind"], e["at"], {k: v for k, v in e["payload"].items() if k != "pid"}) for e in rt.engine.broker.ledger.events()]
        a, b = ledger(live), ledger(replay)
        self.assertGreater(sum(1 for x in a if x[0] == "fill"), 0)
        self.assertEqual(a, b)
        live.close()
        replay.close()


stopper = None


# ---------------------------------------------------------------- paper execution scenarios

def engine(exits=None, **risk):
    icfg = copy.deepcopy(load_intraday_config())
    if exits is not None:
        icfg["strategies"][0]["exits"] = exits
    cfg = load_config()
    cfg["risk"].update(risk)
    load, _ = S.loader(icfg, icfg["timeframes"])
    e = Engine(tempfile.mkdtemp(), cfg, SimClock(), strategy_loader=load)
    e.init_capital(100000.0, at(9, 0))
    e.start("test", now=at(9, 0))
    return e


N = {"n": 0}


def quote(e, t, last, bid=None, ask=None, size=5000, vol=None, sym="TESTCO"):
    N["n"] += 1
    bid = bid if bid is not None else round(last - 0.05, 2)
    ask = ask if ask is not None else round(last + 0.05, 2)
    ev = MarketEvent("q%d" % N["n"], "replay", sym, "QUOTE", t, last, vol if vol is not None else 1000 * N["n"], sector="TEST",
                     bid=bid if size is not None else None, ask=ask if size is not None else None,
                     bid_size=size, ask_size=size)
    return e.process(ev)


def buy(e, t, qty=10, stop=99.0, otype="MARKET", limit=None, sym="TESTCO", sid="intraday_test_breakout", test=True):
    N["n"] += 1
    ev = MarketEvent("C|1m|%s|probe%d" % (sym, N["n"]), "replay", sym, "CANDLE", t, 100.0, 10, open=100.0, high=100.0, low=100.0,
                     sector="TEST", timeframe="1m")
    e.process(ev)
    sig = Signal(sid, sym, "BUY", ev.event_id, t, "probe", stop_loss=stop, qty=qty, order_type=otype, limit_price=limit,
                 product="MIS", test=test, sector="TEST")
    return e._on_signal(sig, ev, t)


class Execution(unittest.TestCase):
    def test_a_marketable_limit_fills_capped_and_a_resting_limit_only_on_a_trade_through(self):
        e = engine()
        quote(e, at(9, 30), 100.0)
        o = buy(e, at(9, 30, 1), otype="LIMIT", limit=100.10)
        r = quote(e, at(9, 30, 5), 100.0)
        self.assertLessEqual(r["fills"][0]["price"], 100.10)
        e2 = engine()
        quote(e2, at(9, 30), 100.0, vol=1000)
        o2 = buy(e2, at(9, 30, 1), otype="LIMIT", limit=99.90)
        self.assertEqual(quote(e2, at(9, 30, 5), 99.95, vol=2000)["fills"], [])      # touched, not traded through
        r = quote(e2, at(9, 30, 10), 99.80, vol=12000)
        self.assertEqual([(f["qty"], f["price"]) for f in r["fills"]], [(10, 99.9)])
        for x in (e, e2):
            x.broker.ledger.close()

    def test_market_fills_at_the_far_side_and_a_missing_book_is_modelled_and_said(self):
        e = engine()
        quote(e, at(9, 30), 100.0)
        buy(e, at(9, 30, 1))
        f = quote(e, at(9, 30, 5), 100.0, bid=99.95, ask=100.25)["fills"][0]
        self.assertGreaterEqual(f["price"], 100.25)
        self.assertFalse(f["modelled_spread"])
        e2 = engine()
        quote(e2, at(9, 30), 100.0)
        buy(e2, at(9, 30, 1))
        f2 = quote(e2, at(9, 30, 5), 100.0, size=None)["fills"][0]                   # no bid/ask in the print
        self.assertTrue(f2["modelled_spread"])
        for x in (e, e2):
            x.broker.ledger.close()

    def test_thin_displayed_liquidity_fills_in_parts_and_none_fills_nothing(self):
        e = engine()
        quote(e, at(9, 30), 100.0)
        o = buy(e, at(9, 30, 1), qty=10)
        self.assertEqual([f["qty"] for f in quote(e, at(9, 30, 5), 100.0, size=50)["fills"]], [5])   # 10 % of 50 shown
        self.assertEqual([f["qty"] for f in quote(e, at(9, 30, 10), 100.0, size=50)["fills"]], [5])
        e2 = engine()
        quote(e2, at(9, 30), 100.0)
        buy(e2, at(9, 30, 1), qty=10)
        self.assertEqual(quote(e2, at(9, 30, 5), 100.0, size=5)["fills"], [])
        for x in (e, e2):
            x.broker.ledger.close()

    def test_a_stale_quote_refuses_new_risk(self):
        e = engine()
        quote(e, at(9, 30), 100.0)
        o = buy(e, at(9, 30, 40))                                                       # 40 s after the last print
        self.assertEqual(o.state, "REJECTED")
        self.assertTrue(any("stale quote" in r for r in o.reasons))
        e.broker.ledger.close()

    def test_an_outage_keeps_the_stop_and_a_gap_through_it_fills_at_the_worse_price(self):
        e = engine()
        quote(e, at(9, 30), 100.0)
        buy(e, at(9, 30, 1), stop=99.0)
        quote(e, at(9, 30, 5), 100.0)
        quote(e, at(9, 30, 10), 100.1)                                                 # the exit manager places the stop
        stop = [o for o in e.state.orders.values() if o.condition == "stop"][0]
        self.assertEqual(stop.state, "SUBMITTED")
        refused = buy(e, at(9, 33), sym="TESTTHIN")                                    # 3 minutes of silence: no new risk
        self.assertEqual(refused.state, "REJECTED")
        self.assertEqual(stop.state, "SUBMITTED")                                      # nor is the stop abandoned
        r = quote(e, at(9, 33, 5), 97.0, bid=96.95, ask=97.05)                         # resumes below the stop
        f = [x for x in r["fills"] if x["side"] == "SELL"][0]
        self.assertLess(f["price"], 99.0)
        self.assertEqual(e.broker.state.open_positions(), {})
        e.broker.ledger.close()

    def test_partial_and_time_exits(self):
        e = engine(exits={"stop_pct": None, "target_pct": None, "trail_pct": None, "max_hold_seconds": 120,
                          "partials": [{"gain_pct": 0.5, "fraction": 0.5}], "max_hold_sessions": None})
        quote(e, at(9, 30), 100.0)
        o = Signal("intraday_test_breakout", "TESTCO", "BUY", "x", at(9, 30, 1), "probe", stop_loss=99.0, qty=10, product="MIS",
                   test=True, sector="TEST", exit_spec={"partials": [{"gain_pct": 0.5, "fraction": 0.5}], "max_hold_seconds": 120})
        ev = MarketEvent("C|1m|TESTCO|x", "replay", "TESTCO", "CANDLE", at(9, 30, 1), 100.0, 10, open=100, high=100, low=100,
                         sector="TEST", timeframe="1m")
        e.process(ev)
        e._on_signal(o, ev, at(9, 30, 1))
        quote(e, at(9, 30, 5), 100.0)
        avg = e.broker.state.positions["TESTCO"]["avg"]
        quote(e, at(9, 30, 10), round(avg * 1.006, 2))                                 # the partial level
        quote(e, at(9, 30, 15), round(avg * 1.006, 2))
        self.assertEqual(e.broker.state.positions["TESTCO"]["qty"], 5)
        quote(e, at(9, 32, 30), round(avg * 1.006, 2))                                 # held 145 s: time exit
        quote(e, at(9, 32, 35), round(avg * 1.006, 2))
        conds = sorted(o.condition for o in e.state.orders.values() if o.role == "exit" and o.state == "FILLED")
        self.assertEqual(conds, ["partial-1", "time"])
        self.assertEqual(e.broker.state.open_positions(), {})
        e.broker.ledger.close()

    def test_kill_switch_cancels_entries_refuses_new_risk_and_recovers(self):
        e = engine()
        quote(e, at(9, 30), 100.0)
        o = buy(e, at(9, 30, 1), otype="LIMIT", limit=99.5, stop=99.0)                 # resting
        e.kill("probe", at(9, 30, 2))
        self.assertEqual(e.state.orders[o.order_id].state, "CANCELLED")
        quote(e, at(9, 30, 3), 100.0)
        self.assertEqual(buy(e, at(9, 30, 4)).state, "REJECTED")
        e.resume("probe over", at(9, 30, 5))
        quote(e, at(9, 30, 6), 100.0)
        self.assertEqual(buy(e, at(9, 30, 7)).state, "SUBMITTED")
        e.broker.ledger.close()

    def test_risk_limits_reject_and_a_signal_never_makes_two_orders(self):
        e = engine()
        quote(e, at(9, 30), 100.0)
        self.assertIn("over the limit 1000", buy(e, at(9, 30, 1), qty=5000).reasons[0])
        self.assertTrue(any("order value" in r for r in buy(e, at(9, 30, 2), qty=600).reasons))
        ev = MarketEvent("C|1m|TESTCO|dup", "replay", "TESTCO", "CANDLE", at(9, 30, 3), 100.0, 10, open=100, high=100, low=100,
                         sector="TEST", timeframe="1m")
        e.process(ev)
        sig = Signal("intraday_test_breakout", "TESTCO", "BUY", ev.event_id, at(9, 30, 3), "probe", stop_loss=99.0, qty=5,
                     product="MIS", test=True, sector="TEST")
        first = e._on_signal(sig, ev, at(9, 30, 3))
        n = len(e.state.orders)
        self.assertIsNone(e._on_signal(sig, ev, at(9, 30, 4)))
        self.assertEqual(len(e.state.orders), n)
        self.assertEqual(e.process(ev)["reason"], "duplicate event (already processed)")
        e.broker.ledger.close()

    def test_a_test_strategy_cannot_trade_a_real_instrument_and_an_unapproved_one_is_blocked(self):
        e = engine()
        o = buy(e, at(9, 30, 1), sym="RELIANCE")
        self.assertTrue(any("test instruments" in r for r in o.reasons))
        o2 = buy(e, at(9, 30, 2), sid="intraday_orb", test=False)
        self.assertEqual(o2.state, "REJECTED")
        self.assertIn("not active for paper trading", o2.reasons[0])
        e.broker.ledger.close()


# ---------------------------------------------------------------- the crash matrix

class CrashMatrix(unittest.TestCase):
    def test_every_injection_point_dies_and_every_invariant_holds(self):
        rep = PR.crash_matrix(tempfile.mkdtemp())
        self.assertEqual(len(rep["cases"]), 12)
        bad = {r["point"]: [k for k, v in r["invariants"].items() if not v] for r in rep["cases"] if not r["all_hold"]}
        self.assertEqual(bad, {})
        self.assertTrue(all(r["died"] for r in rep["cases"]))
        self.assertTrue(all(all(r["identical_to_uninterrupted"].values()) for r in rep["cases"]))


if __name__ == "__main__":
    unittest.main()
