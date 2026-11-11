"""NSE end-of-day pipeline: raw -> validated -> processed, with reports.

    python -m india_quant.data ingest --start 2021-11-01 --end 2026-10-30         # raw store, both segments
    python -m india_quant.data build --start 2021-11-01 --end 2026-10-30          # validated per-day Parquet
    python -m india_quant.data process                                             # adjusted cash, masters, corp actions
    python -m india_quant.data report --start 2021-11-01 --end 2026-10-30          # completeness + quality

Layout under --root (default ./data, git-ignored):
    raw/nse/{cm,fo}/YYYY-MM-DD.csv.zip (+ .meta.json)            immutable, as downloaded
    validated/{cm,fo}/YYYY-MM-DD.parquet                          every row, normalised, with quality flags
    processed/cash_eq_adjusted.parquet                            EQ series, back-adjusted, valid rows only
    processed/corporate_actions.parquet, instruments_cash.parquet, fo_contracts.parquet
    reports/completeness.json / .md, quality.json

Every validated file records the raw file's sha256 and the parser version; a
validated file is rebuilt only when either changes.
"""

import argparse
import datetime as _dt
import json
import sys
from pathlib import Path

from . import nse, quality, yahoo
from .atomic import publish_parquet, publish_text
from .store import RawStore, STATUS_OK

PROCESS_VERSION = "process-2"   # 2: split/bonus candidates below 0.78 (was 0.6)
FO_MASTER_INSTRUMENTS = ("FUTIDX", "FUTSTK", "OPTIDX")   # stock options are added in Phase 5


def _pa():
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as e:                                 # research extra, not needed by the skills
        raise SystemExit("pyarrow is required for the validated/processed layers: pip install pyarrow") from e
    return pa, pq


def all_days(start, end):
    """Every calendar day. NSE sometimes trades at weekends (Budget days, Muhurat, special sessions), so
    a day is never skipped for being a Saturday or Sunday: NSE's own answer decides."""
    d, out = start, []
    while d <= end:
        out.append(d)
        d += _dt.timedelta(days=1)
    return out


# ---------------------------------------------------------------- ingest

RECHECK_DAYS = 3   # a "not published" answer this soon after the date may just mean "not yet"


def today_ist():
    return (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(hours=5, minutes=30)).date()


def needs_fetch(meta, d):
    """Never fetched; or recorded as not published within RECHECK_DAYS of the date (maybe only late)."""
    if meta is None:
        return True
    if meta["status"] == STATUS_OK:
        return False
    asked = _dt.datetime.fromisoformat(meta["retrieved_at"]).date()
    return (asked - d).days < RECHECK_DAYS


def ingest(store, fetcher, start, end, segments=("cm", "fo"), log=print, today=None, include_today=False):
    """Fetch every day before today (IST) that is not yet settled in the raw store. A file that
    still fails after the fetcher's retries is logged and skipped (nothing is stored, so the next
    run tries it again); the run goes on. -> (files fetched, {segment/date: error})."""
    done, failed, today = 0, {}, today or today_ist()
    for d in all_days(start, min(end, today if include_today else today - _dt.timedelta(days=1))):
        for seg in segments:
            m = store.meta("nse", seg, "%s.csv.zip" % d.isoformat())
            if needs_fetch(m, d):
                try:
                    nse.fetch(store, fetcher, seg, d, refetch=m is not None)
                except nse.NSEDataError as e:
                    failed["%s/%s" % (seg, d.isoformat())] = str(e)
                    log("  FAILED %s %s: %s (will be retried next run)" % (seg, d, e))
                    continue
                done += 1
                if done % 50 == 0:
                    log("  fetched %d files (at %s)" % (done, d))
    return done, failed


def settled_through(store, start, end, segments=("cm", "fo")):
    """The processed-data watermark: the last day up to which every day is settled. A day is a session when both segments
    are stored, a closed day when both were answered "not published"; anything else (one segment only, a failed or
    never-tried fetch) stops the watermark before it. A missing day is never assumed to be a holiday.
    -> (last session settled, [problems])."""
    last, problems = None, []
    for d in all_days(start, end):
        ms = [store.meta("nse", seg, "%s.csv.zip" % d.isoformat()) for seg in segments]
        st = [m["status"] if m else None for m in ms]
        if all(x == STATUS_OK for x in st):
            last = d
        elif all(x is not None and x != STATUS_OK for x in st):
            continue
        else:
            problems.append({"date": str(d), "segments": dict(zip(segments, st))})
            break
    return last, problems


