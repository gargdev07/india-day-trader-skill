"""Nifty 50 and Nifty Bank end-of-day closes from NSE's own F&O bhavcopy (protocol v19, forward period).

NSE's UDiFF F&O bhavcopy (from 2024-07-08) gives every index contract the underlying price: the index's close that
session. All NIFTY contracts (futures and options, every expiry) carry the same value, and so do all BANKNIFTY ones.
The legacy format before it has no such column, so coverage starts at the first UDiFF session.

    processed/index_eod.parquet   date, index, symbol, close, contracts, source_file, raw_sha256
                                  (index "NIFTY 50" for symbol NIFTY, "NIFTY BANK" for BANKNIFTY), one row per index and session

A session's close is accepted only when (validate):
  - the validated F&O file for that date is UDiFF and its rows are dated that date;
  - every contract of the index that reports an underlying price reports the same one, finite and positive;
  - the level is plausible for that index (NIFTY 50 between 5,000 and 100,000; NIFTY BANK between 10,000 and 250,000),
    NIFTY BANK / NIFTY 50 lies between 1.2 and 4 (so the two can never be swapped), and the move from the index's
    previous close is within 25 % (NSE's widest index circuit band is 20 %).
A covered session with no accepted value is listed as missing; nothing is carried forward. Any validation failure
stops the build before anything is published, so the last good file stays in place.

The validated F&O days are read through the incremental column cache (only new or changed days are read), and the
file is published atomically. Its metadata records the source, the build time and each index's coverage.
"""

import datetime as _dt
import json
import math
from pathlib import Path

from .atomic import publish_parquet

FILE = "index_eod.parquet"
INDICES = {"NIFTY": "NIFTY 50", "BANKNIFTY": "NIFTY BANK"}
PLAUSIBLE = {"NIFTY": (5000.0, 100000.0), "BANKNIFTY": (10000.0, 250000.0)}
RATIO = (1.2, 4.0)                  # NIFTY BANK / NIFTY 50
MAX_MOVE = 0.25
SOURCE = "NSE F&O bhavcopy (UDiFF), underlying price of the NIFTY / BANKNIFTY contracts"
VERSION = "index-eod-1"


class IndexDataError(RuntimeError):
    pass


