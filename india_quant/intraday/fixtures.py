"""A synthetic Kotak Neo recording for deterministic tests and the demonstration: no network, no credentials.

Packets are encoded at the byte offsets of Kotak's websocket.md (the decoder's own struct formats are not used, so the
decoder is checked rather than echoed) and written as the recorder writes them: two runs of one day in
<feed home>/<date>/, each with its .meta.json, auth dividers, subscriptions and acknowledgements. The first run is killed
at 09:42 (no end marker), the second reconnects at 09:42:20 and ends with an end marker at 10:00.

The scripted day, Monday 16 Nov 2026, on two TEST instruments and the Nifty 50 (minute by minute; a trade every 5 s per instrument):
  TESTCO   09:21 breakout (close 100.80 over 100.40) -> entry at the next print, a climb, its 1 % target reached
           in the 09:38 rally; 09:38 breakout (close 102.50) -> entry, then a drop through its trailing stop at 09:39
           09:46:00-09:47:30 the feed is down; the 09:47 breakout candle is marked feed_outage and not evaluated
           09:53-09:55 ticks arrive 30 s after their exchange time: stale (no quote), late (their candles closed)
           09:17-09:19 one duplicate frame, one out-of-order tick, one crossed book, one unknown token
  TESTTHIN 09:25 breakout with a thin book (100 shares at the ask): the entry fills in parts; still open at the end,
           protected by its stop; the unapproved opening-range strategy signals on it and is rejected by the gate
"""

import datetime as _dt
import json
import struct
from pathlib import Path

from .. import calendar as cal
from ..broker import journal as J

DAY = _dt.date(2026, 11, 16)
IST = cal.ist()
TOKENS = {"TESTCO": 90001, "TESTTHIN": 90002}
INDEX_TOKEN = 26000
NS = 10 ** 9


def at(h, m, s=0.0):
    return _dt.datetime.combine(DAY, _dt.time(h, m), IST) + _dt.timedelta(seconds=s)


def _header(b, length, code, level):
    struct.pack_into("<H", b, 0, length)
    struct.pack_into("<H", b, 2, code)
    struct.pack_into("<b", b, 4, 1)                   # nse_cm
    struct.pack_into("<B", b, 5, level)


def touch(token, ltt, ltp, volume, bid, ask, bid_qty, ask_qty, ltq=10, lut=None, o=None, h=None, l=None, c=0.0,
          bands=(0.0, 0.0)):
    """A 7208 level-4 (touch line) packet: 144-byte body, one bid and one ask row. Prices in rupees, times epoch s.
    bands: (upper circuit, lower circuit), as the packet orders them."""
    rows = [(bid_qty, bid), (ask_qty, ask)]
    n = 144 + 16 * 2
    b = bytearray(n)
    _header(b, n, 7208, 4)
    p = lambda x: int(round(x * 100))
    struct.pack_into("<I", b, 9, token)
    struct.pack_into("<q", b, 13, 100000)
    struct.pack_into("<q", b, 21, 100000)
    struct.pack_into("<q", b, 29, volume)
    struct.pack_into("<q", b, 37, int(ltt))
    struct.pack_into("<q", b, 45, int(lut if lut is not None else ltt))
    for off, v in ((53, o or ltp), (57, c), (61, h or ltp), (65, l or ltp), (69, ltp)):
        struct.pack_into("<I", b, off, p(v))
    struct.pack_into("<q", b, 73, ltq)
    struct.pack_into("<I", b, 81, p(ltp))
    struct.pack_into("<I", b, 89, 1)
    struct.pack_into("<I", b, 93, 1)
    struct.pack_into("<I", b, 119, p(bands[0]))
    struct.pack_into("<I", b, 123, p(bands[1]))
    struct.pack_into("<I", b, 135, 1)
    struct.pack_into("<B", b, 139, 2)
    for i, (q, px) in enumerate(rows):
        struct.pack_into("<q", b, 144 + 16 * i, q)
        struct.pack_into("<i", b, 152 + 16 * i, p(px))
        struct.pack_into("<i", b, 156 + 16 * i, 3)
    return bytes(b)


def index(value, ltt):
    b = bytearray(87)
    _header(b, 87, 7207, 0)
    struct.pack_into("<I", b, 9, INDEX_TOKEN)
    for off in (13, 17, 21, 25, 29):
        struct.pack_into("<i", b, off, int(round(value * 100)))
    struct.pack_into("<Q", b, 33, int(ltt))
    b[66:74] = b"Nifty 50"
    return bytes(b)


