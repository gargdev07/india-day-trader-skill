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

from .. import config
from . import nse, quality, yahoo
from .atomic import publish_parquet, publish_text
from .store import RawStore, STATUS_OK, STATUS_NOT_PUBLISHED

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


def ingest(store, fetcher, start, end, segments=("cm", "fo"), log=print, today=None, include_today=False,
           scheduled=None):
    """Fetch every day before today (IST) that is not yet settled in the raw store. A file that
    still fails after the fetcher's retries is logged and skipped (nothing is stored, so the next
    run tries it again); the run goes on. -> (files fetched, {segment/date: error})."""
    done, failed, today = 0, {}, today or today_ist()
    for d in all_days(start, min(end, today if include_today else today - _dt.timedelta(days=1))):
        if scheduled is not None and scheduled(d) is False:
            continue
        for seg in segments:
            m = store.meta("nse", seg, "%s.csv.zip" % d.isoformat())
            if needs_fetch(m, d):
                try:
                    nse.fetch(store, fetcher, seg, d, refetch=m is not None)
                except nse.NSEHostUnavailable as e:
                    failed["%s/%s" % (seg, d.isoformat())] = str(e)
                    log("  STOP: NSE host unavailable; remaining dates were not fetched: %s" % e)
                    return done, failed
                except nse.NSEDataError as e:
                    failed["%s/%s" % (seg, d.isoformat())] = str(e)
                    log("  FAILED %s %s: %s (will be retried next run)" % (seg, d, e))
                    continue
                done += 1
                if done % 50 == 0:
                    log("  fetched %d files (at %s)" % (done, d))
    return done, failed


def settled_through(store, start, end, segments=("cm", "fo"), scheduled=None):
    """The processed-data watermark: the last day up to which every day is settled. A day is a session when both segments
    are stored. Without a calendar, a closed day requires both "not published" responses. With a calendar,
    an unknown day cannot be settled from absent files alone. Anything else (one segment only, a failed or
    never-tried fetch) stops the watermark before it. A missing day is never assumed to be a holiday.
    If given, scheduled(d) returns True for an official session, False for a verified closure, or None if unknown.
    An official session needs every segment and a closure cannot override a partially published day.
    -> (last session settled, [problems])."""
    last, problems = None, []
    for d in all_days(start, end):
        ms = [store.meta("nse", seg, "%s.csv.zip" % d.isoformat()) for seg in segments]
        st = [m["status"] if m else None for m in ms]
        expected = scheduled(d) if scheduled else None
        if all(x == STATUS_OK for x in st):
            last = d
        elif expected is False and all(x != STATUS_OK for x in st):
            continue
        elif scheduled is None and all(x == STATUS_NOT_PUBLISHED for x in st):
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


CM_COLUMNS = ["date", "symbol", "series", "isin", "open", "high", "low", "close", "prev_close", "volume", "valid"]


def _cm_table(root):
    """Every validated cash row (the columns processing needs), in file order, via the incremental column cache."""
    from . import colcache
    t, _ = colcache.table(root, "cm", CM_COLUMNS, "validated_cm")
    return t


def _col(t, name, typ):
    return t[name].combine_chunks() if t.num_rows else __import__("pyarrow").array([], typ)


