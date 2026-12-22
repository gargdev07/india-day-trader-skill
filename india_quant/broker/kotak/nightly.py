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


def qualification_windows(home, symbol, day, repair_from=None):
    """Fetch only missing session ranges, including gaps before the latest stored timestamp."""
    from ... import calendar as cal
    from ...ops.qualification import START, candle_gaps
    if repair_from is not None:
        return [(repair_from, day)]
    sessions = cal.trading_days(START, day)
    path = H._path(home, '5min', symbol)
    missing = candle_gaps(path, sessions)
    windows = []
    start = end = None
    for session in sessions:
        if str(session) in missing:
            start = start or session
            end = session
        elif start is not None:
            windows.append((start, end))
            start = end = None
    if start is not None:
        windows.append((start, end))
    return windows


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
    from ...ops.qualification import START, required_symbols, candle_gaps
    home = Path(home)
    required = set(required_symbols(day))
    if qualification_only and not required:
        raise ValueError("No prospective qualification session in scope")
    if repair_from is not None and (not qualification_only or not START <= repair_from <= day):
        raise ValueError("Repair dates must be within the prospective qualification window")
    members = sorted(required if qualification_only else set(liquid_members(data_root, day)) | required)
    local_only = client is None
    if local_only:
        if not qualification_only or repair_from is not None or resolve is not None:
            raise ValueError("Local recheck requires a qualification run without refetch")
        targets, skipped = [], {}
    else:
        targets, skipped = resolve(members.copy())
    targets = list(targets)
    indices = INDICES[:1] if qualification_only else INDICES
    if qualification_only and not local_only:
        skipped = dict(skipped)
        seen, instruments = set(), {"nse_cm|%s" % x for x in indices}
        for sym, neo in targets:
            if (sym not in required or sym in seen or sym in skipped
                    or not isinstance(neo, str) or not neo.strip()
                    or neo != neo.strip() or neo in instruments):
                raise ValueError("Invalid or ambiguous qualification instrument mapping")
            seen.add(sym)
            instruments.add(neo)
        for sym in sorted(required - seen):
            skipped.setdefault(sym, "Missing from resolver response")
    if not local_only:
        targets += [(x, "nse_cm|%s" % x) for x in indices]
    fetched, errors, first = {}, {}, day
    for sym, neo in targets:
        for interval in (("5min",) if qualification_only else ("5min", "D")):
            if qualification_only:
                windows = qualification_windows(home, sym, day, repair_from)
            else:
                w = window(home, sym, interval, day)
                windows = [w] if w else []
            for w in windows:
                r = H.fetch(client, home, sym, neo, interval, w[0], w[1], log=log, resume=False)
                summary = fetched.setdefault(sym, {}).setdefault(interval, {"from": w[0].isoformat(), "candles": 0, "windows": []})
                summary["candles"] += r["candles"]
                summary["windows"].append([str(w[0]), str(w[1])])
                if r["errors"]:
                    errors.setdefault(sym, []).extend(r["errors"])
                if interval == "5min":
                    first = min(first, w[0])
    stocks = members if qualification_only else [s for s, _ in targets if s not in INDICES]
    if qualification_only:
        from ... import calendar as cal
        from ...ops.alerts import last_nightly_session
        sessions=cal.trading_days(START,day)
        gaps={sym:candle_gaps(H._path(home,'5min',sym),sessions) for sym in [*members, *indices]}
        gaps={sym:missing for sym,missing in gaps.items() if missing}
        if local_only and gaps:
            # Leave the prior report intact until a real collection has finished.
            return None
        published=last_nightly_session(data_root)
        checked_through=min(day,published) if published else None
        # Do not quarantine unverified dates. Recheck all already collected prospective
        # dates once their references arrive, even when there is nothing new to fetch.
        rep={'at':_dt.datetime.now(cal.ist()).isoformat(),'totals':{'days':0,'ok':0,'quarantined':0,'no_bhavcopy':0,'truncated':0},'failed_checks':{}}
        if checked_through and checked_through>=START:
            try:
                rep=Q.run(home,data_root,stocks,START,checked_through)
            except Exception as exc:
                # Preserve the collection outcome without claiming a completed quality check.
                rep['quality_error']=type(exc).__name__
                checked_through=None
        rep.update(collection_complete=not gaps and not skipped and not errors,
                   local_recheck=local_only,
                   planned_symbols=[*members, *indices],
                   slot_gaps=gaps,reference_through=str(published) if published else None,
                   quality_pending_dates=[str(d) for d in sessions if not checked_through or d>checked_through],
                   qualification_evidence=False)
    else:
        rep = Q.run(home, data_root, stocks, first, day)
    rep.update({"kind": "qualification-nightly" if qualification_only else "nightly", "day": day.isoformat(), "members": len(members), "skipped": skipped,
                "fetched": fetched, "fetch_errors": errors,
                "daily_candles": {"days": 0, "ok": 0, "mismatches": {}} if qualification_only else check_daily(home, data_root, stocks, first, day), "requests": 0 if local_only else client.requests})
    p = home / "quality" / (("qualification-" if qualification_only else "") + day.isoformat() + ".json")
    p.parent.mkdir(parents=True, exist_ok=True)
    publish_text(p, json.dumps(rep, indent=1, default=str) + "\n")
    line = {k: rep[k] for k in ("at", "day", "members", "totals", "failed_checks", "requests")}
    line["fetch_errors"] = len(errors)
    with open(home / ("qualification_nightly.jsonl" if qualification_only else "nightly.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(line, default=str) + "\n")
    return rep
