"""Kotak Neo market-data WebSocket, "native_batch" format: frames, packets and control messages. Pure functions.

Sources (read 2026-11-14): Kotak-Neo/Kotak-Neo docs/market-data-apis/websocket.md (byte layouts) and the official SDK
kotak-neo-python neo_api_client/websocket/feed/protocol.py (struct formats; they agree with the doc's offsets). All
integers little-endian, packed. A binary frame is a batch of packets, each starting with its own uint16 length (header
included). Text frames are JSON control messages.

Two points where the doc and the SDK differ, kept visible rather than resolved by assumption:
  * the mini touch line's close_price: the doc says it is NOT divided, the SDK divides it. We divide (the SDK is the
    maintained code) and keep the raw integer in extra["close_raw"], so recorded sessions can settle it against NSE.
  * exchange timestamps: neither source states the unit. They stay raw integers here; calibrate measures the unit.
"""

import json
import struct

HEADER = struct.Struct("<HHbBBBB")                       # length, code, exchange_id, level, reserved, seq_no, bitmask_len
HEADER_SIZE = HEADER.size                                # 9
INDEX = struct.Struct("<IiiiiiQiiidBi21s")               # 78 bytes from offset 9: 87 in all
MINI = struct.Struct("<IqIqIiiIBI")                      # 45: 54 in all
PICTURE = struct.Struct("<IqqqqqIIIIIqIIIIhiIdiIIIIIBI")  # 135: the fixed body ends at offset 144
DEPTH_ROW = struct.Struct("<qii")                        # qty, price, orders: 16 bytes
STATUS = struct.Struct("<H5s")                           # 7: 16 in all
CAS = struct.Struct("<iiqq")                             # 24 (+15 reserved): 48 in all

MSG_INDEX, MSG_PICTURE, MSG_STATUS, MSG_CAS = 7207, 7208, 105, 104
MSG_MARKET_OPEN, MSG_MARKET_CLOSE = 6511, 6521          # header-only frames
MSG_AUTH_OK, MSG_AUTH_CONNECT, MSG_AUTH_FAILED, MSG_SUBSCRIBE_ACK = 1117, 1119, 1120, 1109

LEVEL_MINI, LEVEL_TOUCH, LEVEL_DEPTH, LEVEL_FULL_DEPTH = 1, 4, 8, 16
DEFAULT_DIVIDER = 100
NEVER = -2209008600                                     # 1900-01-01 00:00:00 IST: "never traded / never updated"

EXCHANGES = {0: "none", 1: "nse_cm", 2: "nse_fo", 3: "cde_fo", 4: "nse_com", 5: "bse_cm", 6: "bse_fo", 7: "bse_cd",
             8: "bse_co", 9: "mcx_fo", 10: "ncd_co"}
EXCHANGE_IDS = {v: k for k, v in EXCHANGES.items()}

MARKET_STATUS = {1: "market open", 2: "market closed", 3: "pre-open session ending", 4: "pre-open ended, normal market open",
                 5: "auction status changed", 6: "closing session started", 7: "closing session ended",
                 8: "continuous trading closed, closing auction starting soon", 9: "closing auction price band set",
                 10: "closing auction started", 11: "market orders restricted", 12: "closing auction ended"}

# subscription modes -> (subscribe, unsubscribe, snapshot) events
MODES = {"lite": ("subscribeScripsLite", "unsubscribeScripsLite", "snapshotScripsLite"),
         "scrips": ("subscribeScrips", "unsubscribeScrips", "snapshotScrips"),
         "depth": ("subscribeDepth", "unsubscribeDepth", "snapshotDepth"),
         "index": ("subscribeIndices", "unsubscribeIndices", "snapshotIndices")}
MAX_SUBSCRIPTIONS = 3000                                # input tokens subscribed at once, per client (doc)


class ProtocolError(ValueError):
    pass


# ---------------------------------------------------------------- frames

def split_batch(frame):
    """A binary frame -> (packets, leftover bytes). A packet shorter than its header, or running past the frame, ends the
    split: the leftover is returned (and reported by the caller), never silently decoded."""
    out, off, n = [], 0, len(frame)
    while off + 2 <= n:
        size = struct.unpack_from("<H", frame, off)[0]
        if size < HEADER_SIZE or off + size > n:
            break
        out.append(bytes(frame[off:off + size]))
        off += size
    return out, bytes(frame[off:])


def header(packet):
    if len(packet) < HEADER_SIZE:
        raise ProtocolError("packet of %d bytes is shorter than the header" % len(packet))
    length, code, exch, level, reserved, seq, bitmask = HEADER.unpack_from(packet, 0)
    return {"length": length, "code": code, "exchange_id": exch, "level": level, "seq_no": seq, "bitmask_length": bitmask}


def _need(packet, size, what):
    if len(packet) < size:
        raise ProtocolError("%s packet of %d bytes, %d needed" % (what, len(packet), size))