def _split_candidates_columnar(rows, code, names, dates, close, isin):
    """quality.split_candidates on arrays: rows = row numbers in (symbol, date) order, one per symbol and day. Same
    rule, same order, same numbers; only the candidate rows are turned into Python values."""
    import numpy as np
    import pyarrow as pa
    import pyarrow.compute as pc
    if not len(rows):
        return []
    take = pa.array(rows)
    c = close.take(take)
    cv = pc.fill_null(c, 0.0).to_numpy(zero_copy_only=False).astype(float)
    good = np.asarray(pc.is_valid(c).to_numpy(zero_copy_only=False), dtype=bool) & (cv != 0)   # a "truthy" close
    m = len(rows)
    at = np.arange(m)
    sym = code[rows]
    start = np.zeros(m, np.int64)                          # first position of each row's symbol
    brk = np.flatnonzero(sym[1:] != sym[:-1]) + 1
    start[brk] = brk
    start = np.maximum.accumulate(start)
    last_good = np.maximum.accumulate(np.where(good, at, -1))
    prev = np.concatenate([[-1], last_good[:-1]])          # the last row with a close before this one
    has = good & (prev >= start)
    pidx = np.where(has, prev, 0)
    ratio = cv / np.where(has, cv[pidx], 1.0)
    iv = isin.take(take)
    ok = pc.and_(pc.is_valid(iv), pc.not_equal(pc.fill_null(iv, ""), ""))
    okv = np.asarray(pc.fill_null(ok, False).to_numpy(zero_copy_only=False), dtype=bool)
    pi = iv.take(pa.array(pidx))
    differ = np.asarray(pc.fill_null(pc.not_equal(iv, pi), False).to_numpy(zero_copy_only=False), dtype=bool)
    changed = okv & okv[pidx] & differ
    hit = np.flatnonzero(has & (changed | (ratio < quality.CANDIDATE_LOW) | (ratio > quality.CANDIDATE_HIGH)))
    dl = dates.take(pa.array(rows[hit])).to_pylist()
    cl = c.take(pa.array(hit)).to_pylist()
    pl = c.take(pa.array(pidx[hit])).to_pylist()
    return [{"symbol": names[sym[h]], "date": d, "ratio": a / b, "last_close": b, "close": a, "isin_changed": bool(changed[h])}
            for h, d, a, b in zip(hit.tolist(), dl, cl, pl)]


class SplitSourceUnresolved(RuntimeError):
    """Some split candidates could not be checked against the second source. Nothing was published."""

    def __init__(self, message, details):
        super().__init__(message)
        self.details = details


def _published_cash_date(root):
    p = Path(root) / "processed" / "cash_eq_adjusted.parquet"
    if not p.exists():
        return None
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    return str(pc.max(pq.read_table(p, columns=["date"])["date"]).as_py())


def resolve_splits(store, fetcher, need, lo, hi, index, root, max_consecutive_failures=3, quarantine=None):
    """{symbol: [(date, factor)]} for every symbol in need, from stored answers or Yahoo. Raises SplitSourceUnresolved
    when any symbol got no answer, so no dataset is published on an assumed "no splits".

    After a rate limit or a refusal, or after max_consecutive_failures failures in a row, no further request is made in
    this run: the remaining symbols are answered from the store or reported as not requested."""
    out, failed, stop, streak = {}, [], None, 0
    for s in sorted(need):
        try:
            a = yahoo.answer(store, None if stop else fetcher, s, lo, hi, need_through=need[s], index=index)
            out[s] = a["splits"]
            if a["from"] == "yahoo":
                streak = 0
        except yahoo.YahooUnresolved as e:
            failed.append({"symbol": s, "kind": e.kind, "http_status": e.http_status, "detail": str(e.detail)[:200]})
            if e.kind != "not_requested":
                streak += 1
                if e.kind in yahoo.STOP_KINDS:
                    stop = "%s (HTTP %s) for %s" % (e.kind, e.http_status, s)
                elif streak >= max_consecutive_failures:
                    stop = "%d failures in a row, last %s for %s" % (streak, e.kind, s)
    if failed and quarantine is not None and fetcher is None and all(f["kind"] == "not_requested" for f in failed):
        quarantine.extend(f["symbol"] for f in failed)
        return out
    if failed:
        kinds = {}
        for f in failed:
            kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
        details = {"unresolved_symbols": [f["symbol"] for f in failed], "errors": failed, "by_kind": kinds,
                   "requests_stopped": stop, "last_published_cash_date": _published_cash_date(root),
                   "diagnostics": "diagnostics/yahoo_splits_failures.jsonl"}
        raise SplitSourceUnresolved(
            "split check unresolved for %d symbol(s) %s (%s)%s; nothing published, the last published cash data (through %s) "
            "is unchanged" % (len(failed), kinds, ", ".join(details["unresolved_symbols"][:8]) + (" ..." if len(failed) > 8 else ""),
                              "; requests stopped: %s" % stop if stop else "", details["last_published_cash_date"]), details)
    return out