def _rows(root):
    """Validated F&O rows of the two indices (date, symbol, underlying, _src = the file's date) and {file: (format, raw sha256)}."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    from . import colcache

    def keep(t):                     # one row per (date, symbol, distinct underlying price) with how many contracts gave it
        t = t.filter(pc.is_in(t["symbol"], value_set=pa.array(sorted(INDICES)))).select(["date", "symbol", "underlying"])
        g = t.group_by(["date", "symbol", "underlying"], use_threads=False).aggregate([([], "count_all")])
        return g.rename_columns(["date", "symbol", "underlying", "contracts"]).sort_by(
            [("date", "ascending"), ("symbol", "ascending"), ("underlying", "ascending")])

    t, _ = colcache.table(root, "fo", ["date", "symbol", "underlying"], "index_underlying", keep,
                          "distinct underlying per symbol v1: " + ",".join(sorted(INDICES)), with_source=True)
    files = {}
    for p in sorted((Path(root) / "validated" / "fo").glob("*.parquet")):
        md = pq.read_metadata(p).metadata or {}
        files[p.stem] = (md.get(b"source_format", b"").decode(), md.get(b"raw_sha256", b"").decode())
    return t, files


def validate(rows, files):
    """rows: [{date, symbol, underlying, contracts, file}], one per distinct underlying price of a symbol in a file
    (contracts: how many contracts reported it) -> (records, missing, problems).

    records: one per (index, session) that passes; missing: covered sessions without an accepted value, per index;
    problems: anything that must stop publication (disagreeing contracts, implausible values, wrong dates)."""
    by = {}
    problems = []
    for r in rows:
        if r["file"] != r["date"].isoformat():
            problems.append("%s: a row dated %s in the file for %s" % (r["symbol"], r["date"], r["file"]))
            continue
        if r["underlying"] is None:
            continue
        by.setdefault((r["symbol"], r["date"]), {})
        by[(r["symbol"], r["date"])][r["underlying"]] = by[(r["symbol"], r["date"])].get(r["underlying"], 0) + r.get("contracts", 1)
    udiff = sorted(_dt.date.fromisoformat(f) for f, (fmt, _) in files.items() if fmt == "udiff")
    records, missing = [], {s: [] for s in INDICES}
    last = {}
    for d in udiff:
        day = {}
        for s in sorted(INDICES):
            vals = by.get((s, d))
            if not vals:
                missing[s].append(str(d))
                continue
            if len(vals) != 1:
                problems.append("%s %s: contracts disagree on the underlying price %s" % (s, d, sorted(vals)[:5]))
                continue
            (v, n), = vals.items()
            v = float(v)
            lo, hi = PLAUSIBLE[s]
            if not (math.isfinite(v) and lo <= v <= hi):
                problems.append("%s %s: close %r is not plausible for %s" % (s, d, v, INDICES[s]))
                continue
            if s in last and abs(v / last[s] - 1) > MAX_MOVE:
                problems.append("%s %s: close %.2f moved %.1f %% from %.2f" % (s, d, v, 100 * (v / last[s] - 1), last[s]))
                continue
            day[s] = (v, n)
        if "NIFTY" in day and "BANKNIFTY" in day:
            ratio = day["BANKNIFTY"][0] / day["NIFTY"][0]
            if not RATIO[0] <= ratio <= RATIO[1]:
                problems.append("%s: NIFTY BANK / NIFTY 50 = %.2f, outside %s: the indices may be swapped" % (d, ratio, RATIO))
                continue
        for s, (v, n) in day.items():
            last[s] = v
            records.append({"date": d, "index": INDICES[s], "symbol": s, "close": v, "contracts": n,
                            "source_file": "validated/fo/%s.parquet" % d.isoformat(), "raw_sha256": files[d.isoformat()][1]})
    return records, missing, problems


def build(root, log=print):
    """Rebuild processed/index_eod.parquet from the validated F&O days. -> summary; raises IndexDataError (nothing published)."""
    import pyarrow as pa
    t, files = _rows(root)
    if not files:
        raise IndexDataError("no validated F&O days under %s" % root)
    rows = [{"date": d, "symbol": s, "underlying": u, "contracts": n, "file": f} for d, s, u, n, f in
            zip(t["date"].to_pylist(), t["symbol"].to_pylist(), t["underlying"].to_pylist(), t["contracts"].to_pylist(),
                t["_src"].to_pylist())] if t.num_rows else []
    records, missing, problems = validate(rows, files)
    if problems:
        raise IndexDataError("index closes not published (%d problem(s)): %s" % (len(problems), "; ".join(problems[:5])))
    if not records:
        raise IndexDataError("no UDiFF F&O day: no index close can be derived")
    coverage = {}
    for s, name in INDICES.items():
        ds = [r["date"] for r in records if r["symbol"] == s]
        coverage[name] = {"first": str(min(ds)) if ds else None, "last": str(max(ds)) if ds else None, "sessions": len(ds),
                          "missing": missing[s]}
    table = pa.Table.from_pylist(records, schema=pa.schema([("date", pa.date32()), ("index", pa.string()), ("symbol", pa.string()),
                                                            ("close", pa.float64()), ("contracts", pa.int64()),
                                                            ("source_file", pa.string()), ("raw_sha256", pa.string())]))
    meta = {"version": VERSION, "source": SOURCE, "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
            "coverage": json.dumps(coverage)}
    out = Path(root) / "processed" / FILE
    out.parent.mkdir(parents=True, exist_ok=True)
    publish_parquet(table.replace_schema_metadata(meta), out)
    log("index_eod: %s" % ", ".join("%s %s..%s (%d sessions, %d missing)" % (n, c["first"], c["last"], c["sessions"], len(c["missing"]))
                                    for n, c in coverage.items()))
    return {"rows": table.num_rows, "coverage": coverage}


def read(root, symbol="NIFTY"):
    """-> ([{d, c}] sorted, a key naming the file and its sha256). Raises IndexDataError when the file is missing."""
    import hashlib
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    path = Path(root) / "processed" / FILE
    if not path.exists():
        raise IndexDataError("no %s: build it with the daily run (step index)" % path)
    t = pq.read_table(path, columns=["date", "symbol", "close"])
    t = t.filter(pc.equal(t["symbol"], symbol))
    bars = sorted(({"d": d, "c": c} for d, c in zip(t["date"].to_pylist(), t["close"].to_pylist())), key=lambda b: b["d"])
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    return bars, "nse:%s:%s:%s" % (FILE, symbol, h[:16])


def coverage(root):
    """{index name: {first, last, sessions, missing}} from the published file's metadata, or {} when it is missing."""
    import pyarrow.parquet as pq
    path = Path(root) / "processed" / FILE
    if not path.exists():
        return {}
    md = pq.read_metadata(path).metadata or {}
    return json.loads(md.get(b"coverage", b"{}").decode())
