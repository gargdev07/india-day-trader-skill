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

import bisect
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
BANK_INDEX_URL = INDEX_URL.replace("NSEI", "NSEBANK")
SPOT_PREFIX = {"NIFTY": "NSEI_", "BANKNIFTY": "NSEBANK_"}   # the cash index under each future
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
    candidates: set = field(default_factory=set)   # every stock considered, before the universe filter
    master: dict = None              # {symbol: (first date, last date)} from the instrument master, for the survivorship check


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- reference data in the raw store

def fetch_reference(root, asof, fetcher=None, refresh=False, indices=True):
    """Nifty 500 list (industry labels) and Nifty 50 / Nifty Bank histories through `asof` (inclusive), stored once per `asof`
    date; with refresh the index histories are fetched again (a new version is kept only when the content changed).

    The Yahoo index histories serve the development and holdout periods only; the forward period's index closes come from
    NSE (protocol v19, india_quant.data.index_eod). indices=False (the daily run) fetches the Nifty 500 list alone."""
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
    if not indices:
        return out
    key = "NSEI_2015-01-01_%s.json" % asof.isoformat()
    if refresh or store.meta("yahoo", "index", key) is None:
        p1 = int(_dt.datetime(2015, 1, 1, tzinfo=IST).timestamp())
        p2 = int(_dt.datetime.combine(asof + _dt.timedelta(days=1), _dt.time(), IST).timestamp())     # through asof itself
        url = INDEX_URL.format(p1=p1, p2=p2)
        status, data = fetcher.get(url)
        if status != 200:
            raise DataError("the Nifty 50 history answered %d" % status)
        store.put("yahoo", "index", key, data, url)
    out["index"] = key
    key = "NSEBANK_2015-01-01_%s.json" % asof.isoformat()
    if refresh or store.meta("yahoo", "index", key) is None:
        p1 = int(_dt.datetime(2015, 1, 1, tzinfo=IST).timestamp())
        p2 = int(_dt.datetime.combine(asof + _dt.timedelta(days=1), _dt.time(), IST).timestamp())     # through asof itself
        url = BANK_INDEX_URL.format(p1=p1, p2=p2)
        status, data = fetcher.get(url)
        if status != 200:
            raise DataError("the Nifty Bank history answered %d" % status)
        store.put("yahoo", "index", key, data, url)
    out["bank_index"] = key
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


def read_forward_index(root, symbol="NIFTY"):
    """The forward period's index closes (protocol v19): NSE's F&O underlying price, never Yahoo. -> ([{d, c}], key)."""
    from ..data import index_eod
    try:
        return index_eod.read(root, symbol)
    except index_eod.IndexDataError as e:
        raise DataError(str(e))


def read_index(store, prefix="NSEI_"):
    """Yahoo history (development and holdout; the forward period uses read_forward_index)."""
    key = _latest(store, "yahoo", "index", prefix)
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
    """raw = {symbol: (dates, unadjusted closes, traded values)}, each sorted by date.
    -> {month first session: {symbol: rank}}. Uses only rows dated before the first session of the month;
    a stock with no trade in the 5 sessions before it (suspended, delisted) is not eligible."""
    import bisect
    months = first_sessions(calendar)
    pos = {d: n for n, d in enumerate(calendar)}
    out = {}
    for m in months:
        recent = calendar[max(0, pos[m] - 5)]           # must have traded in the last 5 sessions
        scored = []
        for s, (dates, closes, tv) in raw.items():
            k = bisect.bisect_left(dates, m)             # rows [:k] are strictly before m
            if k < lookback or dates[k - 1] < recent or closes[k - 1] < min_price:
                continue
            scored.append((-statistics.median(tv[k - lookback:k]), s))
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

FORWARD_END = _dt.date(2099, 12, 31)


