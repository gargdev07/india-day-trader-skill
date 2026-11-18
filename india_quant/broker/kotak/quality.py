"""Kotak history against NSE's bhavcopy (fix plan B13): which stored days can be trusted, and how Kotak adjusts.

Every check compares the store (`history.py`, ../market_history/kotak) with qdata's processed cash table, which is
NSE's own bhavcopy (read only). One report per run; a day that fails a hard check is QUARANTINED in
<store>/quarantine.json and `history.load_days` never returns it.

Prices. Kotak serves past candles ADJUSTED for splits and bonuses as of the day they are fetched (measured on
ADANIPOWER's 1:5 split of 22 Sep 2025: the 19 Sep candles are at Rs 135, not the Rs 676 it traded at), and volumes NOT
adjusted. qdata's adjusted columns follow the same convention for prices (adjusted = as traded x adj_factor, the factor
relative to the latest session), so a Kotak price compares with qdata's adjusted price, and Kotak's volume with qdata's
volume x adj_factor (as traded). `adjustment` measures this on every day with a factor below 1, so a change in Kotak's
convention shows up as a failed check, not as silently wrong data.

Hard checks (a failure quarantines the day):
  * candles: at least 60 of the 75 five-minute candles 09:15-15:25
  * range: every candle's high and low inside the day's NSE low and high (2 ticks of tolerance)
  * volume: on a complete day (last candle 15:25), the candles' total volume (a 09:10 pre-open candle included) at most
    2 % above NSE's, as traded, and at most 10 % below it. The fix plan said within 2 % both ways; measured on 8 stocks
    over 2021-2026, Kotak is short of NSE by 2-7 % on about 7 % of complete days, never over, because NSE's total also
    holds the block-deal windows and the 15:40-16:00 closing session, which have no candle. A shortfall of 2-10 % is
    reported (short_over_2_pct), not quarantined; more than 10 % short means candles are missing
  * a TRUNCATED day (no 15:25 candle) is reported, not quarantined, and its volume is not judged. Measured 18 Nov 2026:
    from August 2026 Kotak serves every day only to the 15:10 candle (15:15-15:25 missing), while every earlier month
    runs to 15:25. Intraday strategies exit at the 15:10 candle's open, so they are unaffected; anything that needs the
    last 15 minutes must not use these days
Reported, never a failure:
  * open: the first candle's open against NSE's open. NSE's open is the pre-open auction price; Kotak serves a 09:10
    pre-open candle on older days only (measured: Nov 2021 yes, 2025-2026 no), so on recent days the 09:15 candle opens
    at the first continuous trade, a few ticks away
  * candle count and the last candle's time
  * close_gap: the last candle's close against NSE's official close (the closing price is a 30-minute weighted average,
    not the last trade, so a gap is normal and is the number a strategy exiting at 15:10 must live with)
  * high / low: NSE's day high and low against the candles' (a candle missing near the close can miss the extreme)
"""

import datetime as _dt
import json
from pathlib import Path

from . import history as H

TICK = 0.05
MIN_CANDLES = 60
VOLUME_OVER = 0.02          # Kotak above NSE's total: impossible for real candles
VOLUME_SHORT = 0.10         # Kotak below NSE's total by more: candles are missing
OPEN_TOL = 0.001


def _near(a, b, rel, ticks=2):
    return abs(a - b) <= max(abs(b) * rel, ticks * TICK + 1e-9)


def bhavcopy(data_root, symbols, start, end):
    """{symbol: {date: {"open", "high", "low", "close", "volume" (all ADJUSTED as qdata stores them), "volume_raw",
    "close_raw", "adj_factor"}}} from qdata's processed cash table (read only)."""
    import pyarrow.parquet as pq
    p = Path(data_root) / "processed" / "cash_eq_adjusted.parquet"
    t = pq.read_table(p, columns=["date", "symbol", "open", "high", "low", "close", "close_raw", "volume", "adj_factor"],
                      filters=[("symbol", "in", list(symbols)), ("date", ">=", start), ("date", "<=", end)]).to_pylist()
    out = {}
    for r in t:
        f = r["adj_factor"] or 1.0
        out.setdefault(r["symbol"], {})[r["date"]] = dict(r, volume_raw=r["volume"] * f)
    return out


def day_candles(rows):
    """{date: [candle]} of the 5-minute candles inside 09:10 (the pre-open candle, on older days) to 15:25."""
    out = {}
    for r in rows:
        m = r["t"].hour * 60 + r["t"].minute
        if 9 * 60 + 10 <= m <= 15 * 60 + 25:
            out.setdefault(r["t"].date(), []).append(r)
    return out