def _exchange_cash_adjustments():
    """Return the reviewed NSE circulars keyed by symbol and effective date."""
    actions = {}
    for row in config.load("live/nse_cash_adjustments.json")["actions"]:
        key = row["symbol"], _dt.date.fromisoformat(row["ex_date"])
        factor, url = float(row["price_factor"]), row["source_url"]
        if key in actions or not 0 < factor < 1 or not url.startswith("https://nsearchives.nseindia.com/content/circulars/"):
            raise config.ConfigError("invalid NSE cash adjustment for %s on %s" % key)
        actions[key] = factor, url
    return actions


def process_cash(root, series=("EQ",), log=print, store=None, fetcher=None, cached_splits=False, quarantine_unresolved=False):
    """Valid EQ rows -> split/bonus-adjusted series, corporate actions and the cash instrument master.
    Candidates come from NSE's prices and ISINs. Reviewed NSE circulars confirm matching candidates
    first. With a fetcher, remaining candidates are checked against Yahoo split events. Only confirmed
    split and bonus events change the adjusted prices.

    Columnar: the rows are processed as arrays, in the same order and with the same arithmetic as a row-by-row pass over
    every validated file in date order (tests/test_process_columnar.py keeps that row-by-row pass as the reference)."""
    pa, pq = _pa()
    import numpy as np
    import pyarrow.compute as pc
    t = _cm_table(root)
    n = t.num_rows
    changes = symbol_changes(store) if store is not None else {}
    traded = _col(t, "symbol", pa.string())
    dates = _col(t, "date", pa.date32())
    ser = _col(t, "series", pa.string())
    isin = _col(t, "isin", pa.string())
    close = _col(t, "close", pa.float64())
    symbol = traded
    renamed = set()
    if changes and n:
        hit = np.flatnonzero(pc.fill_null(pc.is_in(traded, value_set=pa.array(sorted(changes))), False).to_numpy(zero_copy_only=False))
        if len(hit):
            memo, new = {}, []
            for s_, d in zip(traded.take(pa.array(hit)).to_pylist(), dates.take(pa.array(hit)).to_pylist()):
                cur = memo.get((s_, d))
                if cur is None:
                    cur = memo[(s_, d)] = current_symbol(s_, d, changes)
                if cur != s_:
                    renamed.add((s_, cur))
                new.append(cur)
            mask = np.zeros(n, bool)
            mask[hit] = True
            symbol = pc.replace_with_mask(traded, pa.array(mask), pa.array(new, pa.string()))

    # the instrument master: every row, valid or not, by (symbol, series) in order of first appearance
    master = []
    if n:
        g = pa.table({"symbol": symbol, "series": ser, "date": dates, "_i": pa.array(np.arange(n))}).group_by(
            ["symbol", "series"], use_threads=False).aggregate(
            [("date", "min"), ("date", "max"), ("date", "count", pc.CountOptions(mode="all")), ("_i", "min")])
        g = g.take(pc.sort_indices(g["_i_min"]))            # order of first appearance
        isins = {}
        u = pa.table({"symbol": symbol, "series": ser, "isin": pc.fill_null(isin, "")}).group_by(
            ["symbol", "series", "isin"], use_threads=False).aggregate([])
        for r in u.to_pylist():
            isins.setdefault((r["symbol"], r["series"]), set()).add(r["isin"])
        for r in g.to_pylist():
            master.append({"symbol": r["symbol"], "series": r["series"],
                           "isins": "|".join(sorted(i for i in isins[(r["symbol"], r["series"])] if i)),
                           "first": r["date_min"], "last": r["date_max"], "days": r["date_count"]})

    valid = np.asarray(pc.fill_null(_col(t, "valid", pa.bool_()), False).to_numpy(zero_copy_only=False), dtype=bool)
    is_eq = np.asarray(pc.fill_null(pc.is_in(ser, value_set=pa.array(list(series), pa.string())), False)
                       .to_numpy(zero_copy_only=False), dtype=bool)
    enc = symbol.dictionary_encode()
    code = enc.indices.to_numpy(zero_copy_only=False).astype(np.int64)
    names = enc.dictionary.to_pylist()
    d32 = dates.cast(pa.int32()).to_numpy(zero_copy_only=False).astype(np.int64)
    pos = np.arange(n, dtype=np.int64)

    def first_rank(idx):
        """-> (symbol codes in order of first appearance among rows idx, each code's rank there or -1)."""
        uq, first = np.unique(code[idx], return_index=True)
        order = uq[np.argsort(first, kind="stable")]
        rank = np.full(len(names), -1, np.int64)
        rank[order] = np.arange(len(order))
        return order, rank

    # EQ rows: by symbol (first appearance), then date, ties in file order
    ib = np.flatnonzero(valid & is_eq)
    b_order, b_rank = first_rank(ib)
    ib = ib[np.lexsort((d32[ib], b_rank[code[ib]]))]
    # a stock can leave EQ for BE/BZ and come back: follow its close in whatever series it traded, or the move between
    # series looks like a corporate action. One close a day: the last EQ row that day, else the first row of another series.
    _, a_rank = first_rank(np.flatnonzero(valid))
    ia = np.flatnonzero(valid & (b_rank[code] >= 0)) if n else np.zeros(0, np.int64)
    ia = ia[np.lexsort((np.where(is_eq[ia], -pos[ia], n + pos[ia]), d32[ia], a_rank[code[ia]]))]
    if len(ia):
        keep = np.ones(len(ia), bool)
        keep[1:] = (code[ia][1:] != code[ia][:-1]) | (d32[ia][1:] != d32[ia][:-1])
        ia = ia[keep]
    cands = _split_candidates_columnar(ia, code, names, dates, close, isin)
    exchange_actions = _exchange_cash_adjustments() if store is not None and cands else {}
    remaining = [c for c in cands if (c["symbol"], c["date"]) not in exchange_actions]
    confirmed_by = {}
    quarantined = []
    if (fetcher is not None or cached_splits) and store is not None and remaining:
        span = pc.min_max(dates.take(pa.array(ib))).as_py()
        lo, hi = span["min"], span["max"]
        index = yahoo.stored_index(store)
        need = {}
        for c in remaining:                 # a Yahoo match may sit one day after the candidate
            need[c["symbol"]] = max(need.get(c["symbol"], lo), min(c["date"] + _dt.timedelta(days=1), hi))
        confirmed_by = resolve_splits(store, fetcher, need, lo, hi, index, root,
                                      quarantine=quarantined if quarantine_unresolved and fetcher is None else None)
    if quarantined:
        # Exclude the entire history of each unresolved symbol, including from
        # the research universe. No unverified adjustment is applied.
        excluded = np.isin(code[ib], [i for i, s in enumerate(names) if s in set(quarantined)])
        ib = ib[~excluded]
        cands = [c for c in cands if c["symbol"] not in quarantined]
    events, unconfirmed = quality.confirm(cands, confirmed_by, exchange_actions=exchange_actions)
    ev_by, suspect = {}, {}
    for e in events:
        ev_by.setdefault(e["symbol"], []).append(e)
    for u in unconfirmed:
        suspect.setdefault(u["symbol"], set()).add(u["date"])

    # back-adjust: the factor is 1.0 unless the symbol has a confirmed event
    k = np.ones(len(ib))
    sj = np.zeros(len(ib), bool)
    cb = code[ib]
    cuts = (np.flatnonzero(cb[1:] != cb[:-1]) + 1).tolist() if len(ib) else []
    for a, b in (zip([0] + cuts, cuts + [len(ib)]) if len(ib) else []):
        s = names[cb[a]]
        if s in ev_by or s in suspect:
            dl = dates.take(pa.array(ib[a:b])).to_pylist()
            if s in ev_by:
                f = quality.adjustment_factors([(d,) for d in dl], ev_by[s])
                k[a:b] = [f[d] for d in dl]
            if s in suspect:
                sj[a:b] = [d in suspect[s] for d in dl]   # unconfirmed split/bonus: exclude trades over it
    out = Path(root) / "processed"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"process": PROCESS_VERSION, "parser": nse.PARSER_VERSION,
            "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat(), "series": ",".join(series)}
    if quarantined:
        meta["quarantined_symbols"] = ",".join(sorted(quarantined))
    if len(ib):
        take = pa.array(ib)
        px = {c: _col(t, c, pa.float64()).take(take).to_numpy(zero_copy_only=False).astype(float) for c in ("open", "high", "low", "close")}
        vol = pc.fill_null(_col(t, "volume", pa.int64()).take(take), 0).to_numpy(zero_copy_only=False).astype(float)
        adj = pa.table({"date": dates.take(take), "symbol": symbol.take(take), "symbol_as_traded": traded.take(take),
                        "open": px["open"] * k, "high": px["high"] * k, "low": px["low"] * k, "close": px["close"] * k,
                        "close_raw": px["close"], "volume": np.rint(vol / k).astype(np.int64), "adj_factor": k,
                        "suspect_jump": sj})
        publish_parquet(adj.replace_schema_metadata({a: str(b) for a, b in meta.items()}), out / "cash_eq_adjusted.parquet")
    else:
        _write(pa, pq, out / "cash_eq_adjusted.parquet", [], meta)
    _write(pa, pq, out / "corporate_actions.parquet", events, meta)
    _write(pa, pq, out / "split_candidates_unconfirmed.parquet", unconfirmed, meta)
    _write(pa, pq, out / "instruments_cash.parquet", master, meta)
    result = {"symbols": len(b_order) - len(quarantined), "rows": len(ib), "split_candidates": len(cands),
            "splits_confirmed": sum(1 for e in events if e["kind"] == "split_bonus"),
            "isin_follow_ons": sum(1 for e in events if e["kind"] == "isin_change_after_event"),
            "isin_changes_no_price_effect": sum(1 for e in events if e["kind"] == "isin_change_no_price_effect"),
            "candidates_unconfirmed": len(unconfirmed),
            "renamed_symbols_stitched": len(renamed),
            "isin_change_unconfirmed": sum(1 for c in unconfirmed if c["isin_changed"]),
            "instruments": len(master)}
    if quarantined:
        result["quarantined_symbols"] = sorted(quarantined)
    return result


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
    import pyarrow.compute as pc
    by_sym = {}
    t = _cm_table(root)
    if t.num_rows:
        t = t.filter(pc.and_(pc.fill_null(pc.is_in(t["series"], value_set=pa.array(list(series), pa.string())), False),
                             pc.fill_null(t["valid"], False)))
    for r in t.select(["date", "symbol", "series", "open", "high", "low", "close", "volume", "valid"]).to_pylist() if t.num_rows else []:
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
    from . import colcache
    files = _validated(root, "fo")
    if not files:
        return {"contracts": 0, "lot_unavailable": 0}
    names = keys + ["first", "last", "traded_days", "lot_min", "lot_max", "lot_source", "_o"]

    def fold(t, merging):
        if not merging:
            t = t.filter(pc.is_in(t["instrument"], value_set=pa.array(FO_MASTER_INSTRUMENTS)))
            t = t.append_column("traded", pc.cast(pc.greater(pc.fill_null(t["contracts"], 0), 0), pa.int64())).drop_columns(["contracts"])
            # a contract's first appearance: (day, row in that day's file), so groups can be put in that order
            day = pc.cast(pc.cast(t["date"], pa.int32()), pa.int64())
            t = t.append_column("_o", pc.add(pc.multiply(day, 1 << 24), pa.array(__import__("numpy").arange(t.num_rows))))
            spec = [("date", "min"), ("date", "max"), ("traded", "sum"), ("lot", "min"), ("lot", "max"), ("lot_source", "max"),
                    ("_o", "min")]
        else:                                      # partial aggregates merge: min of mins, max of maxes, sum of sums
            spec = [("first", "min"), ("last", "max"), ("traded_days", "sum"), ("lot_min", "min"), ("lot_max", "max"),
                    ("lot_source", "max"), ("_o", "min")]
        return t.group_by(keys, use_threads=False).aggregate(spec).rename_columns(names)

    # incremental: the aggregate of the files already folded in, plus one aggregate per new file, merged. Groups keep
    # their order of first appearance, so the result equals one pass over every file. A changed or removed file -> full pass.
    cache = Path(root) / "processed" / "cache" / "fo_contracts_partial.parquet"
    sig = colcache.signatures(files)
    g, done = None, {}
    if cache.exists():
        try:
            md = pq.read_metadata(cache).metadata or {}
            if md.get(b"version", b"").decode() == PROCESS_VERSION + "/o1/" + ",".join(FO_MASTER_INSTRUMENTS):
                done = json.loads(md[b"signatures"].decode())
                g = pq.read_table(cache).replace_schema_metadata(None)
        except Exception:
            g, done = None, {}
    if any(sig.get(s) != v for s, v in done.items()) or (done and max(done) > min((s for s in sig if s not in done), default="~")):
        g, done = None, {}
    parts = [g] if g is not None else []
    for p in files:
        if p.stem not in done:
            parts.append(fold(pq.read_table(p, columns=keys + ["date", "lot", "lot_source", "contracts"]), False))
    g = parts[0] if len(parts) == 1 else fold(pa.concat_tables(parts, promote_options="default"), True)
    if len(done) != len(sig):
        cache.parent.mkdir(parents=True, exist_ok=True)
        publish_parquet(g.replace_schema_metadata({"version": PROCESS_VERSION + "/o1/" + ",".join(FO_MASTER_INSTRUMENTS),
                                                   "signatures": json.dumps(sig)}), cache)
    g = g.take(pc.sort_indices(g["_o"])).drop_columns(["_o"])         # contracts in order of first appearance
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
    ap.add_argument("cmd", choices=["ingest", "import-udiff", "build", "process", "report", "all"])
    ap.add_argument("--root", default="data")
    ap.add_argument("--start", type=_dt.date.fromisoformat, default=_dt.date(2021, 11, 1))
    ap.add_argument("--end", type=_dt.date.fromisoformat, default=_dt.date(2026, 10, 30))
    ap.add_argument("--segments", default="cm,fo")
    ap.add_argument("--pause", type=float, default=0.6)
    ap.add_argument("--files", nargs="+", type=Path, help="official NSE ZIPs for import-udiff")
    ap.add_argument("--cached-splits", action="store_true",
                    help="process using only reviewed NSE actions and cached split answers")
    a = ap.parse_args(argv)
    store = RawStore(a.root)
    if a.cmd == "import-udiff":
        if not a.files:
            ap.error("import-udiff requires --files")
        for path in a.files:
            try:
                segment, d, rows, meta = nse.import_udiff(store, path)
                status, flags = build_day(store, a.root, segment, d)
            except (OSError, nse.NSEDataError) as exc:
                print("import-udiff: %s: %s" % (path, exc), file=sys.stderr)
                return 1
            print("import-udiff: %s %s %s (%d rows, sha256 %s, flags %s)" %
                  (segment, d, status, rows, meta["sha256"], json.dumps(flags, sort_keys=True)))
        return 0
    if a.files:
        ap.error("--files is only supported by import-udiff")
    segs = tuple(s.strip() for s in a.segments.split(","))
    bs = ps = None
    if a.cmd in ("ingest", "all"):
        n, failed = ingest(store, nse.Fetcher(pause=a.pause), a.start, a.end, segs)
        try:
            fetch_symbol_changes(store, nse.Fetcher(pause=a.pause))
        except nse.NSEDataError as e:
            failed["reference/symbolchange"] = str(e)
        print("ingest: %d new files, %d failed%s" % (n, len(failed), (": " + ", ".join(sorted(failed))) if failed else ""))
        if failed:
            return 1
    if a.cmd in ("build", "all", "report"):
        bs = build(store, a.root, a.start, a.end, segs)
        print("build:", json.dumps(bs))
    if a.cmd in ("process", "all"):
        fetcher = None if a.cached_splits else nse.Fetcher(pause=a.pause)
        ps = process_cash(a.root, store=store, fetcher=fetcher, cached_splits=a.cached_splits)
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