def _text(b):
    return b.split(b"\0", 1)[0].decode("utf-8", "replace").strip()


def _when(raw):
    """An exchange timestamp as received, except the "never" value (1900-01-01 IST, also as it reads in an unsigned
    field), which becomes 0 as in the SDK."""
    return 0 if raw in (NEVER, NEVER % 2 ** 64) else raw


# ---------------------------------------------------------------- packets

def decode_packet(packet, dividers, recv_ns, symbols=None):
    """One packet -> a feed.Tick (or None for a packet type this decoder does not know, reported by the caller).
    dividers: {exchange_id: divider} from the auth response. symbols: {"segment|token": symbol}."""
    from ..feed import AUCTION, INDEX as K_INDEX, MARKET_STATUS as K_STATUS, QUOTE, Tick
    h = header(packet)
    code, exch, level = h["code"], h["exchange_id"], h["level"]
    seg = EXCHANGES.get(exch, str(exch))
    div = float(dividers.get(exch) or DEFAULT_DIVIDER)
    symbols = symbols or {}
    if h["bitmask_length"]:
        # the doc defines only full messages (bitmask_length 0); a partial update's layout is not documented, so it is
        # refused (a decode problem, the raw frame kept) rather than read at the full packet's offsets
        raise ProtocolError("bitmask_length %d: a partial-update packet, whose layout is not documented"
                            % h["bitmask_length"])
    if code in (MSG_MARKET_OPEN, MSG_MARKET_CLOSE):
        st = 1 if code == MSG_MARKET_OPEN else 2
        return Tick(K_STATUS, recv_ns, segment=seg, status_code=st, status=MARKET_STATUS[st], extra={"message_code": code})
    if code == MSG_STATUS:
        _need(packet, HEADER_SIZE + STATUS.size, "market status")
        st, txt = STATUS.unpack_from(packet, HEADER_SIZE)
        return Tick(K_STATUS, recv_ns, segment=seg, status_code=st, status=MARKET_STATUS.get(st, _text(txt) or "code %d" % st))
    if code == MSG_INDEX:
        _need(packet, HEADER_SIZE + INDEX.size, "index")
        (token, o, c, hi, lo, value, ltt, yh, yl, ncp, _mcap, prec, mult, name) = INDEX.unpack_from(packet, HEADER_SIZE)
        nm = _text(name)
        tok = str(token)
        return Tick(K_INDEX, recv_ns, segment=seg, token=tok,
                    symbol=symbols.get("%s|%s" % (seg, tok)) or symbols.get("%s|%s" % (seg, nm)) or nm or None,
                    ltp=value / div, open=o / div, high=hi / div, low=lo / div, close=c / div, exchange_time_raw=_when(ltt),
                    level=level, extra={"name": nm, "precision": prec, "net_change_pct": ncp / 100.0})
    if code == MSG_CAS:
        _need(packet, HEADER_SIZE + CAS.size, "auction")
        token, ref, imb, imb_mkt = CAS.unpack_from(packet, HEADER_SIZE)
        tok = str(token)
        return Tick(AUCTION, recv_ns, segment=seg, token=tok, symbol=symbols.get("%s|%s" % (seg, tok)), ltp=ref / div if ref else None,
                    extra={"imbalance_qty": imb, "imbalance_qty_at_market": imb_mkt})
    if code != MSG_PICTURE:
        return None
    if level == LEVEL_MINI:
        _need(packet, HEADER_SIZE + MINI.size, "mini touch line")
        token, ltt, ltp, ltq, close, ncp, nc, lot, prec, mult = MINI.unpack_from(packet, HEADER_SIZE)
        tok = str(token)
        return Tick(QUOTE, recv_ns, segment=seg, token=tok, symbol=symbols.get("%s|%s" % (seg, tok)), ltp=ltp / div,
                    last_qty=ltq, close=close / div, exchange_time_raw=_when(ltt), level=level,
                    extra={"close_raw": close, "net_change": nc / div, "net_change_pct": ncp / 100.0, "lot": lot,
                           "precision": prec})
    _need(packet, 144, "market picture")
    (token, tbq, tsq, vol, ltt, lut, o, c, hi, lo, ltp, ltq, avg, _ind, nbuy, nsell, _trd, ncp, oi, ttv, nc, uc, lc, yh, yl,
     lot, prec, mult) = PICTURE.unpack_from(packet, HEADER_SIZE)
    if level == LEVEL_TOUCH:
        nbuy, nsell = 1, 1
    end = min(h["length"], len(packet))
    rows, off = [], 144
    while len(rows) < nbuy + nsell and off + DEPTH_ROW.size <= end:
        q, p, n = DEPTH_ROW.unpack_from(packet, off)
        rows.append((p / div, q, n))
        off += DEPTH_ROW.size
    buy, sell = rows[:nbuy], rows[nbuy:]
    best_bid = next(((p, q) for p, q, _ in buy if p > 0 and q > 0), None)
    best_ask = next(((p, q) for p, q, _ in sell if p > 0 and q > 0), None)
    tok = str(token)
    return Tick(QUOTE, recv_ns, segment=seg, token=tok, symbol=symbols.get("%s|%s" % (seg, tok)), ltp=ltp / div, last_qty=ltq,
                volume=vol, open=o / div, high=hi / div, low=lo / div, close=c / div, avg_price=avg / div,
                bid=best_bid[0] if best_bid else None, bid_qty=best_bid[1] if best_bid else None,
                ask=best_ask[0] if best_ask else None, ask_qty=best_ask[1] if best_ask else None,
                total_buy_qty=tbq, total_sell_qty=tsq, depth={"buy": buy, "sell": sell},
                upper_band=uc / div if uc else None, lower_band=lc / div if lc else None, open_interest=oi or None,
                exchange_time_raw=_when(ltt), update_time_raw=_when(lut), level=level,
                extra={"net_change": nc / div, "net_change_pct": ncp / 100.0, "traded_value": ttv / div, "lot": lot,
                       "precision": prec, "depth_rows_missing": nbuy + nsell - len(rows)})


