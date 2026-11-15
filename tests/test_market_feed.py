"""Step 1 of the market feed: the Kotak Neo market-data recorder. Offline only: no network, no credentials.

Test packets are built byte by byte at the offsets of Kotak's websocket.md (not with the decoder's own struct formats), so
the decoder is checked against the documentation rather than against itself.
"""

import asyncio
import datetime as dt
import io
import json
import re
import struct
import tempfile
import unittest
import urllib.error
from pathlib import Path

from india_quant import calendar as cal
from india_quant.broker import feed as F
from india_quant.broker import journal as J
from india_quant.broker.kotak import feed as KF
from india_quant.broker.kotak import instruments as I
from india_quant.broker.kotak import protocol as P
from india_quant.broker.kotak import report as R
from india_quant.broker.kotak.recorder import Recorder
from india_quant.broker.kotak.session import KotakLoginError, KotakSession

ROOT = Path(__file__).resolve().parents[1]
IST = cal.ist()
T0 = int(dt.datetime(2026, 11, 16, 10, 0, tzinfo=IST).timestamp())      # a Monday session, 10:00 IST, epoch seconds
SECRET_TOKEN, SECRET_SID, SECRET_ACCESS, SECRET_MPIN = "tok-SECRET-123", "sid-SECRET-456", "acc-SECRET-789", "991177"


# ---------------------------------------------------------------- packets at the documented offsets

def _header(buf, length, code, exch, level):
    struct.pack_into("<H", buf, 0, length)
    struct.pack_into("<H", buf, 2, code)
    struct.pack_into("<b", buf, 4, exch)
    struct.pack_into("<B", buf, 5, level)


def mini(token, ltt, ltp, ltq=10, close=0, exch=1):
    b = bytearray(54)
    _header(b, 54, 7208, exch, 1)
    struct.pack_into("<I", b, 9, token)
    struct.pack_into("<q", b, 13, ltt)
    struct.pack_into("<I", b, 21, ltp)
    struct.pack_into("<q", b, 25, ltq)
    struct.pack_into("<I", b, 33, close)
    struct.pack_into("<i", b, 37, 150)          # 1.50 %
    struct.pack_into("<i", b, 41, 1234)
    struct.pack_into("<I", b, 45, 1)
    struct.pack_into("<B", b, 49, 2)
    return bytes(b)


def picture(token, ltt, ltp, level=4, vol=1000, bids=((99900, 5, 2),), asks=((100100, 7, 3),), rows_written=None, exch=1,
            counts=None):
    nb, ns = counts or (len(bids), len(asks))
    rows = list(bids) + list(asks)
    rows = rows if rows_written is None else rows[:rows_written]
    n = 144 + 16 * len(rows)
    b = bytearray(n)
    _header(b, n, 7208, exch, level)
    struct.pack_into("<I", b, 9, token)
    struct.pack_into("<q", b, 13, 500)          # total buy qty
    struct.pack_into("<q", b, 21, 600)          # total sell qty
    struct.pack_into("<q", b, 29, vol)
    struct.pack_into("<q", b, 37, ltt)
    struct.pack_into("<q", b, 45, ltt + 1)
    for off, v in ((53, 99000), (57, 98000), (61, 101000), (65, 98500), (69, ltp)):
        struct.pack_into("<I", b, off, v)
    struct.pack_into("<q", b, 73, 3)
    struct.pack_into("<I", b, 81, 99800)
    struct.pack_into("<I", b, 89, nb)
    struct.pack_into("<I", b, 93, ns)
    struct.pack_into("<i", b, 99, -25)
    struct.pack_into("<I", b, 103, 0)
    struct.pack_into("<d", b, 107, 123456789.0)
    struct.pack_into("<i", b, 115, -250)
    struct.pack_into("<I", b, 119, 110000)
    struct.pack_into("<I", b, 123, 90000)
    struct.pack_into("<I", b, 135, 1)
    struct.pack_into("<B", b, 139, 2)
    for i, (p, q, o) in enumerate(rows):
        struct.pack_into("<q", b, 144 + 16 * i, q)
        struct.pack_into("<i", b, 152 + 16 * i, p)
        struct.pack_into("<i", b, 156 + 16 * i, o)
    return bytes(b)


def index_pkt(token, value, name, ltt):
    b = bytearray(87)
    _header(b, 87, 7207, 1, 0)
    struct.pack_into("<I", b, 9, token)
    for off, v in ((13, value - 100), (17, value - 50), (21, value + 200), (25, value - 300), (29, value)):
        struct.pack_into("<i", b, off, v)
    struct.pack_into("<Q", b, 33, ltt)
    struct.pack_into("<B", b, 61, 2)
    b[66:66 + len(name)] = name.encode()
    return bytes(b)


def status_pkt(code):
    b = bytearray(16)
    _header(b, 16, 105, 1, 0)
    struct.pack_into("<H", b, 9, code)
    b[11:16] = b"OPEN\0"
    return bytes(b)


