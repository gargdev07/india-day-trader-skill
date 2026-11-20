"""The option chain recorder (fix plan B14): Kotak's NIFTY and BANKNIFTY option chains every 5 minutes during the
session, the intraday options history that does not exist for free.

    python -m india_quant.broker.kotak chain [--until 15:30] [--history-home H]

Endpoints (Kotak's official SDK kotakneoapi, neo_api_client/settings.py and docs/functions/market_data, read
19 Nov 2026), on the same host and with the same header as the historical candles (history.py): only the access token,
no TOTP / MPIN session:
  GET /market-data/1.0/watchlist/expiries      ?exchange=nse_fo&underlying=NIFTY     -> {"expiries": [ISO dates]}
  GET /market-data/1.0/watchlist/option-chain  ?exchange=nse_fo&underlying=NIFTY&expiry=YYYY-MM-DD&count=40
      -> {"common_data": {...}, "call": [...], "put": [...]}; count = strikes (a multiple of 10), 40 = ATM +- 20
The documented fields are kept as given; implied volatility, greeks and bid / ask are not in the response and are not
invented. Market data only: this module knows no order endpoint.

Store: <store>/chain/<date>/<UNDERLYING>.jsonl, one line per instrument per snapshot, appended; a snapshot that fails is
logged in <store>/chain/<date>/errors.jsonl and the next one is still taken.
"""

import datetime as _dt
import json
import time
from pathlib import Path

from . import history as H

EXPIRIES = "/market-data/1.0/watchlist/expiries"
CHAIN = "/market-data/1.0/watchlist/option-chain"
UNDERLYINGS = ("NIFTY", "BANKNIFTY")
STRIKES = 40
EVERY_MIN = 5
OPEN, CLOSE = _dt.time(9, 15), _dt.time(15, 30)
MAX_GAP_MIN = 10
RETRY_S = 30


def expiries(client, underlying):
    body = client.get_json(EXPIRIES, {"exchange": "nse_fo", "underlying": underlying}, "expiries %s" % underlying)
    return sorted(body.get("expiries") or [])


def chain(client, underlying, expiry, count=STRIKES):
    return client.get_json(CHAIN, {"exchange": "nse_fo", "underlying": underlying, "expiry": expiry, "count": count},
                           "option chain %s %s" % (underlying, expiry))


def _pick(d, *keys):
    for k in keys:
        if d.get(k) is not None:
            return d[k]
    return None


def rows(body, underlying, expiry, at):
    """Every call and put, one dict each. Kotak's live response uses short keys (inst / strkPrc / optType, quote o h l pc
    vol, oi cur prev; seen 20 Nov 2026), the documentation long ones (instrument / strikePrice / optionType ...): both
    are read. The first live recording kept only ltp and lot because only the long keys were read."""
    common = body.get("common_data") or {}
    spot = (body.get("spot") or {}).get("ltp")
    out = []
    for side in ("call", "put"):
        for x in body.get(side) or []:
            ins = x.get("inst") or x.get("instrument") or {}
            q = x.get("quote") or {}
            oi = x.get("oi") or x.get("openInterest") or {}
            out.append({"at": at, "underlying": underlying, "expiry": expiry,
                        "type": _pick(ins, "optType", "optionType"), "strike": _pick(ins, "strkPrc", "strikePrice"),
                        "neo": _pick(ins, "neoSymbol"), "symbol": _pick(ins, "symbol"), "moneyness": _pick(ins, "moneyness"),
                        "ltp": _pick(q, "ltp"), "open": _pick(q, "o", "open"), "high": _pick(q, "h", "high"),
                        "low": _pick(q, "l", "low"), "prev_close": _pick(q, "pc", "prevClose"),
                        "volume": _pick(q, "vol", "volume"), "oi": _pick(oi, "cur", "current"),
                        "oi_prev": _pick(oi, "prev", "previous"), "lot": common.get("mktLot"), "spot": spot})
    return out