# ---------------------------------------------------------------- reference: symbol changes

SYMBOL_CHANGES_URL = nse.BASE + "content/equities/symbolchange.csv"


def fetch_symbol_changes(store, fetcher, today=None):
    """NSE's symbol-change list (company, old, new, effective date), stored once per day it is fetched."""
    key = "symbolchange_%s.csv" % (today or today_ist()).isoformat()
    if store.meta("nse", "reference", key) is None:
        status, data = fetcher.get(SYMBOL_CHANGES_URL)
        if status != 200:
            raise nse.NSEDataError("symbolchange.csv answered %d" % status)
        store.put("nse", "reference", key, data, SYMBOL_CHANGES_URL)
    return key


def symbol_changes(store):
    """The latest stored list -> {old: [(effective date, new)]}, or {} if none was fetched."""
    import csv
    import io
    keys = [k for k in store.keys("nse", "reference") if k.startswith("symbolchange_")]
    if not keys:
        return {}
    text = store.read("nse", "reference", sorted(keys)[-1]).decode("utf-8-sig", "replace")
    out = {}
    for r in csv.reader(io.StringIO(text)):
        if len(r) < 4 or r[1].strip().upper() == "OLD SYMBOL":
            continue
        try:
            d = _dt.datetime.strptime(r[3].strip(), "%d-%b-%Y").date()
        except ValueError:
            continue
        out.setdefault(r[1].strip(), []).append((d, r[2].strip()))
    return out


def current_symbol(sym, d, changes):
    """The symbol a company trades under today, for a row traded as `sym` on date `d`. A change counts
    only for rows before its effective date, so a symbol later reused by another company is not merged."""
    seen = set()
    while sym in changes and sym not in seen:
        seen.add(sym)
        nxt = [(e, new) for e, new in changes[sym] if e > d]
        if not nxt:
            break
        e, sym = min(nxt)
        d = e                     # from the rename on, follow any later rename of the new symbol
    return sym


# ---------------------------------------------------------------- build (validated layer)

def _schema(pa, segment):
    common = [("date", pa.date32()), ("symbol", pa.string())]
    if segment == "cm":
        cols = common + [("series", pa.string()), ("isin", pa.string())] + \
            [(c, pa.float64()) for c in ("open", "high", "low", "close", "last", "prev_close")] + \
            [("volume", pa.int64()), ("turnover", pa.float64()), ("trades", pa.int64())]
    else:
        cols = common + [("instrument", pa.string()), ("expiry", pa.date32()), ("strike", pa.float64()),
                         ("option_type", pa.string())] + \
            [(c, pa.float64()) for c in ("open", "high", "low", "close", "settle")] + \
            [("contracts", pa.int64()), ("value", pa.float64()), ("oi", pa.int64()), ("oi_change", pa.int64()),
             ("underlying", pa.float64()), ("lot", pa.int64()), ("lot_source", pa.string())]
    cols += [("flags", pa.string()), ("valid", pa.bool_())]
    return pa.schema(cols)


def build_day(store, root, segment, d, force=False):
    """raw -> validated Parquet for one day. -> (status, flag counts)."""
    pa, pq = _pa()
    m = store.meta("nse", segment, "%s.csv.zip" % d.isoformat())
    if m is None:
        return "not_fetched", {}
    if m["status"] != STATUS_OK:
        return m["status"], {}
    out = Path(root) / "validated" / segment / ("%s.parquet" % d.isoformat())
    if out.exists() and not force:
        md = pq.read_metadata(out).metadata or {}
        if md.get(b"raw_sha256", b"").decode() == m["sha256"] and md.get(b"parser", b"").decode() == nse.PARSER_VERSION                 and md.get(b"quality", b"").decode() == quality.VERSION:
            return "cached", json.loads(md.get(b"flag_counts", b"{}").decode())
    data = store.read("nse", segment, m["key"])
    fmt, rows = (nse.parse_cm if segment == "cm" else nse.parse_fo)(data)
    counts = (quality.check_cash if segment == "cm" else quality.check_fo)(rows, d)
    for r in rows:
        r["valid"] = quality.is_valid(r)
        r["flags"] = ",".join(r["flags"])
    schema = _schema(pa, segment)
    table = pa.Table.from_pylist([{k: r.get(k) for k in schema.names} for r in rows], schema=schema)
    table = table.replace_schema_metadata({"raw_sha256": m["sha256"], "parser": nse.PARSER_VERSION,
                                           "quality": quality.VERSION,
                                           "source_format": fmt, "source_url": m["url"],
                                           "retrieved_at": m["retrieved_at"], "flag_counts": json.dumps(counts),
                                           "rows": str(len(rows))})
    out.parent.mkdir(parents=True, exist_ok=True)
    publish_parquet(table, out)
    return "built", counts