class Protocol(unittest.TestCase):
    def test_split_batch_and_truncated_tail(self):
        a, b = mini(2885, T0, 250000), picture(11536, T0, 100000)
        packets, left = P.split_batch(a + b + a[:20])
        self.assertEqual(packets, [a, b])
        self.assertEqual(len(left), 20)
        ticks, problems = P.decode_frame(a + b + a[:20], {1: 100}, 1)
        self.assertEqual(len(ticks), 2)
        self.assertEqual(problems, ["20 trailing bytes not a whole packet"])

    def test_mini_touch_line_at_documented_offsets(self):
        t = P.decode_packet(mini(2885, T0, 250050, ltq=15, close=249000), {1: 100}, 7, {"nse_cm|2885": "RELIANCE-EQ"})
        self.assertEqual((t.kind, t.segment, t.token, t.symbol), ("quote", "nse_cm", "2885", "RELIANCE-EQ"))
        self.assertEqual((t.ltp, t.last_qty, t.exchange_time_raw, t.level), (2500.5, 15, T0, 1))
        self.assertEqual(t.close, 2490.0)                       # divided (the SDK); the raw integer kept for the doc's reading
        self.assertEqual(t.extra["close_raw"], 249000)
        self.assertEqual((t.extra["net_change_pct"], t.extra["net_change"]), (1.5, 12.34))

    def test_touch_line_reads_one_bid_and_one_ask(self):
        t = P.decode_packet(picture(11536, T0, 100000, level=4, counts=(5, 5)), {1: 100}, 1)
        self.assertEqual((t.bid, t.bid_qty, t.ask, t.ask_qty), (999.0, 5, 1001.0, 7))
        self.assertEqual((t.ltp, t.volume, t.open, t.high, t.low, t.close), (1000.0, 1000, 990.0, 1010.0, 985.0, 980.0))
        self.assertEqual((t.upper_band, t.lower_band, t.update_time_raw), (1100.0, 900.0, T0 + 1))
        self.assertEqual(t.extra["traded_value"], 1234567.89)

    def test_depth_rows_and_a_short_packet(self):
        bids = [(99900 - 10 * i, 5 + i, 1) for i in range(5)]
        asks = [(100100 + 10 * i, 7 + i, 1) for i in range(5)]
        full = P.decode_packet(picture(1, T0, 100000, level=8, bids=bids, asks=asks), {1: 100}, 1)
        self.assertEqual(len(full.depth["buy"]), 5)
        self.assertEqual(full.depth["sell"][4], (1001.4, 11, 1))
        short = P.decode_packet(picture(1, T0, 100000, level=8, bids=bids, asks=asks, rows_written=7), {1: 100}, 1)
        self.assertEqual((len(short.depth["buy"]), len(short.depth["sell"]), short.extra["depth_rows_missing"]), (5, 2, 3))

    def test_divider_from_auth_and_the_default(self):
        self.assertEqual(P.decode_packet(mini(1, T0, 12345678, exch=3), {3: 10000000}, 1).ltp, 1.2345678)
        self.assertEqual(P.decode_packet(mini(1, T0, 12345), {}, 1).ltp, 123.45)          # no divider: 100

    def test_empty_book_side_is_none_not_zero(self):
        t = P.decode_packet(picture(1, T0, 100000, bids=((0, 0, 0),), asks=((100100, 7, 3),)), {1: 100}, 1)
        self.assertIsNone(t.bid)
        self.assertEqual(t.ask, 1001.0)

    def test_index_status_and_header_only_frames(self):
        t = P.decode_packet(index_pkt(26000, 2450025, "Nifty 50", T0), {1: 100}, 1)
        self.assertEqual((t.kind, t.ltp, t.symbol, t.extra["name"]), ("index", 24500.25, "Nifty 50", "Nifty 50"))
        s = P.decode_packet(status_pkt(1), {}, 1)
        self.assertEqual((s.kind, s.status_code, s.status), ("market_status", 1, "market open"))
        b = bytearray(9)
        _header(b, 9, 6521, 1, 0)
        self.assertEqual(P.decode_packet(bytes(b), {}, 1).status, "market closed")

    def test_unknown_code_is_a_problem_not_a_crash(self):
        b = bytearray(20)
        _header(b, 20, 4242, 1, 1)
        ticks, problems = P.decode_frame(bytes(b) + mini(1, T0, 100), {}, 1)
        self.assertEqual(len(ticks), 1)
        self.assertIn("unknown message code 4242", problems[0])
        ticks, problems = P.decode_frame(mini(1, T0, 100)[:30] + b"\0" * 0, {}, 1)   # a lone truncated packet
        self.assertEqual(ticks, [])

    def test_text_messages(self):
        ok = P.parse_text(json.dumps({"message_code": 1117, "format": "native_batch",
                                      "exchanges": {"nse_cm": {"divider": 100}, "cde_fo": {"divider": 10000000, "value": 3}}}))
        self.assertEqual((ok["type"], ok["dividers"]), ("auth_ok", {1: 100, 3: 10000000}))
        self.assertEqual(P.parse_text(json.dumps({"message_code": 1120, "message": "Auth failed"}))["type"], "auth_failed")
        self.assertEqual(P.parse_text(json.dumps({"message_code": 1117, "format": "native_fallback"}))["type"], "auth_failed")
        ack = P.parse_text(json.dumps({"message_code": 1109, "error_code": 0, "description": "SUBSCRIBED",
                                       "trading_symbols": {"nse_cm|2885": "RELIANCE-EQ"}}))
        self.assertEqual(ack["symbols"], {"nse_cm|2885": "RELIANCE-EQ"})
        nested = P.parse_text(json.dumps({"message_code": 1109, "data": {"nse_cm|11536": {"trading_symbols": "TCS-EQ"}}}))
        self.assertEqual(nested["symbols"], {"nse_cm|11536": "TCS-EQ"})
        self.assertEqual(P.parse_text("not json")["type"], "invalid")

    def test_control_messages(self):
        self.assertEqual(json.loads(P.subscribe_message("scrips", ["nse_cm|2885", "nse_cm|11536"])),
                         {"event": "subscribeScrips", "inputtoken": "nse_cm|2885,nse_cm|11536", "ack_symbol": True})
        self.assertEqual(json.loads(P.unsubscribe_message("lite", ["nse_cm|1"])), {"event": "unsubscribeScripsLite", "inputtoken": "nse_cm|1"})
        self.assertEqual(json.loads(P.snapshot_message("index", ["nse_cm|Nifty 50"]))["event"], "snapshotIndices")
        auth = json.loads(P.auth_message("AB123", "sid", 1))
        self.assertEqual((auth["user"], auth["auth"], auth["format"], auth["source"]), ("AB123", "sid", "native_batch", "NEOTRADEAPI"))


# ---------------------------------------------------------------- session

class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def opener_with(replies, seen):
    def op(req):
        seen.append(req)
        r = replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return FakeResp(json.dumps(r).encode())
    return op


def ok_login(clock=lambda: T0):
    seen = []
    s = KotakSession(opener=opener_with([{"data": {"token": "view", "sid": "vsid", "status": "success"}},
                                         {"data": {"token": SECRET_TOKEN, "sid": SECRET_SID, "status": "success",
                                                   "baseUrl": "https://cis.example", "feedUrl": "https://feed.example/x"}}], seen),
                     clock=clock)
    s.login(SECRET_ACCESS, "+919999999999", "AB123", "123456", SECRET_MPIN)
    return s, seen


class Session(unittest.TestCase):
    def test_two_step_login_and_what_it_sends(self):
        s, seen = ok_login()
        self.assertEqual([r.full_url for r in seen], ["https://mis.kotaksecurities.com/login/1.0/tradeApiLogin",
                                                      "https://mis.kotaksecurities.com/login/1.0/tradeApiValidate"])
        self.assertEqual(seen[0].get_header("Authorization"), SECRET_ACCESS)
        self.assertEqual(seen[0].get_header("Neo-fin-key"), "neotradeapi")
        self.assertEqual(json.loads(seen[0].data), {"mobileNumber": "+919999999999", "ucc": "AB123", "totp": "123456"})
        self.assertEqual((seen[1].get_header("Sid"), seen[1].get_header("Auth")), ("vsid", "view"))
        self.assertEqual(json.loads(seen[1].data), {"mpin": SECRET_MPIN})
        self.assertEqual((s.feed_url, s.base_url), ("wss://feed.example/x", "https://cis.example"))
        self.assertEqual(s.feed_credentials(), ("AB123", SECRET_SID))

    def test_secrets_never_in_repr_or_errors(self):
        s, _ = ok_login()
        for secret in (SECRET_TOKEN, SECRET_SID, SECRET_ACCESS, SECRET_MPIN):
            self.assertNotIn(secret, repr(s))
        bad = KotakSession(opener=opener_with([{"stat": "Not_Ok", "emsg": "Invalid TOTP", "data": None}], []))
        with self.assertRaises(KotakLoginError) as e:
            bad.login(SECRET_ACCESS, "+919999999999", "AB123", "000000", SECRET_MPIN)
        self.assertIn("Invalid TOTP", str(e.exception))
        self.assertNotIn(SECRET_ACCESS, str(e.exception))
        http = KotakSession(opener=opener_with([urllib.error.HTTPError("u", 401, "x", {}, io.BytesIO(b'{"emsg":"expired"}'))], []))
        with self.assertRaises(KotakLoginError) as e:
            http.login(SECRET_ACCESS, "+919999999999", "AB123", "000000", SECRET_MPIN)
        self.assertIn("HTTP 401 expired", str(e.exception))

    def test_missing_credentials_refused_before_any_request(self):
        seen = []
        with self.assertRaises(KotakLoginError):
            KotakSession(opener=opener_with([], seen)).login(SECRET_ACCESS, "+919999999999", "AB123", "", SECRET_MPIN)
        self.assertEqual(seen, [])

    def test_validity_ends_with_the_day_or_an_invalidation(self):
        now = {"t": T0}
        s, _ = ok_login(clock=lambda: now["t"])
        self.assertTrue(s.is_valid())
        now["t"] = T0 + 86400
        self.assertFalse(s.is_valid())
        with self.assertRaises(KotakLoginError):
            s.feed_credentials()
        now["t"] = T0
        s.invalidate("1120")
        self.assertFalse(s.is_valid())


# ---------------------------------------------------------------- the socket client against a scripted fake server

class Closed(Exception):
    pass


class FakeConn:
    """One connection: replies to the auth message, then serves `script` (frames, Closed() to drop, None to idle)."""

    def __init__(self, server, script, auth_reply):
        self.server, self.script, self.auth_reply = server, list(script), auth_reply
        self.sent, self.closed = [], False
        self.queue = asyncio.Queue()

    async def send(self, text):
        self.sent.append(text)
        if json.loads(text).get("format") == "native_batch":
            await self.queue.put(json.dumps(self.auth_reply))
            for item in self.script:
                await self.queue.put(item)

    async def recv(self):
        item = await self.queue.get()
        if isinstance(item, Exception):
            raise item
        if item == "STOP":
            self.server.stop.set()
            await asyncio.sleep(3600)
        return item

    async def close(self):
        self.closed = True