def check_day(candles, nse):
    """One stock-day. -> {"ok", "failed": [check], "checks": {...}}. `nse` is a bhavcopy() row (or None)."""
    if nse is None:
        return {"ok": False, "failed": ["no_bhavcopy"], "checks": {}}
    c = sorted(candles, key=lambda r: r["t"])
    hi, lo = max(r["h"] for r in c), min(r["l"] for r in c)
    vol = sum(r["v"] or 0 for r in c)
    complete = c[-1]["t"].strftime("%H:%M") == "15:25"
    ch = {
        "candles": {"ok": sum(1 for r in c if r["t"].strftime("%H:%M") >= "09:15") >= MIN_CANDLES, "value": len(c),
                    "last": c[-1]["t"].strftime("%H:%M")},
        "range": {"ok": hi <= nse["high"] + 2 * TICK + 1e-9 and lo >= nse["low"] - 2 * TICK - 1e-9,
                  "candles_high_low": [hi, lo], "nse_high_low": [nse["high"], nse["low"]]},
        "open": {"report_only": True, "first_candle": c[0]["t"].strftime("%H:%M"), "kotak": c[0]["o"], "nse": nse["open"],
                 "within_0_1_pct": _near(c[0]["o"], nse["open"], OPEN_TOL)},
        "volume": {"ok": not complete or (nse["volume_raw"] > 0 and -VOLUME_SHORT <= vol / nse["volume_raw"] - 1 <= VOLUME_OVER),
                   "short_over_2_pct": bool(complete and nse["volume_raw"] and vol / nse["volume_raw"] - 1 < -0.02),
                   "judged": complete, "kotak": vol, "nse": nse["volume_raw"],
                   "diff_pct": round((vol / nse["volume_raw"] - 1) * 100, 3) if nse["volume_raw"] else None},
        "close_gap": {"report_only": True, "last_candle": c[-1]["t"].strftime("%H:%M"), "last_close": c[-1]["c"],
                      "nse_close": nse["close"], "gap_pct": round((c[-1]["c"] / nse["close"] - 1) * 100, 3)},
        "truncated": {"report_only": True, "value": not complete, "last_candle": c[-1]["t"].strftime("%H:%M")},
        "high_low": {"report_only": True, "high_diff": round(hi - nse["high"], 4), "low_diff": round(lo - nse["low"], 4)},
    }
    failed = [k for k, v in ch.items() if not v.get("report_only") and not v["ok"]]
    return {"ok": not failed, "failed": failed, "checks": ch}


def adjustment(candles_by_day, nse_by_day):
    """How Kotak adjusts, measured on days qdata adjusted (factor < 1). -> {"days", "prices_adjusted", "volumes_raw"}
    counts, so a change in Kotak's convention is visible."""
    n = adj_p = raw_v = 0
    for d, c in candles_by_day.items():
        r = nse_by_day.get(d)
        if not r or (r["adj_factor"] or 1.0) >= 0.999:
            continue
        n += 1
        adj_p += _near(max(x["h"] for x in c), r["high"], 0.005)     # the open is an auction price: the high is not
        tot = sum(x["v"] or 0 for x in c)
        raw_v += r["volume_raw"] > 0 and abs(tot / r["volume_raw"] - 1) <= 0.05
    return {"days": n, "prices_adjusted": adj_p, "volumes_raw": raw_v}


# ---------------------------------------------------------------- quarantine

def quarantine_path(home):
    return Path(home) / "quarantine.json"


def load_quarantine(home):
    """{symbol: {date ISO: [failed checks]}} ({} when none)."""
    p = quarantine_path(home)
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("days", {})
    except (OSError, ValueError):
        return {}


def save_quarantine(home, days):
    from ...data.atomic import publish_text
    doc = {"note": "Kotak 5-minute stock-days that failed the bhavcopy check (india_quant.broker.kotak.quality): never "
                   "used by research. Re-checked, and released, on every quality run.",
           "updated": _dt.datetime.now(H.IST).isoformat(), "days": days}
    publish_text(quarantine_path(home), json.dumps(doc, indent=1, sort_keys=True) + "\n")


# ---------------------------------------------------------------- one run

def run(home, data_root, symbols, start, end, interval="5min"):
    """Check every stored stock-day in [start, end]. Updates the quarantine (a day that now passes is released).
    -> report dict."""
    nse = bhavcopy(data_root, symbols, start, end)
    q = load_quarantine(home)
    per, totals, adj = {}, {"days": 0, "ok": 0, "quarantined": 0, "no_bhavcopy": 0, "truncated": 0}, {"days": 0, "prices_adjusted": 0,
                                                                                         "volumes_raw": 0}
    fails = {}
    for s in symbols:
        days = {d: c for d, c in day_candles(H.read(home, interval, s)).items() if start <= d <= end}
        if not days:
            continue
        a = adjustment(days, nse.get(s, {}))
        for k in adj:
            adj[k] += a[k]
        bad = {}
        for d, c in sorted(days.items()):
            r = check_day(c, nse.get(s, {}).get(d))
            totals["days"] += 1
            totals["truncated"] += bool(r["checks"].get("truncated", {}).get("value"))
            if r["ok"]:
                totals["ok"] += 1
                q.get(s, {}).pop(d.isoformat(), None)
                continue
            if r["failed"] == ["no_bhavcopy"]:
                totals["no_bhavcopy"] += 1          # qdata has not published the day yet: not judged, not quarantined
                continue
            totals["quarantined"] += 1
            bad[d.isoformat()] = r["failed"]
            for f in r["failed"]:
                fails[f] = fails.get(f, 0) + 1
            q.setdefault(s, {})[d.isoformat()] = r["failed"]
        per[s] = {"days": len(days), "quarantined": bad}
    save_quarantine(home, {s: v for s, v in q.items() if v})
    return {"at": _dt.datetime.now(H.IST).isoformat(), "interval": interval, "from": start.isoformat(),
            "to": end.isoformat(), "symbols": len(per), "totals": totals, "failed_checks": fails,
            "adjustment": adj, "per_symbol": per}


def write_report(home, report):
    from ...data.atomic import publish_text
    p = Path(home) / "quality" / ("%s.json" % report["at"][:10])
    p.parent.mkdir(parents=True, exist_ok=True)
    publish_text(p, json.dumps(report, indent=1, default=str) + "\n")
    return p