def build(store, root, start, end, segments=("cm", "fo"), log=print):
    summary = {}
    for d in all_days(start, end):
        for seg in segments:
            st, counts = build_day(store, root, seg, d)
            s = summary.setdefault(seg, {"days": {}, "flags": {}})
            s["days"][st] = s["days"].get(st, 0) + 1
            for f, n in counts.items():
                s["flags"][f] = s["flags"].get(f, 0) + n
    return summary


# ---------------------------------------------------------------- process (cash)

def _validated(root, segment):
    return sorted((Path(root) / "validated" / segment).glob("*.parquet"))


def process_cash(root, series=("EQ",), log=print, store=None, fetcher=None):
    """Valid EQ rows -> split/bonus-adjusted series, corporate actions and the cash instrument master.
    Candidates come from NSE's prices and ISINs; with a fetcher they are confirmed against Yahoo's split
    events, and only confirmed ones are adjusted. Without one, nothing is adjusted and every candidate
    is reported as unconfirmed."""
    pa, pq = _pa()
    by_sym, master, any_series = {}, {}, {}
    changes = symbol_changes(store) if store is not None else {}
    renamed = set()
    for p in _validated(root, "cm"):
        t = pq.read_table(p, columns=["date", "symbol", "series", "isin", "open", "high", "low", "close",
                                      "prev_close", "volume", "valid"]).to_pylist()
        for r in t:
            r["symbol_as_traded"] = r["symbol"]
            if changes:
                cur = current_symbol(r["symbol"], r["date"], changes)
                if cur != r["symbol"]:
                    renamed.add((r["symbol"], cur))
                    r["symbol"] = cur
            m = master.setdefault((r["symbol"], r["series"]), {"symbol": r["symbol"], "series": r["series"],
                                                               "isins": set(), "first": r["date"], "last": r["date"],
                                                               "days": 0})
            m["isins"].add(r["isin"] or "")
            m["first"], m["last"] = min(m["first"], r["date"]), max(m["last"], r["date"])
            m["days"] += 1
            if r["valid"]:
                if r["series"] in series:
                    by_sym.setdefault(r["symbol"], []).append(r)
                # a stock can leave EQ for BE/BZ and come back: follow its close in whatever series it
                # traded, or the move between series looks like a corporate action
                day = any_series.setdefault(r["symbol"], {})
                if r["date"] not in day or r["series"] in series:
                    day[r["date"]] = (r["close"], r["isin"])
    for rows in by_sym.values():
        rows.sort(key=lambda r: r["date"])
    cands = quality.split_candidates(
        {s: [(d, c, i) for d, (c, i) in sorted(days.items())] for s, days in any_series.items() if s in by_sym})
    confirmed_by = {}
    if fetcher is not None and store is not None and cands:
        dates = [r["date"] for rows in by_sym.values() for r in rows]
        lo, hi = min(dates), max(dates)
        for sym in sorted({c["symbol"] for c in cands}):
            confirmed_by[sym] = yahoo.splits(store, fetcher, sym, lo, hi)
    events, unconfirmed = quality.confirm(cands, confirmed_by)
    ev_by = {}
    for e in events:
        ev_by.setdefault(e["symbol"], []).append(e)
    adj = []
    suspect = {(u["symbol"], u["date"]) for u in unconfirmed}
    for s, rows in by_sym.items():
        f = quality.adjustment_factors([(r["date"],) for r in rows], ev_by.get(s, []))
        for r in rows:
            k = f[r["date"]]
            adj.append({"date": r["date"], "symbol": s, "symbol_as_traded": r["symbol_as_traded"],
                        "open": r["open"] * k, "high": r["high"] * k,
                        "low": r["low"] * k, "close": r["close"] * k, "close_raw": r["close"],
                        "volume": int(round((r["volume"] or 0) / k)) if k else r["volume"], "adj_factor": k,
                        "suspect_jump": (s, r["date"]) in suspect})   # unconfirmed split/bonus: exclude trades over it
    out = Path(root) / "processed"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"process": PROCESS_VERSION, "parser": nse.PARSER_VERSION,
            "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat(), "series": ",".join(series)}
    _write(pa, pq, out / "cash_eq_adjusted.parquet", adj, meta)
    _write(pa, pq, out / "corporate_actions.parquet", events, meta)
    _write(pa, pq, out / "split_candidates_unconfirmed.parquet", unconfirmed, meta)
    _write(pa, pq, out / "instruments_cash.parquet",
           [dict(m, isins="|".join(sorted(i for i in m["isins"] if i))) for m in master.values()], meta)
    return {"symbols": len(by_sym), "rows": len(adj), "split_candidates": len(cands),
            "splits_confirmed": sum(1 for e in events if e["kind"] == "split_bonus"),
            "isin_follow_ons": sum(1 for e in events if e["kind"] == "isin_change_after_event"),
            "isin_changes_no_price_effect": sum(1 for e in events if e["kind"] == "isin_change_no_price_effect"),
            "candidates_unconfirmed": len(unconfirmed),
            "renamed_symbols_stitched": len(renamed),
            "isin_change_unconfirmed": sum(1 for c in unconfirmed if c["isin_changed"]),
            "instruments": len(master)}