def snapshot(client, home, now, underlyings=UNDERLYINGS, n_expiries=2, expiry_cache=None):
    """One snapshot of every underlying's nearest `n_expiries` chains, appended to the store. -> {underlying: rows}"""
    day = Path(home) / "chain" / now.date().isoformat()
    day.mkdir(parents=True, exist_ok=True)
    cache = expiry_cache if expiry_cache is not None else {}
    at = now.isoformat()
    got = {}
    for u in underlyings:
        try:
            if u not in cache:
                cache[u] = [e for e in expiries(client, u) if e >= now.date().isoformat()][:n_expiries]
            rs = []
            for e in cache[u]:
                rs += rows(chain(client, u, e), u, e, at)
            with open(day / ("%s.jsonl" % u), "a", encoding="utf-8", newline="\n") as fh:
                for r in rs:
                    fh.write(json.dumps(r, sort_keys=True) + "\n")
            got[u] = len(rs)
        except H.HistoryError as err:
            with open(day / "errors.jsonl", "a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps({"at": at, "underlying": u, "error": str(err)}) + "\n")
            got[u] = 0
    return got


def slots(day):
    """The snapshot times of a session: 09:15, 09:20, ... 15:30 IST."""
    t = _dt.datetime.combine(day, OPEN, H.IST)
    end = _dt.datetime.combine(day, CLOSE, H.IST)
    out = []
    while t <= end:
        out.append(t)
        t += _dt.timedelta(minutes=EVERY_MIN)
    return out


def record(client, home, until=CLOSE, clock=None, sleep=time.sleep, log=print, underlyings=UNDERLYINGS):
    """Take a snapshot at every 5-minute slot from now to `until`. -> {"snapshots", "rows"}."""
    clock = clock or (lambda: _dt.datetime.now(H.IST))
    now = clock()
    cache, n, total = {}, 0, 0
    for t in slots(now.date()):
        if t.time() > until:
            break
        wait = (t - clock()).total_seconds()
        if wait < -60:
            continue                                           # a slot already passed when the recorder started
        if wait > 0:
            sleep(wait)
        got = snapshot(client, home, clock(), underlyings, expiry_cache=cache)
        # an underlying that failed (20 Nov 2026: the PC's internet dropped twice for 10-15 minutes) is retried every
        # RETRY_S until the next slot is near, so a short drop costs one try, not a whole 5-minute slot
        nxt = t + _dt.timedelta(minutes=EVERY_MIN)
        missing = [u for u, k in got.items() if not k]
        while missing and (nxt - clock()).total_seconds() > RETRY_S + 15:
            sleep(RETRY_S)
            again = snapshot(client, home, clock(), tuple(missing), expiry_cache=cache)
            got.update({u: k for u, k in again.items() if k})
            missing = [u for u, k in again.items() if not k]
        n += 1
        total += sum(got.values())
        log("%s chain snapshot: %s" % (t.strftime("%H:%M"), got))
    return {"snapshots": n, "rows": total}


def gaps(home, day, underlyings=UNDERLYINGS):
    """B14's done-criterion: the largest gap between recorded snapshots, per underlying, over the whole session."""
    out = {}
    for u in underlyings:
        p = Path(home) / "chain" / day.isoformat() / ("%s.jsonl" % u)
        times = set()
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    times.add(_dt.datetime.fromisoformat(json.loads(line)["at"]))
        pts = [_dt.datetime.combine(day, OPEN, H.IST)] + sorted(times) + [_dt.datetime.combine(day, CLOSE, H.IST)]
        worst = max(((b - a).total_seconds() / 60 for a, b in zip(pts, pts[1:])), default=None)
        out[u] = {"snapshots": len(times), "largest_gap_min": round(worst, 1) if worst is not None else None,
                  "ok": bool(times) and worst is not None and worst <= MAX_GAP_MIN}
    return out