def periods(protocol):
    p = protocol["periods"]
    dev, hold = p["development"], p["holdout"]
    f = _dt.date.fromisoformat
    return {"development": (f(dev["signals_from"]), f(dev["signals_to"]), f(dev["bars_to"])),
            "holdout": (f(hold["signals_from"]), f(hold["signals_to"]), f(hold["bars_to"])),
            # forward paper: signals from the first session after the holdout, bars to whatever has been ingested
            "forward": (f(p.get("forward_paper_from", "2026-11-02")), FORWARD_END, FORWARD_END)}


def load(root, protocol, period, _cache={}):
    if period not in ("development", "holdout", "forward"):
        raise DataError("period is development or holdout")
    _, _, bars_to = periods(protocol)[period]
    path = Path(root) / "processed" / "cash_eq_adjusted.parquet"
    if not path.exists():
        raise DataError("no %s: build it with python -m india_quant.data process" % path)
    first = _dt.date.fromisoformat(protocol["data"]["first_bar"])
    ck = (str(path), period, bars_to)
    if ck in _cache:
        return _cache[ck]
    import numpy as np
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    t = pq.read_table(path, columns=["date", "symbol", "open", "high", "low", "close", "close_raw", "volume",
                                     "suspect_jump"])
    t = t.filter(pc.and_(pc.greater_equal(t["date"], first), pc.less_equal(t["date"], bars_to)))
    t = t.sort_by([("symbol", "ascending"), ("date", "ascending")])
    store = RawStore(root)
    index, index_key = read_forward_index(root, "NIFTY") if period == "forward" else read_index(store)
    index = [b for b in index if first <= b["d"] <= bars_to]
    industry, industry_key = read_industry(store)
    calendar = [b["d"] for b in index]
    if period == "forward":                     # NSE's own sessions (Muhurat and other special sessions included), never Yahoo's
        calendar = sorted(set(t["date"].to_pylist()))
    sym = t["symbol"].to_numpy(zero_copy_only=False)
    cuts = [0] + (np.flatnonzero(sym[1:] != sym[:-1]) + 1).tolist() + [len(sym)]
    dates = t["date"].to_pylist()
    cr = t["close_raw"].to_numpy(zero_copy_only=False).astype(float)
    vol = pc.fill_null(t["volume"], 0).to_numpy(zero_copy_only=False).astype(float)
    tv = cr * vol
    spans, raw = {}, {}
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b > a:
            spans[sym[a]] = (a, b)
            raw[sym[a]] = (dates[a:b], cr[a:b].tolist(), tv[a:b].tolist())
    u = protocol["universe"]
    funds = set()
    if u.get("exclude_fund_units"):              # protocol v20: fund units (ISIN INF...) are not stocks
        funds = fund_units(root)
        if funds is None:                        # visible in the manifest, never silent
            funds, no_master = set(), True
        else:
            no_master = False
        raw = {s: v for s, v in raw.items() if s not in funds}
    uni = liquid_universe(raw, calendar, u["size"], u["lookback"], u["min_price"])
    del raw
    members = set()
    for m in uni.values():
        members.update(m)
    months = sorted(uni)
    cols = {c: t[c].to_numpy(zero_copy_only=False) for c in ("open", "high", "low", "close")}
    # "cr": the as-traded (unadjusted) close, known on its own date. An adjusted price depends on LATER corporate
    # actions, so a rule on an absolute price level must read cr, never c (v2 scanner setups; causality audit)
    sj = pc.fill_null(t["suspect_jump"], False).to_numpy(zero_copy_only=False)
    bars, suspect = {}, {}
    for s_ in sorted(members):
        a, b = spans[s_]
        o, h, l, c = (cols[k][a:b].tolist() for k in ("open", "high", "low", "close"))
        v = vol[a:b].tolist()
        bl, mi = [], -1
        for k in range(b - a):
            d = dates[a + k]
            while mi + 1 < len(months) and months[mi + 1] <= d:
                mi += 1
            r = uni[months[mi]].get(s_) if mi >= 0 else None
            bl.append({"d": d, "o": o[k], "h": h[k], "l": l[k], "c": c[k], "v": int(v[k]), "u": r is not None,
                       "rank": r, "cr": float(cr[a + k])})
            if sj[a + k]:
                suspect.setdefault(s_, set()).add(d)
        bars[s_] = bl
    exit_sha = _merge_exit_series(root, protocol, bars, first, bars_to, suspect)
    sessions = sorted({b["d"] for bl in bars.values() for b in bl})   # NSE's own sessions: any stock traded that day
    pos = {d: n for n, d in enumerate(sessions)}
    for bl in bars.values():                   # session position, so a timed exit counts sessions, not bars
        for b in bl:
            b["k"] = pos[b["d"]]
    last_session = calendar[-1]
    force_end = {s for s, bl in bars.items() if bl[-1]["d"] < last_session}
    up = F.sma([b["c"] for b in index], 200)
    ctx = {"market_up": {b["d"]: (up[i] is not None and b["c"] > up[i]) for i, b in enumerate(index)},
           "index_close": {b["d"]: b["c"] for b in index},
           "industry": industry}
    manifest = {"cash_eq_adjusted_sha256": _sha(path), "index": index_key, "industry": industry_key,
                "bars_to": bars_to.isoformat(), "symbols": len(bars), "sessions": len(calendar),
                "universe_months": len(months), "force_end_symbols": len(force_end)}
    if exit_sha:
        manifest["cash_exit_series_sha256"] = exit_sha
    if u.get("exclude_fund_units"):
        manifest["universe_exclusion_sha256"] = hashlib.sha256(json.dumps(sorted(funds)).encode()).hexdigest()
        manifest["fund_units_excluded"] = len(funds)
        if no_master:
            manifest["fund_unit_master"] = "missing: no fund units could be excluded"
    ds = Dataset(period, bars, index, ctx, calendar, suspect, force_end, manifest, set(spans), instrument_master(root))
    _cache[ck] = ds
    return ds