class FakeServer:
    def __init__(self, scripts, auth_replies=None):
        self.scripts = list(scripts)
        self.auth_replies = auth_replies or [{"message_code": 1117, "exchanges": {"nse_cm": {"divider": 100}}}] * len(scripts)
        self.conns, self.urls = [], []
        self.stop = None

    async def connect(self, url, **kw):
        self.urls.append(url)
        if not self.scripts:
            raise OSError("server unreachable")
        c = FakeConn(self, self.scripts.pop(0), self.auth_replies[len(self.conns)])
        self.conns.append(c)
        return c


def run_feed(server, instruments, entries, session=None, **kw):
    session = session or ok_login()[0]

    async def go():
        stop = asyncio.Event()
        server.stop = stop
        f = KF.KotakFeed(session, lambda k, t, d: entries.append((k, d)), connector=server.connect, backoff=(0,), **kw)
        await f.subscribe(instruments, "scrips")
        reason = await asyncio.wait_for(f.run(stop), timeout=10)
        return f, reason
    return asyncio.run(go())


REL, TCS = F.InstrumentRef("nse_cm", "2885", "RELIANCE"), F.InstrumentRef("nse_cm", "11536", "TCS")


class Feed(unittest.TestCase):
    def test_auth_first_then_subscribe_then_frames_in_order(self):
        srv = FakeServer([[mini(2885, T0, 250000), mini(11536, T0, 350000), "STOP"]])
        entries = []
        f, reason = run_feed(srv, [REL, TCS], entries)
        self.assertEqual(reason, "stop requested")
        sent = srv.conns[0].sent
        self.assertEqual(json.loads(sent[0])["format"], "native_batch")                     # auth is the first message
        self.assertEqual(json.loads(sent[1]), {"event": "subscribeScrips", "inputtoken": "nse_cm|11536,nse_cm|2885",
                                               "ack_symbol": True})
        kinds = [k for k, _ in entries]
        self.assertEqual(kinds.count("b"), 2)
        self.assertLess(kinds.index("t"), kinds.index("x"))                                   # dividers before subscribing
        self.assertEqual(f.dividers, {1: 100})
        self.assertEqual(srv.urls, ["wss://feed.example/x"])

    def test_auth_message_is_never_journaled(self):
        srv = FakeServer([[mini(2885, T0, 250000), "STOP"]])
        entries = []
        run_feed(srv, [REL], entries)
        self.assertNotIn(SECRET_SID, json.dumps([d if not isinstance(d, bytes) else "" for _, d in entries]))

    def test_a_drop_reconnects_reauthenticates_and_resubscribes_everything(self):
        srv = FakeServer([[mini(2885, T0, 250000), Closed("connection lost")],
                          [mini(2885, T0 + 1, 250100), "STOP"]])
        entries = []
        f, reason = run_feed(srv, [REL, TCS], entries)
        self.assertEqual(len(srv.conns), 2)
        for c in srv.conns:
            self.assertEqual(json.loads(c.sent[0])["format"], "native_batch")
            self.assertEqual(json.loads(c.sent[1])["inputtoken"], "nse_cm|11536,nse_cm|2885")
        self.assertTrue(srv.conns[0].closed)
        states = [d["state"] for k, d in entries if k == "s"]
        for s in ("connected", "disconnected", "reconnecting", "subscribed", "closed"):
            self.assertIn(s, states)
        self.assertEqual(f.reconnects, 1)
        self.assertEqual([k for k, _ in entries].count("b"), 2)

    def test_an_unreachable_server_is_retried_until_stop(self):
        srv = FakeServer([])
        entries = []

        async def go():
            stop = asyncio.Event()
            s = ok_login()[0]
            f = KF.KotakFeed(s, lambda k, t, d: entries.append((k, d)), connector=srv.connect, backoff=(0,))
            asyncio.get_running_loop().call_later(0.3, stop.set)
            return await asyncio.wait_for(f.run(stop), timeout=5)
        self.assertEqual(asyncio.run(go()), "stop requested")
        self.assertGreater(len(srv.urls), 1)
        self.assertGreater([d["state"] for k, d in entries if k == "s"].count("reconnecting"), 1)

    def test_auth_failure_stops_without_retry_and_invalidates_the_session(self):
        srv = FakeServer([[], []], auth_replies=[{"message_code": 1120, "message": "Auth failed"}] * 2)
        s = ok_login()[0]
        entries = []
        f, reason = run_feed(srv, [REL], entries, session=s)
        self.assertTrue(reason.startswith("auth failed"))
        self.assertEqual(len(srv.conns), 1)
        self.assertFalse(s.is_valid())
        self.assertIn("auth_failed", [d["state"] for k, d in entries if k == "s"])

    def test_text_before_auth_and_acks_name_instruments(self):
        srv = FakeServer([[json.dumps({"message_code": 1109, "error_code": 0, "description": "SUBSCRIBED",
                                       "trading_symbols": {"nse_cm|2885": "RELIANCE-EQ"}}), mini(2885, T0, 1), "STOP"]])
        entries = []
        f, _ = run_feed(srv, [F.InstrumentRef("nse_cm", "2885")], entries)
        self.assertEqual(f.symbols["nse_cm|2885"], "RELIANCE-EQ")

    def test_subscription_limit(self):
        async def go():
            f = KF.KotakFeed(ok_login()[0], lambda *a: None)
            await f.subscribe([F.InstrumentRef("nse_cm", str(i)) for i in range(3000)], "lite")
            await f.subscribe([F.InstrumentRef("nse_cm", "5")], "lite")        # already counted: no change
            with self.assertRaises(KF.SubscriptionLimit):
                await f.subscribe([F.InstrumentRef("nse_cm", "x")], "lite")
            self.assertEqual(len(f.wanted), 3000)
        asyncio.run(go())

    def test_silence_is_reported_once_per_stretch(self):
        srv = FakeServer([[mini(2885, T0, 1)]])
        entries = []

        async def go():
            stop = asyncio.Event()
            srv.stop = stop
            f = KF.KotakFeed(ok_login()[0], lambda k, t, d: entries.append((k, d)), connector=srv.connect, backoff=(0,),
                             silence_seconds=0.3)
            await f.subscribe([REL], "scrips")
            asyncio.get_running_loop().call_later(2.0, stop.set)
            return await f.run(stop)
        asyncio.run(go())
        self.assertEqual([d["state"] for k, d in entries if k == "s"].count("silent"), 1)


# ---------------------------------------------------------------- journal

class Journal(unittest.TestCase):
    def test_round_trip_and_a_partial_last_line(self):
        home = tempfile.mkdtemp()
        clock = lambda: T0 * 10 ** 9
        w = J.JournalWriter(home, clock_ns=clock)
        w.write("b", 5, b"\x00\x01binary\xff")
        w.write("t", 6, {"type": "ack"})
        w.write("s", 7, {"state": "connected"})
        w.close()
        w2 = J.JournalWriter(home, clock_ns=clock)                     # a second run the same second: its own file
        self.assertNotEqual(w.path, w2.path)
        w2.close()
        with open(w.path, "a", encoding="utf-8") as fh:
            fh.write('{"n": 4, "t": 8, "k": "b", "d": "AAA')            # a crash mid-write
        entries, problems = J.read(w.path)
        self.assertEqual([e["d"] for e in entries[:1]], [b"\x00\x01binary\xff"])
        self.assertEqual(len(entries), 3)
        self.assertIn("last line (partial write)", problems[0])
        self.assertEqual(len(J.day_files(home, dt.date(2026, 11, 16))), 2)

    def test_closed_journal_refuses_writes(self):
        w = J.JournalWriter(tempfile.mkdtemp())
        w.close()
        with self.assertRaises(J.JournalError):
            w.write("s", 1, {})


# ---------------------------------------------------------------- report and calibration

