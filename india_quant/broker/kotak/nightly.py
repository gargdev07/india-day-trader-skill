"""The nightly Kotak data run (fix plan B13): after NSE's bhavcopy is in qdata, bring the Kotak store up to date and
check it.

    python -m india_quant.broker.kotak nightly [--date D]

For the month's liquid100 point-in-time members (protocol v21's rule, size 100) plus the Nifty 50 and Nifty Bank:
  1. 5-minute and daily candles from the day after the last stored one (at most 30 days back for a new member) to D;
  2. the bhavcopy check (quality.py) on every 5-minute stock-day fetched, which updates the quarantine;
  3. Kotak's daily candles against the bhavcopy (open, high, low, close within 0.1 %, as qdata adjusts them);
  4. one report, <store>/quality/<D>.json, and one line in <store>/nightly.jsonl.

The access token is asked hidden by __main__ and lives in memory only. Nothing here can place an order.
"""

import datetime as _dt
import json
from pathlib import Path

from . import history as H
from . import quality as Q

INDICES = ("Nifty 50", "Nifty Bank")
NEW_MEMBER_DAYS = 30
DAILY_TOL = 0.001


def liquid_members(data_root, day, size=100):
    """The liquid100_pit members for `day`'s month (computed only from sessions before the month's first session)."""
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    from ...research import data as D
    t = pq.read_table(Path(data_root) / "processed" / "cash_eq_adjusted.parquet",
                      columns=["date", "symbol", "close_raw", "volume"], filters=[("date", "<=", day)])
    funds = D.fund_units(data_root) or set()
    t = t.sort_by([("symbol", "ascending"), ("date", "ascending")])
    raw = {}
    for d, s, c, v in zip(t["date"].to_pylist(), t["symbol"].to_pylist(), t["close_raw"].to_pylist(),
                          pc.fill_null(t["volume"], 0).to_pylist()):
        if s in funds or c is None:
            continue
        x = raw.setdefault(s, ([], [], []))
        x[0].append(d)
        x[1].append(c)
        x[2].append(c * v)
    calendar = sorted({d for x in raw.values() for d in x[0]})
    u = D.liquid_universe(raw, calendar, size=size, lookback=63, min_price=50.0)
    month = max((m for m in u if m <= day), default=None)
    return sorted(u.get(month, {})) if month else []


def window(home, symbol, interval, day):
    """(start, end) still to fetch for the symbol, or None when the store already reaches `day`."""
    r = H.stored_range(home, interval, symbol)
    start = (r[1] + _dt.timedelta(days=1)) if r else day - _dt.timedelta(days=NEW_MEMBER_DAYS)
    return None if start > day else (start, day)


def check_daily(home, data_root, symbols, start, end):
    """Kotak's daily candles against the bhavcopy. -> {"days", "ok", "mismatches": {symbol: [date]}}."""
    nse = Q.bhavcopy(data_root, symbols, start, end)
    out = {"days": 0, "ok": 0, "mismatches": {}}
    for s in symbols:
        for r in H.read(home, "D", s):
            d = r["t"].date()
            n = nse.get(s, {}).get(d)
            if not (start <= d <= end) or n is None:
                continue
            out["days"] += 1
            if all(Q._near(r[k], n[x], DAILY_TOL) for k, x in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close"))):
                out["ok"] += 1
            else:
                out["mismatches"].setdefault(s, []).append(d.isoformat())
    return out


def run(client, home, data_root, day, resolve, log=print, *, qualification_only=False, repair_from=None):
    """One nightly run for `day`. resolve(symbols) -> ([(symbol, neosymbol)], {symbol: why skipped}).
    -> the report dict (also written to <store>/quality/<day>.json and <store>/nightly.jsonl)."""
    from ...data.atomic import publish_text
    from ...ops.qualification import START, required_symbols
    home = Path(home)
    required = set(required_symbols(day))
    if qualification_only and not required:
        raise ValueError("No prospective qualification session in scope")
    if repair_from is not None and (not qualification_only or not START <= repair_from <= day):
        raise ValueError("Repair dates must be within the prospective qualification window")
    members = sorted(required if qualification_only else set(liquid_members(data_root, day)) | required)
    targets, skipped = resolve(members)
    indices = INDICES[:1] if qualification_only else INDICES
    targets = list(targets) + [(x, "nse_cm|%s" % x) for x in indices]
    fetched, errors, first = {}, {}, day
    for sym, neo in targets:
        for interval in (("5min",) if qualification_only else ("5min", "D")):
            w = (repair_from, day) if repair_from is not None else window(home, sym, interval, day)
            if w is None:
                continue
            if qualification_only:
                w = max(w[0], START), w[1]
            r = H.fetch(client, home, sym, neo, interval, w[0], w[1], log=log, resume=False)
            fetched.setdefault(sym, {})[interval] = {"from": w[0].isoformat(), "candles": r["candles"]}
            if r["errors"]:
                errors.setdefault(sym, []).extend(r["errors"])
            if interval == "5min":
                first = min(first, w[0])
    stocks = [s for s, _ in targets if s not in INDICES]
    rep = Q.run(home, data_root, stocks, first, day)
    rep.update({"kind": "qualification-nightly" if qualification_only else "nightly", "day": day.isoformat(), "members": len(members), "skipped": skipped,
                "fetched": fetched, "fetch_errors": errors,
                "daily_candles": {"days": 0, "ok": 0, "mismatches": {}} if qualification_only else check_daily(home, data_root, stocks, first, day), "requests": client.requests})
    p = home / "quality" / (("qualification-" if qualification_only else "") + day.isoformat() + ".json")
    p.parent.mkdir(parents=True, exist_ok=True)
    publish_text(p, json.dumps(rep, indent=1, default=str) + "\n")
    line = {k: rep[k] for k in ("at", "day", "members", "totals", "failed_checks", "requests")}
    line["fetch_errors"] = len(errors)
    with open(home / ("qualification_nightly.jsonl" if qualification_only else "nightly.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(line, default=str) + "\n")
    return rep