# ---------------------------------------------------------------- the scripted minutes

def _flat(o, h, l, c):
    return (o, h, l, c)


def minutes_testco():
    m = {}
    t = at(9, 15)
    for k in range(6):                                                   # 09:15-09:20
        m[t + _dt.timedelta(minutes=k)] = _flat(100.0, 100.4, 99.9, 100.2)
    m[at(9, 21)] = (100.3, 100.8, 100.3, 100.8)                          # breakout
    x = 100.8
    for k in range(22, 29):                                              # climb to the target
        m[at(9, k)] = (x, round(x + 0.17, 2), round(x - 0.05, 2), round(x + 0.15, 2))
        x = round(x + 0.15, 2)
    m[at(9, 29)] = (101.9, 101.95, 101.6, 101.7)
    for k in range(30, 38):
        m[at(9, k)] = (101.8, 102.0, 101.6, 101.8)
    m[at(9, 38)] = (101.8, 102.5, 101.8, 102.5)                          # breakout
    m[at(9, 39)] = (102.5, 102.5, 101.5, 101.6)                          # through the stop
    for k in range(40, 46):
        m[at(9, k)] = (101.5, 101.7, 101.3, 101.5)
    m[at(9, 47)] = (101.6, 102.0, 101.6, 102.0)                          # after the outage: a breakout, not evaluated
    m[at(9, 48)] = (101.9, 101.95, 101.7, 101.9)
    for k in range(49, 53):
        m[at(9, k)] = (101.8, 102.0, 101.6, 101.8)
    for k in range(53, 56):
        m[at(9, k)] = (101.9, 102.6, 101.9, 102.6)                       # stale ticks
    for k in range(56, 60):
        m[at(9, k)] = (102.0, 102.1, 101.9, 102.0)
    return m


def minutes_testthin():
    m = {}
    for k in range(15, 25):
        m[at(9, k)] = (50.0, 50.2, 49.9, 50.1)
    m[at(9, 25)] = (50.1, 50.5, 50.1, 50.5)                              # breakout
    x = 50.5
    for k in range(26, 41):
        m[at(9, k)] = (x, round(x + 0.05, 2), round(x - 0.03, 2), round(x + 0.02, 2))
        x = round(x + 0.02, 2)
    for k in range(41, 60):
        m[at(9, k)] = (x, round(x + 0.04, 2), round(x - 0.04, 2), x)
    return m


def ticks_of_minute(start, ohlc):
    """Twelve trades at :02, :07 .. :57 tracing open, high, a midpoint, low, a midpoint, close (each twice): the candle is
    exactly ohlc."""
    o, h, l, c = ohlc
    path = [x for x in (o, h, round((h + l) / 2, 2), l, round((l + c) / 2, 2), c) for _ in (0, 1)]
    return [(start + _dt.timedelta(seconds=2 + 5 * i), p) for i, p in enumerate(path)]


OUTAGE = (at(9, 46), at(9, 47, 30))
STALE = (at(9, 53), at(9, 56))
CRASH, RESTART = at(9, 42), at(9, 42, 20)