def _merge_exit_series(root, protocol, bars, first, bars_to, suspect):
    """Protocol cash_exit_series: a member's BE / BZ days join its bars as exit-only bars (u False, so no signal and no
    entry; the engine opens positions on EQ bars only). They are real trades, so a held position's stop, target and exits
    are judged on them. -> the file's sha256, or None when the protocol does not ask for them."""
    spec = protocol.get("cash_exit_series")
    if not spec:
        return None
    path = Path(root) / "processed" / spec["file"]
    if not path.exists():
        raise DataError("no %s: build it with python -m india_quant.data process" % path)
    if not bars:                              # no member yet: nothing to merge (an empty, untyped filter would fail)
        return _sha(path)
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    t = pq.read_table(path, columns=["date", "symbol", "series", "open", "high", "low", "close", "volume", "suspect_jump"])
    t = t.filter(pc.and_(pc.and_(pc.greater_equal(t["date"], first), pc.less_equal(t["date"], bars_to)),
                         pc.is_in(t["series"], value_set=__import__("pyarrow").array(spec["series"]))))
    t = t.filter(pc.is_in(t["symbol"], value_set=__import__("pyarrow").array(sorted(bars))))
    extra = {}
    for r in t.to_pylist():
        extra.setdefault(r["symbol"], []).append(r)
    for sym, rows in extra.items():
        have = {b["d"] for b in bars[sym]}
        add = [{"d": r["date"], "o": r["open"], "h": r["high"], "l": r["low"], "c": r["close"], "v": int(r["volume"] or 0),
                "u": False, "rank": None, "series": r["series"]} for r in rows if r["date"] not in have]
        for r in rows:
            if r["suspect_jump"] and r["date"] not in have:
                suspect.setdefault(sym, set()).add(r["date"])
        if add:
            bars[sym] = sorted(bars[sym] + add, key=lambda b: b["d"])
    return _sha(path)


