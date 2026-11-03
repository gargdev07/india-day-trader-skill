"""Index futures from NSE's F&O bhavcopies: contract extraction, the roll rule, continuous series.

    extract(root)                    validated fo days -> processed/futidx.parquet (traded FUTIDX rows)
    continuous(rows, roll_weekdays)  one symbol's contract rows -> back-adjusted daily bars

Roll rule (causal: expiry dates are announced in advance): on each session the series holds the
nearest-expiry contract that traded that day and has MORE than `roll_weekdays` weekdays left
until its expiry. The last session before the switch is a roll day: a position held over its
close is rolled at that close (sell the old contract's close, buy the new one's close).

Back-adjustment (difference, "Panama"): every earlier segment is shifted by the gap between the
two contracts' closes on the roll day, so a day-to-day change in the series is always a change
in ONE contract's price. P&L in points on the adjusted series equals the real P&L of holding and
rolling at the close; roll costs and slippage are charged separately (futures/sim.py).
Each bar keeps the real contract's close, the next contract's close on a roll day, the expiry
and the lot size (None where NSE's file has none: the legacy format before 2024-07-05).
"""

import datetime as _dt
from pathlib import Path

INDEX_FUTURES = ("NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY")
COLUMNS = ["date", "symbol", "expiry", "open", "high", "low", "close", "settle", "contracts", "oi", "lot"]


class SeriesError(RuntimeError):
    pass


def weekdays_after(d, e):
    """Weekdays in (d, e]."""
    n, x = 0, d
    while x < e:
        x += _dt.timedelta(days=1)
        if x.weekday() < 5:
            n += 1
    return n


def traded(r):
    return (r.get("contracts") or 0) > 0 and (r.get("open") or 0) > 0 and (r.get("close") or 0) > 0


def extract(root, symbols=INDEX_FUTURES, log=print):
    """Traded index-future rows from every validated fo day -> processed/futidx.parquet. -> row count."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    files = sorted((Path(root) / "validated" / "fo").glob("*.parquet"))
    if not files:
        raise SeriesError("no validated fo days under %s" % root)
    parts = []
    for p in files:
        t = pq.read_table(p, columns=COLUMNS + ["instrument", "valid"])
        t = t.filter(pc.and_(pc.equal(t["instrument"], "FUTIDX"), t["valid"]))
        t = t.filter(pc.is_in(t["symbol"], pa.array(list(symbols))))
        parts.append(t.select(COLUMNS))
    t = pa.concat_tables(parts)
    t = t.filter(pc.and_(pc.greater(t["contracts"], 0), pc.greater(t["open"], 0)))
    out = Path(root) / "processed" / "futidx.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    meta = {"source": "validated/fo FUTIDX, traded rows (contracts > 0)", "days": str(len(files)),
            "first": files[0].stem, "last": files[-1].stem,
            "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat()}
    pq.write_table(t.replace_schema_metadata(meta), out)
    log("futidx: %d rows from %d days (%s to %s)" % (t.num_rows, len(files), files[0].stem, files[-1].stem))
    return t.num_rows


def continuous(rows, roll_weekdays=3):
    """rows = one symbol's contract rows (dicts with COLUMNS). -> [bar] sorted by date, where
    bar = {d, o, h, l, c (adjusted), raw_c, expiry, roll, next_raw_c, next_expiry, lot}."""
    by_day = {}
    for r in rows:
        if traded(r):
            by_day.setdefault(r["date"], {})[r["expiry"]] = r
    days = sorted(by_day)
    active = []
    for d in days:
        live = sorted(e for e in by_day[d] if e >= d and weekdays_after(d, e) > roll_weekdays)
        if live:
            active.append((d, live[0]))
    bars = []
    for k, (d, e) in enumerate(active):
        r = by_day[d][e]
        bars.append({"d": d, "o": r["open"], "h": r["high"], "l": r["low"], "c": r["close"], "raw_c": r["close"],
                     "expiry": e, "roll": False, "next_raw_c": None, "next_expiry": None, "lot": r.get("lot")})
    # roll days and the back-adjustment, walking backwards
    offset = 0.0
    for k in range(len(bars) - 1, -1, -1):
        b = bars[k]
        if k + 1 < len(bars) and bars[k + 1]["expiry"] != b["expiry"]:
            nxt = by_day[b["d"]].get(bars[k + 1]["expiry"])
            if nxt is None:
                raise SeriesError("%s: the next contract %s did not trade on the roll day %s" %
                                  (rows[0]["symbol"] if rows else "?", bars[k + 1]["expiry"], b["d"]))
            b["roll"], b["next_raw_c"], b["next_expiry"] = True, nxt["close"], nxt["expiry"]
            offset += nxt["close"] - b["raw_c"]
        for f in ("o", "h", "l", "c"):
            b[f] += offset
    return bars


def load(root, symbols=INDEX_FUTURES, first=None, last=None, roll_weekdays=3):
    """{symbol: continuous bars} from processed/futidx.parquet, rows dated first..last only."""
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    path = Path(root) / "processed" / "futidx.parquet"
    if not path.exists():
        raise SeriesError("no %s: run python -m india_quant.futures extract --root %s" % (path, root))
    t = pq.read_table(path)
    if first:
        t = t.filter(pc.greater_equal(t["date"], first))
    if last:
        t = t.filter(pc.less_equal(t["date"], last))
    rows = {}
    for r in t.to_pylist():
        rows.setdefault(r["symbol"], []).append(r)
    return {s: continuous(rows[s], roll_weekdays) for s in symbols if s in rows}