EXIT_SERIES = ("BE", "BZ")
EXIT_SERIES_FILE = "cash_exit_series_adjusted.parquet"


def process_exit_series(root, store=None, series=EXIT_SERIES):
    """Valid BE / BZ rows -> processed/cash_exit_series_adjusted.parquet, adjusted exactly as the EQ series.

    A stock that leaves EQ for the trade-for-trade series (BE, BZ) can still be sold there, and its stop can be hit
    there. These rows let the engine see those real prices; they never make a stock eligible for a new entry. Symbols
    are stitched across renames like the EQ series, and prices are back-adjusted with the corporate actions already
    confirmed in processed/corporate_actions.parquet (no network); an unconfirmed split candidate marks the row suspect."""
    pa, pq = _pa()
    out = Path(root) / "processed"
    events_path, unconf_path = out / "corporate_actions.parquet", out / "split_candidates_unconfirmed.parquet"
    if not events_path.exists():
        raise SystemExit("run process first: %s is missing" % events_path)
    ev_by = {}
    for e in pq.read_table(events_path).to_pylist():
        ev_by.setdefault(e["symbol"], []).append(e)
    suspect = set()
    if unconf_path.exists() and pq.read_metadata(unconf_path).num_rows:
        suspect = {(u["symbol"], u["date"]) for u in pq.read_table(unconf_path, columns=["symbol", "date"]).to_pylist()}
    changes = symbol_changes(store) if store is not None else {}
    by_sym = {}
    for p in _validated(root, "cm"):
        t = pq.read_table(p, columns=["date", "symbol", "series", "open", "high", "low", "close", "volume", "valid"]).to_pylist()
        for r in t:
            if r["series"] not in series or not r["valid"]:
                continue
            r["symbol_as_traded"] = r["symbol"]
            if changes:
                r["symbol"] = current_symbol(r["symbol"], r["date"], changes)
            by_sym.setdefault(r["symbol"], {}).setdefault(r["date"], r)     # one row a day (BE before BZ is never both)
    rows = []
    for s, days in by_sym.items():
        f = quality.adjustment_factors([(d,) for d in days], ev_by.get(s, []))
        for d in sorted(days):
            r, k = days[d], f[d]
            rows.append({"date": d, "symbol": s, "symbol_as_traded": r["symbol_as_traded"], "series": r["series"],
                         "open": r["open"] * k, "high": r["high"] * k, "low": r["low"] * k, "close": r["close"] * k,
                         "close_raw": r["close"], "volume": int(round((r["volume"] or 0) / k)) if k else r["volume"],
                         "adj_factor": k, "suspect_jump": (s, d) in suspect})
    meta = {"process": PROCESS_VERSION, "parser": nse.PARSER_VERSION, "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
            "series": ",".join(series), "events_from": "processed/corporate_actions.parquet"}
    _write(pa, pq, out / EXIT_SERIES_FILE, rows, meta)
    return {"exit_series_rows": len(rows), "exit_series_symbols": len(by_sym)}