def _frames():
    """-> [(recv datetime, bytes)] for the whole morning, in receive order, and the anomaly frames."""
    out = []
    vol = {"TESTCO": 500, "TESTTHIN": 50}
    # pre-open trades (before 09:15): the volume baseline
    for sym, px in (("TESTCO", 100.0), ("TESTTHIN", 50.0)):
        out.append((at(9, 12, 5.2), touch(TOKENS[sym], at(9, 12, 5).timestamp(), px, vol[sym], px - 0.05, px + 0.05, 5000, 5000)))
    script = {"TESTCO": minutes_testco(), "TESTTHIN": minutes_testthin()}
    events = []
    for sym, mins in script.items():
        for start, ohlc in mins.items():
            for ts, px in ticks_of_minute(start, ohlc):
                events.append((ts, sym, px))
    events.sort(key=lambda e: (e[0], e[1]))
    for ts, sym, px in events:
        if OUTAGE[0] <= ts < OUTAGE[1] or CRASH <= ts < RESTART:
            continue                                                     # the feed is down: nothing received
        vol[sym] += 100 if sym == "TESTCO" else 10
        thin = sym == "TESTTHIN"
        qty = 100 if thin else 5000
        lag = 30.0 if (sym == "TESTCO" and STALE[0] <= ts < STALE[1]) else 0.2
        pkt = touch(TOKENS[sym], ts.timestamp(), px, vol[sym], round(px - 0.05, 2), round(px + 0.05, 2), qty, qty,
                    bands=(round(px * 1.2, 2), round(px * 0.8, 2)))      # (upper, lower) circuit
        out.append((ts + _dt.timedelta(seconds=lag), pkt))
        if sym == "TESTCO" and ts.second == 7:
            out.append((ts + _dt.timedelta(seconds=lag + 0.01), index(24500 + (ts.minute % 7), ts.timestamp())))
    # anomalies (TESTCO, inside 09:17-09:19)
    t = at(9, 17, 27)
    dup = [x for x in out if abs((x[0] - (t + _dt.timedelta(seconds=0.2))).total_seconds()) < 1e-6 and
           struct.unpack_from("<I", x[1], 9)[0] == TOKENS["TESTCO"]][0]
    out.append((t + _dt.timedelta(seconds=0.5), dup[1]))                                        # the same frame again
    out.append((at(9, 17, 40), touch(TOKENS["TESTCO"], at(9, 16, 30).timestamp(), 100.1, 1, 100.05, 100.15, 5000, 5000)))
    out.append((at(9, 18, 40), touch(TOKENS["TESTCO"], at(9, 18, 39.5).timestamp(), 100.1, 10 ** 7, 100.3, 100.0, 5000, 5000)))
    out.append((at(9, 19, 40), touch(99999, at(9, 19, 39.5).timestamp(), 10.0, 10 ** 7, 9.95, 10.05, 5000, 5000)))
    out.sort(key=lambda x: x[0])
    return out


def _status(state, detail=""):
    return {"state": state, "detail": detail}


def _connect(w, t):
    w.write(J.STATUS, int(t.timestamp() * NS), _status("connecting", "wss://feed.example/fixture"))
    w.write(J.STATUS, int(t.timestamp() * NS), _status("connected", "dividers {1: 100}"))
    w.write(J.TEXT, int(t.timestamp() * NS), {"type": "auth_ok", "dividers": {"1": 100}})
    keys = ["nse_cm|%d" % TOKENS["TESTCO"], "nse_cm|%d" % TOKENS["TESTTHIN"]]
    w.write(J.SENT, int((t.timestamp() + 0.1) * NS), json.dumps({"event": "subscribeScrips", "inputtoken": ",".join(keys)}))
    w.write(J.SENT, int((t.timestamp() + 0.1) * NS), json.dumps({"event": "subscribeIndices", "inputtoken": "nse_cm|Nifty 50"}))
    w.write(J.STATUS, int((t.timestamp() + 0.1) * NS), _status("subscribed", "3 instruments"))
    w.write(J.TEXT, int((t.timestamp() + 0.3) * NS), {"type": "ack", "error_code": 0, "description": "SUBSCRIBED",
                                                     "keys": keys + ["nse_cm|Nifty 50"],
                                                     "symbols": {keys[0]: "TESTCO-EQ", keys[1]: "TESTTHIN-EQ"}})


META = {"broker": "kotak", "mode": "scrips",
        "instruments": [{"key": "nse_cm|%d" % TOKENS["TESTCO"], "symbol": "TESTCO"},
                        {"key": "nse_cm|%d" % TOKENS["TESTTHIN"], "symbol": "TESTTHIN"}],
        "indices": [{"key": "nse_cm|Nifty 50", "symbol": "NIFTY 50"}], "until": at(10, 0).isoformat(),
        # synthetic names: classified EQUITY here (there is no NSE listing to classify them from)
        "universe": {"nse_cm|%d" % TOKENS[s]: {"symbol": s, "class": "EQUITY", "reason": "synthetic fixture",
                                                "orderable": True, "eligible": True} for s in TOKENS}}


