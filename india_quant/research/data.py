"""Research data: one loader for every Phase 3 run, with the holdout cut built in.

    load(root, protocol, period)  -> Dataset

period "development" keeps bars up to the development end only: nothing dated in the
holdout is ever read, so no development run can see it. period "holdout" keeps bars to the
holdout end (earlier bars serve as warm-up); trades are then counted only when their
signal falls inside the holdout (runner.py). Only runner.holdout() asks for it.

Universe (protocol "liquid200"): point in time, from all NSE EQ rows (stocks that later
fell, were suspended or delisted included while they traded): on each month's first
session, the 200 stocks with the highest median traded value over the previous 63
sessions. A bar carries u=True when its stock is a member that day and rank its rank.
"""

import datetime as _dt
import hashlib
import json
import statistics
from dataclasses import dataclass, field
from pathlib import Path

from ..data import nse
from ..data.store import RawStore
from ..strategy import features as F

NIFTY500_URL = "https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv"
INDEX_URL = ("https://query2.finance.yahoo.com/v8/finance/chart/%5ENSEI?period1={p1}&period2={p2}"
             "&interval=1d")
IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))


class DataError(RuntimeError):
    pass


@dataclass
class Dataset:
    period: str
    bars: dict                       # {symbol: [bar]}, bar = {d, o, h, l, c, v, u, rank}
    index: list                      # Nifty 50 bars [{d, c}]
    context: dict                    # market_up, index_close, industry
    calendar: list                   # session dates (from the index)
    suspect: dict                    # {symbol: set of dates with an unconfirmed jump}
    force_end: set                   # symbols whose data stops before the period end
    manifest: dict = field(default_factory=dict)


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- reference data in the raw store

def fetch_reference(root, asof, fetcher=None):
    """Nifty 500 list (industry labels) and Nifty 50 history, stored once per `asof` date."""
    store = RawStore(root)
    fetcher = fetcher or nse.Fetcher(pause=0.6)
    out = {}
    key = "ind_nifty500list_%s.csv" % asof.isoformat()
    if store.meta("nse", "reference", key) is None:
        status, data = fetcher.get(NIFTY500_URL)
        if status != 200:
            raise DataError("the Nifty 500 list answered %d" % status)
        store.put("nse", "reference", key, data, NIFTY500_URL)
    out["industry"] = key
    key = "NSEI_2015-01-01_%s.json" % asof.isoformat()
    if store.meta("yahoo", "index", key) is None:
        p1 = int(_dt.datetime(2015, 1, 1, tzinfo=IST).timestamp())
        p2 = int(_dt.datetime.combine(asof, _dt.time(), IST).timestamp())
        url = INDEX_URL.format(p1=p1, p2=p2)
        status, data = fetcher.get(url)
        if status != 200:
            raise DataError("the Nifty 50 history answered %d" % status)
        store.put("yahoo", "index", key, data, url)
    out["index"] = key
    return out


def _latest(store, provider, dataset, prefix):
    keys = [k for k in store.keys(provider, dataset) if k.startswith(prefix)]
    if not keys:
        raise DataError("no %s/%s/%s* in the raw store: run python -m india_quant.research fetch" %
                        (provider, dataset, prefix))
    return sorted(keys)[-1]


def read_industry(store):
    import csv
    import io
    key = _latest(store, "nse", "reference", "ind_nifty500list_")
    text = store.read("nse", "reference", key).decode("utf-8-sig", "replace")
    return {r["Symbol"].strip(): r["Industry"].strip() for r in csv.DictReader(io.StringIO(text))
            if r.get("Symbol") and r.get("Industry")}, key


