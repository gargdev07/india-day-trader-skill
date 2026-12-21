"""Pure historical candle-quality checks and read-only quarantine input, shared by research and recorder audit."""

import json
from pathlib import Path

TICK = 0.05
MIN_CANDLES = 60
VOLUME_OVER = 0.02          # Kotak above NSE's total: impossible for real candles
VOLUME_SHORT = 0.10         # Kotak below NSE's total by more: candles are missing
OPEN_TOL = 0.001


def _near(a, b, rel, ticks=2):
    return abs(a - b) <= max(abs(b) * rel, ticks * TICK + 1e-9)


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


def quarantine_path(home):
    return Path(home) / "quarantine.json"


def load_quarantine(home):
    """{symbol: {date ISO: [failed checks]}} ({} when none)."""
    p = quarantine_path(home)
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("days", {})
    except (OSError, ValueError):
        return {}