def fund_units(root):
    """Symbols whose ISIN (any of them, processed/instruments_cash.parquet) begins INF: mutual-fund units such as
    ETFs, gold and liquid funds. Static facts about the instrument, so using them on any date is not look-ahead."""
    path = Path(root) / "processed" / "instruments_cash.parquet"
    if not path.exists():
        return None                          # no master (a test fixture): load() records that nothing was excluded
    import pyarrow.parquet as pq
    return {r["symbol"] for r in pq.read_table(path, columns=["symbol", "isins"]).to_pylist()
            if any(i.startswith("INF") for i in str(r["isins"] or "").split("|"))}


def instrument_master(root):
    """{symbol: (first, last)} for EQ series, from processed/instruments_cash.parquet, or None if it is missing."""
    path = Path(root) / "processed" / "instruments_cash.parquet"
    if not path.exists():
        return None
    import pyarrow.parquet as pq
    return {r["symbol"]: (r["first"], r["last"]) for r in pq.read_table(path, columns=["symbol", "series", "first", "last"]).to_pylist()
            if r["series"] == "EQ"}


def load_futures(root, protocol, period, _cache={}):
    """Index-futures continuous series for a period: bars to the period's end only (the holdout cut)."""
    from ..futures import series as FS
    if period not in ("development", "holdout", "forward"):
        raise DataError("period is development or holdout")
    _, _, bars_to = periods(protocol)[period]
    fu = protocol["futures"]
    path = Path(root) / "processed" / "futidx.parquet"
    ck = (str(path), period, bars_to)
    if ck in _cache:
        return _cache[ck]
    first = _dt.date.fromisoformat(protocol["data"]["first_bar"])
    bars = FS.load(root, tuple(fu["instruments"]), first, bars_to, fu["roll_weekdays"])
    calendar = sorted({b["d"] for bl in bars.values() for b in bl})
    store, spot_keys = RawStore(root), {}
    for sym, bl in bars.items():                # the cash index close, for the basis; bars end at bars_to
        idx, spot_keys[sym] = read_forward_index(root, sym) if period == "forward" else read_index(store, SPOT_PREFIX[sym])
        closes = {x["d"]: x["c"] for x in idx}
        for b in bl:
            b["spot"] = closes.get(b["d"])
    manifest = {"futidx_sha256": _sha(path), "spot": spot_keys, "bars_to": bars_to.isoformat(),
                "instruments": {s: [str(bl[0]["d"]), str(bl[-1]["d"]), len(bl)] for s, bl in bars.items()},
                "rolls": sum(1 for bl in bars.values() for b in bl if b["roll"])}
    ds = Dataset(period, bars, [], {}, calendar, {}, set(), manifest)
    _cache[ck] = ds
    return ds


def load_options(root, protocol, period, _cache={}):
    """Option chains and the futures series for a period: rows to the period's end only (the holdout cut)."""
    from ..futures import series as FS
    from ..options import chain as OC
    if period not in ("development", "holdout", "forward"):
        raise DataError("period is development or holdout")
    _, _, bars_to = periods(protocol)[period]
    path = Path(root) / "processed" / "optidx.parquet"
    ck = (str(path), period, bars_to)
    if ck in _cache:
        return _cache[ck]
    op = protocol["options"]
    first = _dt.date.fromisoformat(protocol["data"]["first_bar"])
    bars = FS.load(root, tuple(op["instruments"]), first, bars_to, protocol["futures"]["roll_weekdays"])
    ch = OC.load(root, first, bars_to)
    manifest = {"optidx_sha256": _sha(path), "futidx_sha256": _sha(Path(root) / "processed" / "futidx.parquet"),
                "bars_to": bars_to.isoformat(), "redated_expiries": {s: len(m) for s, m in ch.moves.items()}}
    ds = Dataset(period, bars, [], {"chain": ch}, sorted({b["d"] for bl in bars.values() for b in bl}), {}, set(), manifest)
    _cache[ck] = ds
    return ds