def read_index(store):
    key = _latest(store, "yahoo", "index", "NSEI_")
    res = json.loads(store.read("yahoo", "index", key).decode("utf-8"))["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    out = {}
    for ts, c in zip(res["timestamp"], q["close"]):
        if c is not None:
            out[_dt.datetime.fromtimestamp(int(ts), IST).date()] = float(c)
    return [{"d": d, "c": c} for d, c in sorted(out.items())], key


# ---------------------------------------------------------------- universe

def first_sessions(dates):
    out, seen = [], set()
    for d in dates:
        if (d.year, d.month) not in seen:
            seen.add((d.year, d.month))
            out.append(d)
    return out


def liquid_universe(raw, calendar, size=200, lookback=63, min_price=50.0):
    """raw = {symbol: [(date, close_raw, volume)]} sorted. -> {month first session: {symbol: rank}}.
    Uses only rows dated before the first session of the month."""
    import bisect
    months = first_sessions(calendar)
    dates = {s: [r[0] for r in rows] for s, rows in raw.items()}
    out = {}
    for m in months:
        scored = []
        for s, rows in raw.items():
            k = bisect.bisect_left(dates[s], m)          # rows[:k] are strictly before m
            if k < lookback or rows[k - 1][1] < min_price:
                continue
            tv = [r[1] * r[2] for r in rows[k - lookback:k]]
            scored.append((-statistics.median(tv), s))
        scored.sort()
        out[m] = {s: n + 1 for n, (_, s) in enumerate(scored[:size])}
    return out


def membership(universe, d):
    """The month's membership for date d (the latest month start at or before d)."""
    best = None
    for m in universe:
        if m <= d and (best is None or m > best):
            best = m
    return universe.get(best, {})


# ---------------------------------------------------------------- load

def periods(protocol):
    p = protocol["periods"]
    dev, hold = p["development"], p["holdout"]
    f = _dt.date.fromisoformat
    return {"development": (f(dev["signals_from"]), f(dev["signals_to"]), f(dev["bars_to"])),
            "holdout": (f(hold["signals_from"]), f(hold["signals_to"]), f(hold["bars_to"]))}


def load(root, protocol, period, _cache={}):
    if period not in ("development", "holdout"):
        raise DataError("period is development or holdout")
    _, _, bars_to = periods(protocol)[period]
    path = Path(root) / "processed" / "cash_eq_adjusted.parquet"
    if not path.exists():
        raise DataError("no %s: build it with python -m india_quant.data process" % path)
    first = _dt.date.fromisoformat(protocol["data"]["first_bar"])
    ck = (str(path), period, bars_to)
    if ck in _cache:
        return _cache[ck]
    import pyarrow.parquet as pq
    import pyarrow.compute as pc
    t = pq.read_table(path, columns=["date", "symbol", "open", "high", "low", "close", "close_raw", "volume",
                                     "suspect_jump"])
    t = t.filter(pc.and_(pc.greater_equal(t["date"], first), pc.less_equal(t["date"], bars_to)))
    store = RawStore(root)
    index, index_key = read_index(store)
    index = [b for b in index if first <= b["d"] <= bars_to]
    industry, industry_key = read_industry(store)
    calendar = [b["d"] for b in index]
    bars, raw, suspect = {}, {}, {}
    cols = t.to_pydict()
    for d, s, o, h, l, c, cr, v, sj in zip(cols["date"], cols["symbol"], cols["open"], cols["high"], cols["low"],
                                            cols["close"], cols["close_raw"], cols["volume"], cols["suspect_jump"]):
        bars.setdefault(s, []).append({"d": d, "o": o, "h": h, "l": l, "c": c, "v": v or 0})
        raw.setdefault(s, []).append((d, cr, v or 0))
        if sj:
            suspect.setdefault(s, set()).add(d)
    for s in bars:
        order = sorted(range(len(bars[s])), key=lambda k: bars[s][k]["d"])
        bars[s] = [bars[s][k] for k in order]
        raw[s] = [raw[s][k] for k in order]
    u = protocol["universe"]
    uni = liquid_universe(raw, calendar, u["size"], u["lookback"], u["min_price"])
    months = sorted(uni)
    members = set()
    for s, bl in bars.items():
        mi = -1
        for b in bl:
            while mi + 1 < len(months) and months[mi + 1] <= b["d"]:
                mi += 1
            r = uni[months[mi]].get(s) if mi >= 0 else None
            b["u"], b["rank"] = r is not None, r
            if r is not None:
                members.add(s)
    bars = {s: bl for s, bl in bars.items() if s in members}   # never a member: never tradable
    last_session = calendar[-1]
    force_end = {s for s, bl in bars.items() if bl[-1]["d"] < last_session}
    up = F.sma([b["c"] for b in index], 200)
    ctx = {"market_up": {b["d"]: (up[i] is not None and b["c"] > up[i]) for i, b in enumerate(index)},
           "index_close": {b["d"]: b["c"] for b in index},
           "industry": industry}
    manifest = {"cash_eq_adjusted_sha256": _sha(path), "index": index_key, "industry": industry_key,
                "bars_to": bars_to.isoformat(), "symbols": len(bars), "sessions": len(calendar),
                "universe_months": len(months), "force_end_symbols": len(force_end)}
    ds = Dataset(period, bars, index, ctx, calendar, {s: v for s, v in suspect.items() if s in bars}, force_end,
                 manifest)
    _cache[ck] = ds
    return ds