def decode_frame(frame, dividers, recv_ns, symbols=None):
    """A binary frame -> (ticks, problems). One bad packet is a problem, never the end of the frame."""
    packets, leftover = split_batch(frame)
    ticks, problems = [], []
    for p in packets:
        try:
            t = decode_packet(p, dividers, recv_ns, symbols)
        except (ProtocolError, struct.error) as err:
            problems.append("bad packet: %s" % err)
            continue
        if t is None:
            problems.append("unknown message code %d (level %d)" % (header(p)["code"], header(p)["level"]))
        else:
            ticks.append(t)
    if leftover:
        problems.append("%d trailing bytes not a whole packet" % len(leftover))
    return ticks, problems


# ---------------------------------------------------------------- text (JSON) control messages

def auth_message(ucc, sid, now_ms):
    """The first message after the socket opens. sid is the session id from tradeApiValidate (never logged)."""
    return json.dumps({"user": ucc, "auth": sid, "format": "native_batch", "source": "NEOTRADEAPI", "platform": "Web",
                       "version": "1.2.3", "sdk_version": 2, "sdk_date": "2026-08-07T09:41:17.667Z",
                       "conn_req_time": int(now_ms), "sessionValidation": False})


def control_message(event, keys, ack_symbol=True):
    msg = {"event": event, "inputtoken": ",".join(keys)}
    if ack_symbol and not event.startswith("unsubscribe"):
        msg["ack_symbol"] = True
    return json.dumps(msg)


def subscribe_message(mode, keys):
    return control_message(MODES[mode][0], keys)


def unsubscribe_message(mode, keys):
    return control_message(MODES[mode][1], keys)


def snapshot_message(mode, keys):
    return control_message(MODES[mode][2], keys)


def parse_text(text):
    """A text frame -> {"type": auth_ok | auth_connect | auth_failed | ack | other | invalid, ...}."""
    try:
        doc = json.loads(text)
    except ValueError:
        return {"type": "invalid", "text": text[:200]}
    if not isinstance(doc, dict):
        return {"type": "other", "doc": doc}
    code = doc.get("message_code")
    if code in (MSG_AUTH_OK, MSG_AUTH_CONNECT):
        if doc.get("format") == "native_fallback":
            return {"type": "auth_failed", "message": "server downgraded to native_fallback (not supported)", "doc": doc}
        dividers = {}
        for name, info in (doc.get("exchanges") or {}).items():
            info = info if isinstance(info, dict) else {}
            exch = info.get("value", EXCHANGE_IDS.get(name))
            if exch is not None:
                dividers[int(exch)] = info.get("divider") or DEFAULT_DIVIDER
        return {"type": "auth_ok" if code == MSG_AUTH_OK else "auth_connect", "dividers": dividers, "doc": doc}
    if code == MSG_AUTH_FAILED:
        return {"type": "auth_failed", "message": str(doc.get("message", "")), "doc": doc}
    if code == MSG_SUBSCRIBE_ACK:
        syms = doc.get("trading_symbols") or {}
        if not syms and isinstance(doc.get("data"), dict):
            for k, v in doc["data"].items():
                ts = (v or {}).get("trading_symbols") if isinstance(v, dict) else None
                if isinstance(ts, str):
                    syms[k] = ts
                elif isinstance(ts, dict):
                    syms.update({kk: vv for kk, vv in ts.items() if isinstance(vv, str)})
        keys = set(syms)
        if isinstance(doc.get("data"), dict):
            keys |= {k for k in doc["data"] if isinstance(k, str)}
        return {"type": "ack", "error_code": doc.get("error_code"), "description": doc.get("description"),
                "symbols": {k: v for k, v in syms.items() if isinstance(k, str) and isinstance(v, str)},
                "keys": sorted(k for k in keys if isinstance(k, str)), "doc": doc}
    return {"type": "other", "doc": doc}