def recorded_day(frames, home=None):
    home = home or tempfile.mkdtemp()
    w = J.JournalWriter(home, clock_ns=lambda: T0 * 10 ** 9)
    w.write("s", T0 * 10 ** 9, {"state": "connected", "detail": ""})
    w.write("t", T0 * 10 ** 9, {"type": "auth_ok", "dividers": {"1": 100}})
    w.write("t", T0 * 10 ** 9, {"type": "ack", "symbols": {"nse_cm|2885": "RELIANCE-EQ"}})
    for recv_ns, frame in frames:
        w.write("b", recv_ns, frame)
    w.close()
    return home


class Report(unittest.TestCase):
    def test_counts_duplicates_regressions_gaps_and_calibrates_seconds(self):
        ns = 10 ** 9
        frames = [((T0 + 1) * ns, picture(2885, T0, 250000)),
                  ((T0 + 2) * ns, picture(2885, T0, 250000)),               # identical content: a duplicate
                  ((T0 + 3) * ns, picture(2885, T0 + 3, 250100)),
                  ((T0 + 63) * ns, picture(2885, T0 + 2, 250200)),          # 60 s silence; exchange time goes back
                  ((T0 + 64) * ns, index_pkt(26000, 2450025, "Nifty 50", T0 + 63))]
        r = R.report(recorded_day(frames), dt.date(2026, 11, 16), now=dt.datetime(2026, 11, 16, 16, 0, tzinfo=IST))
        s = r["instruments"]["nse_cm|2885"]
        self.assertEqual((s["symbol"], s["ticks"], s["duplicates"], s["time_regressions"]), ("RELIANCE-EQ", 4, 1, 1))
        self.assertEqual(s["max_gap_s"], 60.0)
        self.assertEqual((s["low"], s["high"], s["last_price"]), (2500.0, 2502.0, 2502.0))
        self.assertEqual(r["calibration"]["last_trade_time"]["verdict"], "seconds")
        self.assertIn("Nifty 50", [v["symbol"] for v in r["instruments"].values()])
        self.assertIn("RELIANCE-EQ", R.summary_text(r))

    def test_calibration_units_and_the_ist_as_utc_case(self):
        recv = [(T0 + i) * 10 ** 9 for i in range(50)]
        self.assertEqual(R.calibrate([(r, (r // 10 ** 6) - 200) for r in recv])["verdict"], "milliseconds")
        self.assertEqual(R.calibrate([(r, r // 10 ** 9 + 19800) for r in recv])["verdict"], "seconds, IST wall clock stored as UTC")
        self.assertEqual(R.calibrate([(r, r // 10 ** 9 - 315532800) for r in recv])["verdict"], "seconds since 1980-01-01 UTC")
        self.assertEqual(R.calibrate([(r, r // 10 ** 9 - 315513000) for r in recv])["verdict"], "seconds since 1980-01-01 IST")
        self.assertTrue(R.calibrate([(r, 12345) for r in recv])["verdict"].startswith("unresolved: no candidate"))
        self.assertTrue(R.calibrate([])["verdict"].startswith("unresolved"))

    def test_report_survives_a_damaged_journal(self):
        home = recorded_day([((T0 + 1) * 10 ** 9, mini(2885, T0, 1) + b"\x05\x00")])
        f = J.day_files(home, dt.date(2026, 11, 16))[0]
        with open(f, "a", encoding="utf-8") as fh:
            fh.write("{broken")
        r = R.report(home, dt.date(2026, 11, 16))
        self.assertEqual(r["totals"]["ticks"], 1)
        self.assertEqual(len(r["journal_problems"]), 1)
        self.assertEqual(r["decode_problems"], {"2 trailing bytes not a whole packet": 1})


# ---------------------------------------------------------------- the audit's findings (2026-11-14)

DAY = dt.date(2026, 11, 16)
NS = 10 ** 9


def at(h, m, s=0):
    return int(dt.datetime(2026, 11, 16, h, m, s, tzinfo=IST).timestamp())


def with_meta(home, instruments, indices=()):
    d = Path(home) / DAY.isoformat()
    f = sorted(d.glob("frames-*.jsonl"))[0]
    f.with_suffix(".meta.json").write_text(json.dumps({
        "instruments": [{"key": k, "symbol": s} for k, s in instruments],
        "indices": [{"key": k, "symbol": s} for k, s in indices]}), encoding="utf-8")
    return home


def full_session(token, step=60, first=(9, 15, 5), last=(15, 29, 58)):
    a, b = at(*first), at(*last)
    return [(t * NS, picture(token, t, 250000 + (t - a) // step)) for t in list(range(a, b, step)) + [b]]


AFTER_CLOSE = dt.datetime(2026, 11, 16, 16, 0, tzinfo=IST)
KEYS = ["nse_cm|2885", "nse_cm|Nifty 50"]


def run_journal(home, entries, keys=KEYS, symbols=(("nse_cm|2885", "RELIANCE"),), indices=(("nse_cm|Nifty 50", "NIFTY 50"),)):
    """One recorder run as the recorder writes it: entries are (t_seconds, kind, data) in any order; the journal file is
    named after the run's first entry, and its .meta.json lists what was subscribed."""
    entries = sorted(entries, key=lambda e: e[0])
    w = J.JournalWriter(home, clock_ns=lambda: entries[0][0] * NS)
    for t, kind, data in entries:
        w.write(kind, t * NS, data)
    w.close()
    w.path.with_suffix(".meta.json").write_text(json.dumps({
        "instruments": [{"key": k, "symbol": s} for k, s in symbols],
        "indices": [{"key": k, "symbol": s} for k, s in indices], "until": "2026-11-16T15:40:00+05:30"}), encoding="utf-8")
    return w.path


def connection(t, keys=KEYS, acked=None):
    """connected, subscriptions sent, acknowledged (all requested keys unless `acked` says otherwise)."""
    acked = keys if acked is None else acked
    out = [(t, "s", {"state": "connected", "detail": ""}),
           (t, "t", {"type": "auth_ok", "dividers": {"1": 100}}),
           (t + 1, "x", json.dumps({"event": "subscribeScrips"})),
           (t + 1, "s", {"state": "subscribed", "detail": ""})]
    if acked:
        out.append((t + 2, "t", {"type": "ack", "error_code": 0, "description": "SUBSCRIBED", "keys": list(acked),
                                 "symbols": {"nse_cm|2885": "RELIANCE-EQ"}}))
    return out


def ticks(first=(9, 15, 5), last=(15, 29, 58), step=60, skip=()):
    a, b = at(*first), at(*last)
    out = []
    for t in list(range(a, b, step)) + [b]:
        if any(lo <= t < hi for lo, hi in skip):
            continue
        out.append((t, "b", picture(2885, t, 250000 + (t - a) // step)))
        out.append((t, "b", index_pkt(26000, 2450025, "Nifty 50", t)))
    return out


def ended(t, reason="until reached", until_reached=True):
    return [(t, "s", {"state": "closed", "detail": "stop requested"}),
            (t, "s", {"state": "recording_end", "detail": reason, "reason": reason, "until_reached": until_reached,
                      "until": "2026-11-16T15:40:00+05:30"})]


def drop(t, back):
    """The connection drops at t; the reconnection is subscribed `back` seconds later."""
    return [(t, "s", {"state": "disconnected", "detail": "ConnectionClosedError: no close frame"}),
            (t, "s", {"state": "reconnecting", "detail": "in 1 s"})] + connection(t + back - 1)


class Coverage(unittest.TestCase):
    def _report(self, *runs, now=AFTER_CLOSE):
        home = tempfile.mkdtemp()
        for entries in runs:
            run_journal(home, entries)
        r = R.report(home, DAY, now=now)
        return r, r["coverage"]

    def test_a_complete_session_is_complete(self):
        r, c = self._report(connection(at(9, 0)) + ticks() + ended(at(15, 40)))
        self.assertEqual(c["why_not_complete"], [])
        self.assertEqual((c["complete"], c["missing"], c["incomplete"], c["subscribed"], c["feed_down_seconds"]),
                         (True, [], {}, 2, 0))
        self.assertEqual(c["runs"][0]["end"]["reason"], "until reached")
        self.assertIn("COMPLETE (2 subscribed", R.summary_text(r))

    def test_REGRESSION_killed_shortly_before_the_end_with_the_last_tick_inside_the_threshold(self):
        # the process dies at 15:27 with no end marker: every instrument's last tick (15:26:58) is within 300 s of
        # 15:30, which alone once passed as COMPLETE
        r, c = self._report(connection(at(9, 0)) + ticks(last=(15, 26, 58)))
        self.assertEqual(c["incomplete"], {})                          # the per-instrument check alone would pass it
        self.assertFalse(c["complete"])
        self.assertTrue(any("ended without an end marker (last entry 2026-11-16T15:26:58" in w for w in c["why_not_complete"]))
        self.assertTrue(any("feed down 182 s from 15:26:58 to 15:30:00" in w for w in c["why_not_complete"]))
        self.assertTrue(c["outages"][-1]["open_ended"])
        self.assertIn("NO END MARKER", R.summary_text(r))

    def test_REGRESSION_stopped_by_hand_shortly_before_the_end(self):
        r, c = self._report(connection(at(9, 0)) + ticks(last=(15, 27, 58)) +
                            ended(at(15, 28), reason="interrupted (Ctrl+C)", until_reached=False))
        self.assertEqual(c["incomplete"], {})
        self.assertFalse(c["complete"])
        self.assertTrue(any("stopped at 15:28:00 (interrupted (Ctrl+C)) before its requested stop time 15:40" in w
                            for w in c["why_not_complete"]))

    def test_a_stop_time_before_the_close_is_not_a_session(self):
        r, c = self._report(connection(at(9, 0)) + ticks(last=(12, 0, 0)) + ended(at(12, 0)))
        self.assertFalse(c["complete"])
        self.assertTrue(any("before the 15:30 close" in w for w in c["why_not_complete"]))

    def test_a_late_start_is_feed_down_time(self):
        r, c = self._report(connection(at(9, 20)) + ticks(first=(9, 21, 0)) + ended(at(15, 40)))
        self.assertFalse(c["complete"])
        self.assertEqual(c["outages"][0]["from"][11:19], "09:15:00")
        self.assertTrue(any("feed down 301 s from 09:15:00 to 09:20:01 (recording not started)" in w for w in c["why_not_complete"]))

    def test_short_reconnects_are_listed_long_ones_are_not_complete(self):
        short = connection(at(9, 0)) + drop(at(11, 0), 10) + ticks(skip=[(at(11, 0), at(11, 0, 10))]) + ended(at(15, 40))
        r, c = self._report(short)
        self.assertTrue(c["complete"], c["why_not_complete"])
        self.assertEqual([(o["from"][11:19], o["seconds"]) for o in c["outages"]], [("11:00:00", 10.0)])
        self.assertEqual(c["connections"], 2)
        long_ = connection(at(9, 0)) + drop(at(11, 0), 120) + ticks(skip=[(at(11, 0), at(11, 2))]) + ended(at(15, 40))
        r, c = self._report(long_)
        self.assertFalse(c["complete"])
        self.assertTrue(any(w.startswith("feed down 120 s from 11:00:00 to 11:02:00 (disconnected") for w in c["why_not_complete"]))

    def test_every_connection_must_have_every_subscription_acknowledged(self):
        entries = connection(at(9, 0)) + [(at(11, 0), "s", {"state": "disconnected", "detail": "x"})] + \
            connection(at(11, 0, 4), acked=["nse_cm|2885"]) + ticks() + ended(at(15, 40))
        r, c = self._report(entries)
        self.assertFalse(c["complete"])
        self.assertEqual(c["connections_unacknowledged"], [{"connection_at": "2026-11-16T11:00:04+05:30", "not_acknowledged": ["nse_cm|Nifty 50"]}])
        self.assertTrue(any("1 of 2 subscriptions never acknowledged (nse_cm|Nifty 50)" in w for w in c["why_not_complete"]))
        r, c = self._report(connection(at(9, 0), acked=[]) + ticks() + ended(at(15, 40)))
        self.assertTrue(any("2 of 2 subscriptions never acknowledged" in w for w in c["why_not_complete"]))

    def test_a_crash_and_restart_is_never_complete_and_its_gap_is_counted(self):
        first = connection(at(9, 0)) + ticks(last=(11, 0, 0))                           # killed at 11:00, no marker
        second = connection(at(11, 0, 30)) + ticks(first=(11, 0, 35)) + ended(at(15, 40))
        r, c = self._report(first, second)
        self.assertFalse(c["complete"])
        self.assertEqual([x["end"] is None for x in c["runs"]], [True, False])
        gap = [o for o in c["outages"] if o["from"][11:19] == "11:00:00"][0]
        self.assertEqual(gap["seconds"], 31.0)
        self.assertIn("ended without an end marker", gap["cause"])
        self.assertTrue(any("ended without an end marker" in w for w in c["why_not_complete"]))

    def test_a_damaged_journal_is_not_complete(self):
        home = tempfile.mkdtemp()
        p = run_journal(home, connection(at(9, 0)) + ticks() + ended(at(15, 40)))
        text = p.read_text(encoding="utf-8").split("\n")
        text[20] = "{broken"
        p.write_text("\n".join(text), encoding="utf-8")
        c = R.report(home, DAY, now=AFTER_CLOSE)["coverage"]
        self.assertFalse(c["complete"])
        self.assertTrue(any(w.startswith("journal damaged") for w in c["why_not_complete"]))

    def test_a_subscribed_instrument_that_never_ticked_is_missing(self):
        home = with_meta(recorded_day(full_session(2885)), [("nse_cm|2885", "RELIANCE"), ("nse_cm|11536", "TCS")],
                         [("nse_cm|Nifty Bank", "NIFTY BANK")])
        r = R.report(home, DAY, now=AFTER_CLOSE)
        c = r["coverage"]
        self.assertFalse(c["complete"])
        self.assertEqual([m["key"] for m in c["missing"]], ["nse_cm|11536", "nse_cm|Nifty Bank"])
        self.assertIn("MISSING    TCS (nse_cm|11536)", R.summary_text(r))
        self.assertIn("NOT COMPLETE", R.summary_text(r))

    def test_a_session_cut_short_started_late_or_silent_is_incomplete(self):
        cut = with_meta(recorded_day(full_session(2885, last=(10, 0, 0))), [("nse_cm|2885", "RELIANCE")])
        r = R.report(cut, DAY, now=AFTER_CLOSE)
        self.assertFalse(r["coverage"]["complete"])
        self.assertEqual(r["instruments"]["nse_cm|2885"]["tail_gap_s"], 5.5 * 3600)
        self.assertIn("last tick 19800 s before 15:30", r["coverage"]["incomplete"]["RELIANCE-EQ"][0])
        late = with_meta(recorded_day(full_session(2885, first=(11, 0, 0))), [("nse_cm|2885", "RELIANCE")])
        self.assertIn("first market-hours tick 6300 s after 09:15", R.report(late, DAY, now=AFTER_CLOSE)["coverage"]["incomplete"]["RELIANCE-EQ"][0])
        hole = [f for f in full_session(2885) if not at(12, 0) <= f[0] // NS < at(12, 30)]
        r = R.report(with_meta(recorded_day(hole), [("nse_cm|2885", "RELIANCE")]), DAY, now=AFTER_CLOSE)
        self.assertIn("silent for 1860 s until 2026-11-16T12:30:05", r["coverage"]["incomplete"]["RELIANCE-EQ"][0])

    def test_pre_open_ticks_do_not_count_as_a_gap_and_a_mid_session_report_is_never_complete(self):
        frames = [(at(9, 5) * NS, picture(2885, at(9, 5), 250000))] + full_session(2885, last=(11, 0, 0))
        home = with_meta(recorded_day(frames), [("nse_cm|2885", "RELIANCE")])
        r = R.report(home, DAY, now=dt.datetime(2026, 11, 16, 11, 1, tzinfo=IST))
        s = r["instruments"]["nse_cm|2885"]
        self.assertEqual((s["lead_gap_s"], s["max_gap_s"], s["tail_gap_s"]), (5.0, 60.0, 60.0))
        self.assertEqual(r["coverage"]["incomplete"], {})
        self.assertFalse(r["coverage"]["complete"])
        self.assertIn("the session is not over: the report was run at 11:01", r["coverage"]["why_not_complete"])

    def test_without_the_subscription_list_coverage_is_never_called_complete(self):
        r = R.report(recorded_day(full_session(2885)), DAY, now=AFTER_CLOSE)
        self.assertFalse(r["coverage"]["complete"])
        self.assertIn("coverage cannot be judged", R.summary_text(r))

    def test_an_acknowledgement_that_is_not_subscribed_is_listed(self):
        home = with_meta(recorded_day(full_session(2885)), [("nse_cm|2885", "RELIANCE")])
        with open(J.day_files(home, DAY)[0], "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"n": 9999, "t": at(9, 16) * NS, "k": "t",
                                 "d": {"type": "ack", "error_code": 1009, "description": "Invalid instrument", "symbols": {}}}) + "\n")
        c = R.report(home, DAY, now=AFTER_CLOSE)["coverage"]
        self.assertEqual([(a["error_code"], a["description"]) for a in c["acks_not_subscribed"]], [(1009, "Invalid instrument")])
        self.assertFalse(c["complete"])


class AuditFixes(unittest.TestCase):
    def test_a_late_auth_reply_keeps_the_dividers_live_and_in_the_report(self):
        fx = {"cde_fo": {"divider": 10000000, "value": 3}}
        srv = FakeServer([[json.dumps({"message_code": 1117, "exchanges": fx}), mini(1, T0, 12345678, exch=3), "STOP"]],
                         auth_replies=[{"message_code": 1119, "exchanges": fx}])
        entries = []
        f, _ = run_feed(srv, [F.InstrumentRef("cde_fo", "1")], entries)
        late = [d for k, d in entries if k == "t" and d.get("type") == "auth_ok"]
        self.assertEqual(late, [{"type": "auth_ok", "dividers": {"3": 10000000}}])           # never the server's whole document
        home = tempfile.mkdtemp()
        w = J.JournalWriter(home, clock_ns=lambda: T0 * NS)
        for k, d in entries:
            w.write(k, (T0 + 1) * NS, d)
        w.write("t", (T0 + 1) * NS, {"type": "auth_ok", "doc": {}})                          # an old-shape entry changes nothing
        w.write("b", (T0 + 2) * NS, mini(1, T0 + 1, 12345678, exch=3))
        w.close()
        r = R.report(home, DAY)
        self.assertEqual([v["last_price"] for v in r["instruments"].values()], [1.2345678])

    def test_a_decoder_fault_while_recording_does_not_reconnect(self):
        from unittest import mock
        srv = FakeServer([[mini(2885, T0, 1), mini(2885, T0 + 1, 2), "STOP"], ["STOP"]])
        home = Path(tempfile.mkdtemp())
        rec = Recorder(home, ok_login()[0], [REL], connector=srv.connect, status_every=0.05, feed_kwargs={"backoff": (0,)})
        orig, real = rec._main, P.decode_frame
        calls = {"n": 0}

        def flaky(*a, **k):
            calls["n"] += 1
            if calls["n"] == 1:
                raise KeyError("a decoder bug")
            return real(*a, **k)

        async def main_with_stop(stop):
            srv.stop = stop
            return await orig(stop)
        rec._main = main_with_stop
        with mock.patch.object(P, "decode_frame", side_effect=flaky), self.assertLogs("india_quant.broker.kotak.recorder", "ERROR"):
            rec.run()
        self.assertEqual((len(srv.conns), rec.feed.reconnects, rec.stats["decode_errors"], rec.stats["frames"]), (1, 0, 1, 2))
        r = R.report(home, dt.datetime.now(IST).date())
        self.assertEqual((r["totals"]["ticks"], r["feed"]["decode_errors_live"]), (2, 1))   # both frames are in the journal

    def test_an_auth_failure_raises_an_alert_file(self):
        import contextlib
        srv = FakeServer([[]], auth_replies=[{"message_code": 1120, "message": "Auth failed"}])
        home = Path(tempfile.mkdtemp())
        rec = Recorder(home, ok_login()[0], [REL], connector=srv.connect, feed_kwargs={"backoff": (0,)})
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertLogs("india_quant.broker.kotak.recorder", "ERROR"):
            reason = rec.run()
        self.assertTrue(reason.startswith("auth failed"))
        alert = (home / dt.datetime.now(IST).date().isoformat() / "ALERT.txt").read_text(encoding="utf-8")
        self.assertIn("RECORDING STOPPED", alert)
        self.assertIn("RECORDING STOPPED", out.getvalue())

    def test_a_status_file_that_cannot_be_written_does_not_stop_the_recording(self):
        from unittest import mock
        from india_quant.broker.kotak import recorder as RC
        srv = FakeServer([[mini(2885, T0, 1), "STOP"]])
        rec = Recorder(tempfile.mkdtemp(), ok_login()[0], [REL], connector=srv.connect, status_every=0.01,
                       feed_kwargs={"backoff": (0,)})
        orig, real = rec._main, RC.publish_text

        def locked(path, text, **k):
            if Path(path).name == "status.json":
                raise PermissionError("status.json is open in another program")
            return real(path, text, **k)

        async def main_with_stop(stop):
            srv.stop = stop
            return await orig(stop)
        rec._main = main_with_stop
        with mock.patch.object(RC, "publish_text", side_effect=locked), self.assertLogs("india_quant.broker.kotak.recorder", "WARNING"):
            self.assertEqual(rec.run(), "stop requested")
        self.assertEqual(rec.stats["frames"], 1)

    def test_never_traded_timestamps_become_zero_also_in_the_unsigned_index_field(self):
        self.assertEqual(P.decode_packet(index_pkt(26000, 2450025, "Nifty 50", P.NEVER % 2 ** 64), {1: 100}, 1).exchange_time_raw, 0)
        self.assertEqual(P.decode_packet(mini(1, P.NEVER, 100), {}, 1).exchange_time_raw, 0)
        t = P.decode_packet(picture(1, P.NEVER, 100), {}, 1)
        self.assertEqual((t.exchange_time_raw, t.update_time_raw), (0, P.NEVER + 1))          # only the exact value

    def test_feed_url_without_a_scheme_and_the_assumed_default(self):
        from india_quant.broker.kotak import session as S
        self.assertEqual(S._to_wss("feed.example/x"), "wss://feed.example/x")
        self.assertEqual(S._to_wss("wss://feed.example/x"), "wss://feed.example/x")
        s = KotakSession(opener=opener_with([{"data": {"token": "v", "sid": "s"}},
                                             {"data": {"token": "t", "sid": "s2", "baseUrl": "https://cis.example"}}], []),
                         clock=lambda: T0)
        s.login("a", "9999999999", "AB123", "123456", "1")
        self.assertEqual((s.feed_url, s.feed_url_from_login), (S.DEFAULT_FEED_URL, False))
        self.assertTrue(ok_login()[0].feed_url_from_login)

    def test_a_journal_is_scanned_one_entry_at_a_time(self):
        home = recorded_day([((T0 + i) * NS, mini(2885, T0 + i, 100 + i)) for i in range(50)])
        problems = []
        it = J.scan(J.day_files(home, DAY)[0], problems)
        self.assertEqual(next(it)["k"], "s")                       # a generator: nothing is read ahead of the caller
        self.assertEqual(sum(1 for _ in it), 52)
        self.assertEqual(problems, [])

    def test_an_unreadable_scrip_master_is_a_message_not_a_traceback(self):
        import contextlib
        from unittest import mock
        from india_quant.broker.kotak import __main__ as M
        home = Path(tempfile.mkdtemp())
        bad = home / "nse_cm-v1.csv"
        bad.write_text("Token,TradingSymbol\n2885,RELIANCE-EQ\n", encoding="utf-8")
        out = io.StringIO()
        logged_in = ok_login()[0]
        with mock.patch.object(M, "_ask", return_value="x"), \
                mock.patch("india_quant.broker.kotak.session.KotakSession.login", lambda self, **k: logged_in), \
                mock.patch.object(I, "download", return_value=bad), \
                mock.patch.object(M, "_today", return_value=dt.datetime.now(IST).date()), \
                contextlib.redirect_stdout(out):
            code = M.main(["record", "--symbols", "RELIANCE", "--home", str(home), "--force", "--until", "23:59"])
        self.assertEqual(code, 1)
        self.assertIn("cannot be read", out.getvalue())
        self.assertIn("has no pSymbol column", out.getvalue())
        self.assertIn("--tokens", out.getvalue())


class EndMarkerAndCredentials(unittest.TestCase):
    def _recorder(self, srv, **kw):
        home = Path(tempfile.mkdtemp())
        rec = Recorder(home, ok_login()[0], [REL], connector=srv.connect, status_every=0.05, feed_kwargs={"backoff": (0,)}, **kw)
        return home, rec

    def _marker(self, home):
        entries, _ = J.read(J.day_files(home, dt.datetime.now(IST).date())[-1])
        return entries[-1]["d"]

    def test_the_stop_time_writes_a_normal_end_marker(self):
        srv = FakeServer([[mini(2885, T0, 1)]])                    # then idle: only the stop time ends the run
        home, rec = self._recorder(srv, until=dt.datetime.now(IST) + dt.timedelta(seconds=1.5))
        self.assertEqual(rec.run(), "until reached")
        m = self._marker(home)
        self.assertEqual((m["state"], m["reason"], m["until_reached"]), ("recording_end", "until reached", True))

    def test_ctrl_c_writes_an_end_marker_that_says_so(self):
        srv = FakeServer([[mini(2885, T0, 1)]])
        home, rec = self._recorder(srv, until=dt.datetime.now(IST) + dt.timedelta(hours=1))

        async def interrupted(stop):
            raise KeyboardInterrupt
        rec._main = interrupted
        self.assertEqual(rec.run(), "interrupted (Ctrl+C)")
        m = self._marker(home)
        self.assertEqual((m["reason"], m["until_reached"]), ("interrupted (Ctrl+C)", False))
        self.assertFalse((home / "recorder.lock").exists())

    def test_a_failure_writes_an_end_marker_and_still_raises(self):
        srv = FakeServer([[]])
        home, rec = self._recorder(srv)

        async def broken(stop):
            raise RuntimeError("unexpected")
        rec._main = broken
        with self.assertRaises(RuntimeError):
            rec.run()
        self.assertEqual(self._marker(home)["reason"], "failed: RuntimeError: unexpected")

    def test_every_credential_is_read_hidden_and_never_from_the_environment(self):
        import contextlib
        import os
        from unittest import mock
        from india_quant.broker.kotak import __main__ as M
        typed = {"access token": SECRET_ACCESS, "registered mobile": "+919812345678", "UCC": "ZX987", "TOTP": "654321",
                 "MPIN": SECRET_MPIN}
        asked, got = [], {}

        def hidden(prompt):
            asked.append(prompt)
            return next(v for k, v in typed.items() if prompt.startswith(k))

        class Stop(Exception):
            pass

        def fake_login(self, **kw):
            got.update(kw)
            self.ucc = kw["ucc"]
            raise KotakLoginError("Invalid TOTP %s for %s" % (kw["totp"], kw["ucc"]))  # a server that echoes input
        out = io.StringIO()
        env = {"KOTAK_ACCESS_TOKEN": "from-env-must-be-ignored", "KOTAK_MOBILE": "+910000000000", "KOTAK_UCC": "ENV00"}
        with mock.patch.dict(os.environ, env), mock.patch.object(M.getpass, "getpass", side_effect=hidden), \
                mock.patch("builtins.input", side_effect=AssertionError("echoed input used")), \
                mock.patch("india_quant.broker.kotak.session.KotakSession.login", fake_login), \
                mock.patch.object(M, "_today", return_value=dt.datetime.now(IST).date()), contextlib.redirect_stdout(out):
            code = M.main(["record", "--tokens", "nse_cm|2885", "--home", tempfile.mkdtemp(), "--force", "--until", "23:59"])
        self.assertEqual(code, 1)
        self.assertEqual(len(asked), 5)
        self.assertTrue(all(p.endswith("(hidden): ") for p in asked))
        self.assertEqual(got, {"access_token": SECRET_ACCESS, "mobile": "+919812345678", "ucc": "ZX987", "totp": "654321",
                               "mpin": SECRET_MPIN})
        self.assertNotIn("from-env", json.dumps(got))

    def test_login_errors_never_repeat_what_was_typed(self):
        replies = [{"stat": "Not_Ok", "emsg": "Invalid TOTP 654321 for ZX987 (token %s)" % SECRET_ACCESS, "data": None}]
        with self.assertRaises(KotakLoginError) as e:
            KotakSession(opener=opener_with(replies, [])).login(SECRET_ACCESS, "+919812345678", "ZX987", "654321", SECRET_MPIN)
        msg = str(e.exception)
        for typed in ("654321", "ZX987", SECRET_ACCESS):
            self.assertNotIn(typed, msg)
        self.assertIn("Invalid TOTP *** for ***", msg)

    def test_repr_masks_the_ucc_and_never_shows_the_mobile(self):
        s, _ = ok_login()
        self.assertIn("ucc=AB***", repr(s))
        self.assertNotIn("AB123", repr(s))
        self.assertNotIn("9999999999", repr(s))
        from india_quant.broker.kotak.session import mask
        self.assertEqual((mask("AB123"), mask(None), mask("X")), ("AB***", None, "X***"))

    def test_the_cli_reads_no_credential_from_the_environment(self):
        text = (ROOT / "india_quant" / "broker" / "kotak" / "__main__.py").read_text(encoding="utf-8")
        self.assertNotIn("KOTAK_", text)
        self.assertNotIn("input(", text)


# ---------------------------------------------------------------- instruments

CSV = (" pSymbol ,pExchSeg,pTrdSymbol,pSymbolName,pGroup,dStrikePrice;\n"
       "2885,nse_cm,RELIANCE-EQ,RELIANCE,EQ,-1\n"
       "11536,nse_cm,TCS-EQ,TCS,EQ,-1\n"
       "99999,nse_cm,TCS-BE,TCS,BE,-1\n"
       "1111,nse_cm,DUP-EQ,DUP,EQ,-1\n"
       "2222,nse_cm,DUP-EQ,DUP,EQ,-1\n"
       "5555,bse_cm,INFY-EQ,INFY,EQ,-1\n")


class Instruments(unittest.TestCase):
    def setUp(self):
        self.path = Path(tempfile.mkdtemp()) / "nse_cm-v1.csv"
        self.path.write_text(CSV, encoding="utf-8")

    def test_resolve_exact_ambiguous_and_missing(self):
        refs, problems = I.resolve(self.path, ["reliance", "TCS", "DUP", "INFY", "NOPE"])
        self.assertEqual([(r.token, r.symbol) for r in refs], [("2885", "RELIANCE"), ("11536", "TCS")])
        self.assertIn("ambiguous", problems["DUP"])
        self.assertIn("not in the scrip master", problems["INFY"])       # a BSE row is not an NSE instrument
        self.assertIn("NOPE", problems)

    def test_missing_required_column(self):
        p = self.path.with_name("bad.csv")
        p.write_text("pTrdSymbol\nX-EQ\n", encoding="utf-8")
        with self.assertRaises(I.ScripMasterError):
            I.resolve(p, ["X"])

    def test_file_paths_and_download(self):
        seen = []
        replies = {"https://cis.example/script-details/1.0/masterscrip/file-paths":
                   json.dumps({"data": {"baseFolder": "https://lapi.example/prod",
                                        "filesPaths": ["transformed/nse_fo.csv", "transformed-v1/nse_cm-v1.csv"]}}).encode(),
                   "https://lapi.example/prod/transformed-v1/nse_cm-v1.csv": CSV.encode()}

        def op(req):
            seen.append((req.full_url, req.get_header("Authorization")))
            return FakeResp(replies[req.full_url])
        out = tempfile.mkdtemp()
        p = I.download("https://cis.example", SECRET_ACCESS, "nse_cm", out, opener=op)
        self.assertEqual(p.read_text(encoding="utf-8"), CSV)
        self.assertEqual(seen[0][1], SECRET_ACCESS)
        self.assertIsNone(seen[1][1])                                     # the CSV is fetched without credentials

    def test_parse_tokens(self):
        self.assertEqual([r.key for r in I.parse_tokens("nse_cm|2885, nse_cm|Nifty 50")], ["nse_cm|2885", "nse_cm|Nifty 50"])
        with self.assertRaises(ValueError):
            I.parse_tokens("2885")


# ---------------------------------------------------------------- the recorder end to end

class RecorderEndToEnd(unittest.TestCase):
    def test_records_frames_writes_status_and_keeps_no_secret(self):
        home = Path(tempfile.mkdtemp())
        srv = FakeServer([[mini(2885, T0, 250000), Closed("drop")], [picture(2885, T0 + 1, 250100), "STOP"]])
        s = ok_login()[0]
        rec = Recorder(home, s, [REL], mode="scrips", indices=[F.InstrumentRef("nse_cm", "Nifty 50", "NIFTY 50")],
                       connector=srv.connect, status_every=0.05, feed_kwargs={"backoff": (0,)})
        orig = rec._main

        async def main_with_stop(stop):
            srv.stop = stop
            return await orig(stop)
        rec._main = main_with_stop
        reason = rec.run()
        self.assertEqual(reason, "stop requested")
        day = home / dt.datetime.now(IST).date().isoformat()
        status = json.loads((day / "status.json").read_text(encoding="utf-8"))
        self.assertTrue(status["state"].startswith("stopped"))
        self.assertEqual(status["stats"]["ticks"], 2)
        self.assertEqual(status["reconnects"], 1)
        self.assertFalse((home / "recorder.lock").exists())
        sent = [json.loads(x) for x in srv.conns[1].sent[1:]]
        self.assertEqual({m["event"] for m in sent}, {"subscribeScrips", "subscribeIndices"})
        for f in day.rglob("*"):
            if f.is_file():
                text = f.read_text(encoding="utf-8", errors="replace")
                for secret in (SECRET_TOKEN, SECRET_SID, SECRET_ACCESS, SECRET_MPIN):
                    self.assertNotIn(secret, text, "%s leaked into %s" % (secret, f.name))
        r = R.report(home, dt.datetime.now(IST).date())
        self.assertEqual(r["totals"]["ticks"], 2)
        self.assertEqual(r["feed"]["reconnects"], 1)

    def test_a_second_recorder_on_the_same_home_is_refused(self):
        from india_quant.live.runtime import LockHeld, RunLock
        home = Path(tempfile.mkdtemp())
        lock = RunLock(home / "recorder.lock")
        lock.acquire()
        try:
            with self.assertRaises(LockHeld):
                Recorder(home, ok_login()[0], [REL]).run()
        finally:
            lock.release()


# ---------------------------------------------------------------- what step 1 must never do

class Guards(unittest.TestCase):
    def test_no_order_endpoint_anywhere_in_the_broker_package(self):
        for p in (ROOT / "india_quant" / "broker").rglob("*.py"):
            if p.name == "dryrun.py":                 # the dry-run adapter: checked to have no network code (test_intraday)
                continue
            text = p.read_text(encoding="utf-8")
            for forbidden in ("/quick/order", "place_order", "modify_order", "cancel_order", "jData", "/quick/user"):
                self.assertNotIn(forbidden, text, "%s mentions %s" % (p.name, forbidden))

    def test_the_engine_and_the_daily_run_do_not_import_the_feed(self):
        for pkg in ("engine", "live", "paper", "research", "data"):
            for p in (ROOT / "india_quant" / pkg).rglob("*.py"):
                self.assertIsNone(re.search(r"from\s+(\.\.|india_quant\.)broker\b|import\s+india_quant\.broker\b",
                                            p.read_text(encoding="utf-8")), p)

    def test_default_home_is_outside_the_repository_qdata_and_engine_homes(self):
        from india_quant.broker.kotak.__main__ import default_home
        import os
        old = os.environ.pop("INDIA_QUANT_FEED_HOME", None)
        try:
            h = default_home().resolve()
        finally:
            if old is not None:
                os.environ["INDIA_QUANT_FEED_HOME"] = old
        self.assertNotIn(ROOT.resolve(), h.parents)
        for other in ("qdata", "paper_engine"):
            self.assertNotIn(ROOT.parent.resolve() / other, [h] + list(h.parents))

    def test_live_trading_lock_unchanged(self):
        from india_quant import safety
        self.assertFalse(safety.LIVE_TRADING_ENABLED)


if __name__ == "__main__":
    unittest.main()


class LoginInputs(unittest.TestCase):
    """The first live attempts were refused with a bare HTTP 400: inputs are now normalized and checked before anything
    is sent, the TOTP is asked last (sent inside its 30 s), and Kotak's whole error body is shown, typed values blanked."""

    def test_mobile_numbers_are_normalized_to_kotaks_format(self):
        from india_quant.broker.kotak.session import normalize_mobile as N
        for typed in ("9876543210", "98765 43210", "+91 98765-43210", "919876543210", "09876543210", "+919876543210"):
            self.assertEqual(N(typed), "+919876543210", typed)
        for bad in ("+91", "12345", "1234567890", "+1 9876543210", ""):
            self.assertIsNone(N(bad), bad)

    def test_malformed_inputs_are_refused_before_any_request(self):
        for args, why in (((SECRET_ACCESS, "12345", "AB123", "123456", SECRET_MPIN), "10 digits"),
                          ((SECRET_ACCESS, "9999999999", "AB-12", "123456", SECRET_MPIN), "UCC"),
                          ((SECRET_ACCESS, "9999999999", "AB123", "12345", SECRET_MPIN), "6 digits"),
                          ((SECRET_ACCESS, "9999999999", "AB123", "123456", "12a4"), "MPIN"),
                          (("Bearer " + SECRET_ACCESS, "9999999999", "AB123", "123456", SECRET_MPIN), "access token")):
            seen = []
            with self.assertRaises(KotakLoginError) as e:
                KotakSession(opener=opener_with([], seen)).login(*args)
            self.assertIn(why, str(e.exception))
            self.assertEqual(seen, [])

    def test_what_is_sent_is_normalized(self):
        seen = []
        s = KotakSession(opener=opener_with([{"data": {"token": "v", "sid": "s"}},
                                             {"data": {"token": "t", "sid": "s2", "feedUrl": "https://f.example"}}], seen),
                         clock=lambda: T0)
        s.login(" " + SECRET_ACCESS + " ", "98765 43210", "ab123", " 123 456", SECRET_MPIN)
        self.assertEqual(json.loads(seen[0].data), {"mobileNumber": "+919876543210", "ucc": "AB123", "totp": "123456"})
        self.assertEqual(seen[0].get_header("Authorization"), SECRET_ACCESS)

    def test_a_400_shows_kotaks_whole_error_body_with_typed_values_blanked(self):
        body = b'{"error": [{"code": "10002", "message": "Invalid totp for mobile +919876543210"}]}'
        http = KotakSession(opener=opener_with([urllib.error.HTTPError("u", 400, "x", {}, io.BytesIO(body))], []))
        with self.assertRaises(KotakLoginError) as e:
            http.login(SECRET_ACCESS, "9876543210", "AB123", "123456", SECRET_MPIN)
        msg = str(e.exception)
        self.assertIn("HTTP 400", msg)
        self.assertIn("Invalid totp", msg)
        self.assertNotIn("9876543210", msg)

    def test_the_totp_is_asked_last(self):
        from india_quant.broker.kotak import __main__ as M
        self.assertEqual([n for n, _ in M.CREDENTIALS][-1], "totp")