def process_fo_master(root, log=print):
    """Futures and index options contracts seen in the validated F&O files (stock options in Phase 5).
    Filtered and grouped in Arrow: 5 years of F&O are tens of millions of rows."""
    pa, pq = _pa()
    import pyarrow.compute as pc
    keys = ["instrument", "symbol", "expiry", "strike", "option_type"]
    parts = []
    for p in _validated(root, "fo"):
        t = pq.read_table(p, columns=keys + ["date", "lot", "lot_source", "contracts"])
        t = t.filter(pc.is_in(t["instrument"], value_set=pa.array(FO_MASTER_INSTRUMENTS)))
        t = t.append_column("traded", pc.cast(pc.greater(pc.fill_null(t["contracts"], 0), 0), pa.int64()))
        parts.append(t.drop_columns(["contracts"]))
    if not parts:
        return {"contracts": 0, "lot_unavailable": 0}
    g = pa.concat_tables(parts).group_by(keys, use_threads=False).aggregate(
        [("date", "min"), ("date", "max"), ("traded", "sum"), ("lot", "min"), ("lot", "max"),
         ("lot_source", "max")])
    g = g.rename_columns(keys + ["first", "last", "traded_days", "lot_min", "lot_max", "lot_source"])
    g = g.append_column("lot_changed", pc.fill_null(pc.not_equal(g["lot_min"], g["lot_max"]), False))
    out = Path(root) / "processed"
    out.mkdir(parents=True, exist_ok=True)
    publish_parquet(g.replace_schema_metadata({"process": PROCESS_VERSION,
                                              "instruments": ",".join(FO_MASTER_INSTRUMENTS)}),
                   out / "fo_contracts.parquet")
    return {"contracts": g.num_rows, "lot_unavailable": g["lot_max"].null_count,
            "lot_changed": pc.sum(pc.cast(g["lot_changed"], pa.int64())).as_py()}


def _write(pa, pq, path, rows, meta):
    t = pa.Table.from_pylist(rows) if rows else pa.table({})
    publish_parquet(t.replace_schema_metadata({k: str(v) for k, v in meta.items()}), path)


# ---------------------------------------------------------------- reports