def write_recording(feed_home):
    """The two runs. -> [journal paths] in order."""
    frames = _frames()
    paths = []
    for first, last, end in ((at(9, 10), CRASH, False), (RESTART, at(10, 0), True)):
        w = J.JournalWriter(feed_home, day=DAY, clock_ns=lambda f=first: int(f.timestamp() * NS))
        _connect(w, first)
        for recv, pkt in frames:
            if first <= recv < last:
                w.write(J.BINARY, int(recv.timestamp() * NS), pkt)
            if first <= recv < last and recv >= OUTAGE[0] and not getattr(w, "_out", False):
                w.write(J.STATUS, int(OUTAGE[0].timestamp() * NS), _status("disconnected", "ConnectionClosedError: no close frame"))
                w.write(J.STATUS, int(OUTAGE[0].timestamp() * NS), _status("reconnecting", "in 1 s"))
                _connect(w, OUTAGE[1] - _dt.timedelta(seconds=1))
                w._out = True
        if end:
            t = int(last.timestamp() * NS)
            w.write(J.STATUS, t, _status("closed", "stop requested"))
            w.write(J.STATUS, t, {"state": "recording_end", "detail": "until reached", "reason": "until reached",
                                  "until_reached": True, "until": last.isoformat()})
        w.close()
        meta = dict(META, journal=w.path.name)
        w.path.with_suffix(".meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
        paths.append(w.path)
    return paths


def write_full_session(feed_home, instruments=50, start=None, end=None, per_frame=10, step_seconds=1):
    """A realistic full-session recording for performance tests: `instruments` names, each with one touch-line update a
    second (a random walk; cumulative volume rising) from 09:00 to 15:40, batched `per_frame` packets to a frame as the
    native_batch feed does. Deterministic (a fixed seed). -> (journal path, frames, packets)."""
    import random
    rnd = random.Random(20261116)
    start, end = start or at(9, 0), end or at(15, 40)
    syms = ["PERF%02d" % i for i in range(instruments)]
    tok = {s: 80000 + i for i, s in enumerate(syms)}
    px = {s: round(rnd.uniform(50, 3000), 1) for s in syms}
    vol = {s: 1000 for s in syms}
    w = J.JournalWriter(feed_home, day=DAY, clock_ns=lambda: int(start.timestamp() * NS), sync_seconds=5.0)
    t0 = int(start.timestamp() * NS)
    w.write(J.STATUS, t0, _status("connected", "dividers {1: 100}"))
    w.write(J.TEXT, t0, {"type": "auth_ok", "dividers": {"1": 100}})
    keys = ["nse_cm|%d" % tok[s] for s in syms]
    w.write(J.SENT, t0, json.dumps({"event": "subscribeScrips", "inputtoken": ",".join(keys)}))
    w.write(J.STATUS, t0, _status("subscribed", "%d instruments" % len(keys)))
    w.write(J.TEXT, t0, {"type": "ack", "error_code": 0, "description": "SUBSCRIBED", "keys": keys,
                        "symbols": {k: s + "-EQ" for k, s in zip(keys, syms)}})
    frames = packets = 0
    t = start
    while t < end:
        batch = []
        for s in syms:
            step = px[s] * 0.0005
            px[s] = max(1.0, round(px[s] + rnd.choice((-step, 0, step)), 2))
            from ..strategy.sim import tick_size, to_tick
            from decimal import ROUND_HALF_UP
            p = to_tick(px[s], tick_size(px[s]), ROUND_HALF_UP)
            vol[s] += rnd.randint(1, 50)
            spread = float(tick_size(p))
            batch.append(touch(tok[s], t.timestamp(), p, vol[s], round(p - spread, 2), round(p + spread, 2), 500, 500,
                               bands=(round(p * 1.2, 1), round(p * 0.8, 1))))
        for i in range(0, len(batch), per_frame):
            w.write(J.BINARY, int((t.timestamp() + 0.15) * NS), b"".join(batch[i:i + per_frame]))
            frames += 1
        packets += len(batch)
        t += _dt.timedelta(seconds=step_seconds)
    end_ns = int(end.timestamp() * NS)
    w.write(J.STATUS, end_ns, _status("closed", "stop requested"))
    w.write(J.STATUS, end_ns, {"state": "recording_end", "detail": "until reached", "reason": "until reached",
                               "until_reached": True, "until": end.isoformat()})
    w.close()
    meta = {"broker": "kotak", "mode": "scrips", "journal": w.path.name,
            "instruments": [{"key": k, "symbol": s} for k, s in zip(keys, syms)], "indices": [], "until": end.isoformat(),
            "universe": {k: {"symbol": s, "class": "EQUITY", "reason": "synthetic fixture"} for k, s in zip(keys, syms)}}
    w.path.with_suffix(".meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return w.path, frames, packets
