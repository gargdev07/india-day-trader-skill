"""Index futures from NSE's F&O bhavcopies: contract extraction, the roll rule, continuous series.

    extract(root)                    validated fo days -> processed/futidx.parquet (all listed FUTIDX rows)
    continuous(rows, roll_weekdays)  one symbol's contract rows -> back-adjusted daily bars

A contract is its calendar month, and each day its row is that month's LAST listed expiry:
  - NSE sometimes re-dates a live contract (BANKNIFTY January 2025: 29th to 30th; the September
    2025 move to Tuesdays). That is the same contract, not a roll.
  - FINNIFTY and MIDCPNIFTY list weekly futures as well; those are not the monthly contract.
Untraded listings are kept in the extract so a traded weekly cannot pass for an untraded monthly.

Roll rule: a month is wanted while it has MORE than `roll_weekdays` weekdays to expiry (expiry
dates are announced in advance). The roll happens at the close of the latest session, before the
next month becomes the wanted one, on which both months traded; on NIFTY and BANKNIFTY that is
always the last wanted session. A session on which the held month did not trade has no bar.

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
    """Listed index-future rows from every validated fo day -> processed/futidx.parquet. -> row count."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    files = sorted((Path(root) / "validated" / "fo").glob("*.parquet"))
    if not files:
        raise SeriesError("no validated fo days under %s" % root)
    from ..data import colcache

    def keep(t):
        t = t.filter(pc.and_(pc.equal(t["instrument"], "FUTIDX"), t["valid"]))
        return t.filter(pc.is_in(t["symbol"], pa.array(list(symbols)))).select(COLUMNS)

    # only new or changed days are read (processed/cache/futidx_rows.parquet); the rows equal one pass over every file
    t, _ = colcache.table(root, "fo", COLUMNS + ["instrument", "valid"], "futidx_rows", keep, "FUTIDX valid " + ",".join(symbols))
    out = Path(root) / "processed" / "futidx.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    meta = {"source": "validated/fo FUTIDX, all listed rows", "days": str(len(files)),
            "first": files[0].stem, "last": files[-1].stem,
            "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat()}
    from ..data.atomic import publish_parquet
    publish_parquet(t.replace_schema_metadata(meta), out)
    log("futidx: %d rows from %d days (%s to %s)" % (t.num_rows, len(files), files[0].stem, files[-1].stem))
    return t.num_rows


def monthly_rows(rows):
    """{date: {(year, month): row}}: each month's last listed expiry that day, expired rows left out."""
    by_day = {}
    for r in rows:
        if r["expiry"] < r["date"]:
            continue
        months = by_day.setdefault(r["date"], {})
        k = (r["expiry"].year, r["expiry"].month)
        if k not in months or r["expiry"] > months[k]["expiry"]:
            months[k] = r
    return by_day


def continuous(rows, roll_weekdays=3):
    """rows = one symbol's listed contract rows (dicts with COLUMNS). -> [bar] sorted by date, where
    bar = {d, o, h, l, c (adjusted), raw_c, expiry, month, roll, next_raw_c, next_expiry, lot}."""
    name = rows[0]["symbol"] if rows else "?"
    by_day = monthly_rows(rows)
    days = sorted(by_day)
    wanted = {}
    for d in days:
        live = sorted(k for k, r in by_day[d].items() if weekdays_after(d, r["expiry"]) > roll_weekdays)
        if live:
            wanted[d] = live[0]
    days = [d for d in days if d in wanted]
    held, start = {}, 0
    for n, d in enumerate(days):
        if n and wanted[d] != wanted[days[n - 1]]:
            old, new = wanted[days[n - 1]], wanted[d]
            common = None
            for m in range(n - 1, start - 1, -1):
                pair = by_day[days[m]]
                if old in pair and new in pair and traded(pair[old]) and traded(pair[new]):
                    common = m
                    break
            if common is None:
                if any(traded(by_day[days[m]][old]) for m in range(start, n) if old in by_day[days[m]]):
                    raise SeriesError("%s: no session on which %s and %s both traded before %s" % (name, old, new, d))
                common = start - 1                # nothing held yet: the series simply starts on the new month
            for m in range(common + 1, n):
                held[days[m]] = new
            start = common + 1
        held[d] = wanted[d]
    bars = []
    for d in days:
        r = by_day[d].get(held[d])
        if r is not None and traded(r):
            bars.append({"d": d, "o": r["open"], "h": r["high"], "l": r["low"], "c": r["close"], "raw_c": r["close"],
                         "expiry": r["expiry"], "month": held[d], "roll": False, "next_raw_c": None,
                         "next_expiry": None, "lot": r.get("lot")})
    # roll days and the back-adjustment, walking backwards
    offset = 0.0
    for k in range(len(bars) - 1, -1, -1):
        b = bars[k]
        if k + 1 < len(bars) and bars[k + 1]["month"] != b["month"]:
            nxt = by_day[b["d"]].get(bars[k + 1]["month"])
            if nxt is None or not traded(nxt):
                raise SeriesError("%s: %s did not trade on the roll day %s" % (name, bars[k + 1]["month"], b["d"]))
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