def completeness(store, root, start, end, holidays=None):
    """Per day: was each segment published? Both absent = a holiday per NSE; one absent = anomaly.
    A weekend day nobody asked NSE about is an anomaly too: that is how weekend sessions were once missed.
    holidays = {date: name} from a verified calendar, to cross-check where known."""
    pa, pq = _pa()
    days, anomalies = [], []
    for d in all_days(start, end):
        st = {}
        for seg in ("cm", "fo"):
            m = store.meta("nse", seg, "%s.csv.zip" % d.isoformat())
            st[seg] = "missing" if m is None else m["status"]
        rows = {}
        for seg in ("cm", "fo"):
            p = Path(root) / "validated" / seg / ("%s.parquet" % d.isoformat())
            if p.exists():
                rows[seg] = int((pq.read_metadata(p).metadata or {}).get(b"rows", b"0"))
        rec = {"date": d.isoformat(), "cm": st["cm"], "fo": st["fo"], "rows": rows}
        published = [st[s] == STATUS_OK for s in ("cm", "fo")]
        if st["cm"] == "missing" or st["fo"] == "missing":
            rec["issue"] = "not fetched"
        elif published[0] != published[1]:
            rec["issue"] = "one segment published, the other not"
        if holidays is not None and d.isoformat()[:4] in holidays:
            hol = holidays[d.isoformat()[:4]].get(d.isoformat())
            if hol and any(published):
                rec["issue"] = "NSE published data on a listed holiday (%s)" % hol
            if not hol and not any(published) and "issue" not in rec and d.weekday() < 5:
                rec["issue"] = "no data on a day the calendar says is a trading day"
        if "issue" in rec:
            anomalies.append(rec)
        days.append(rec)
    traded = [r for r in days if r["cm"] == STATUS_OK]
    med = sorted(r["rows"].get("cm", 0) for r in traded)[len(traded) // 2] if traded else 0
    thin = [r["date"] for r in traded if med and r["rows"].get("cm", med) < 0.5 * med]
    return {"start": start.isoformat(), "end": end.isoformat(), "days_checked": len(days),
            "weekend_sessions": [r["date"] for r in days if r["cm"] == STATUS_OK and
                                 _dt.date.fromisoformat(r["date"]).weekday() >= 5],
            "cm_published": sum(1 for r in days if r["cm"] == STATUS_OK),
            "fo_published": sum(1 for r in days if r["fo"] == STATUS_OK),
            "both_absent": sum(1 for r in days if r["cm"] != STATUS_OK and r["fo"] != STATUS_OK),
            "anomalies": anomalies, "thin_cm_days": thin, "median_cm_rows": med, "days": days}


def write_reports(root, comp, build_summary, process_summary=None):
    out = Path(root) / "reports"
    out.mkdir(parents=True, exist_ok=True)
    publish_text(out / "completeness.json", json.dumps(comp, indent=1, default=str))
    publish_text(out / "quality.json", json.dumps({"build": build_summary, "process": process_summary},
                                                 indent=1, default=str))
    lines = ["# NSE end-of-day data: completeness and quality", "",
             "Range %s to %s: %d days checked, weekends included; weekend sessions: %s." %
             (comp["start"], comp["end"], comp["days_checked"], ", ".join(comp["weekend_sessions"]) or "none"), "",
             "| | count |", "| --- | --- |",
             "| cash bhavcopy published | %d |" % comp["cm_published"],
             "| F&O bhavcopy published | %d |" % comp["fo_published"],
             "| neither published (holiday per NSE) | %d |" % comp["both_absent"],
             "| anomalies | %d |" % len(comp["anomalies"]),
             "| unusually thin cash days (< half the median %d rows) | %d |" % (comp["median_cm_rows"],
                                                                                len(comp["thin_cm_days"])), ""]
    if comp["anomalies"]:
        lines += ["## Anomalies", ""] + ["- %s: cm %s, fo %s: %s" % (a["date"], a["cm"], a["fo"], a["issue"])
                                         for a in comp["anomalies"]] + [""]
    for seg, s in (build_summary or {}).items():
        lines += ["## Quality flags, %s" % seg, "", "| flag | rows |", "| --- | --- |"] + \
            ["| %s | %d |" % kv for kv in sorted(s["flags"].items(), key=lambda kv: -kv[1])] + [""]
    if process_summary:
        lines += ["## Processed", ""] + ["- %s: %s" % kv for kv in process_summary.items()] + [""]
    publish_text(out / "completeness.md", "\n".join(lines))
    return out


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.data", description="NSE EOD data pipeline")
    ap.add_argument("cmd", choices=["ingest", "build", "process", "report", "all"])
    ap.add_argument("--root", default="data")
    ap.add_argument("--start", type=_dt.date.fromisoformat, default=_dt.date(2021, 11, 1))
    ap.add_argument("--end", type=_dt.date.fromisoformat, default=_dt.date(2026, 10, 30))
    ap.add_argument("--segments", default="cm,fo")
    ap.add_argument("--pause", type=float, default=0.6)
    a = ap.parse_args(argv)
    store = RawStore(a.root)
    segs = tuple(s.strip() for s in a.segments.split(","))
    bs = ps = None
    if a.cmd in ("ingest", "all"):
        n, failed = ingest(store, nse.Fetcher(pause=a.pause), a.start, a.end, segs)
        try:
            fetch_symbol_changes(store, nse.Fetcher(pause=a.pause))
        except nse.NSEDataError as e:
            failed["reference/symbolchange"] = str(e)
        print("ingest: %d new files, %d failed%s" % (n, len(failed), (": " + ", ".join(sorted(failed))) if failed else ""))
        if failed and a.cmd == "ingest":
            return 1
    if a.cmd in ("build", "all", "report"):
        bs = build(store, a.root, a.start, a.end, segs)
        print("build:", json.dumps(bs))
    if a.cmd in ("process", "all"):
        ps = process_cash(a.root, store=store, fetcher=nse.Fetcher(pause=a.pause))
        ps.update(process_exit_series(a.root, store=store))
        if "fo" in segs:
            ps.update(process_fo_master(a.root))
        print("process:", json.dumps(ps, default=str))
    if a.cmd in ("report", "all"):
        from .. import config
        cal = config.load("calendar/nse.json")
        hol = {y: v["holidays"] for y, v in cal["years"].items()}
        comp = completeness(store, a.root, a.start, a.end, hol)
        out = write_reports(a.root, comp, bs, ps)
        print("report: %d days, %d weekend sessions, %d anomalies -> %s" % (comp["days_checked"], len(comp["weekend_sessions"]),
                                                                            len(comp["anomalies"]), out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
