"""Historical warm-up for research strategies: development data and forward data only, never the holdout.

The protocol's periods (config/research/protocol.json): development bars to 2025-10-31, the holdout 2025-11-01 to
2026-10-30, the forward period from 2026-11-02. A strategy evaluated on a forward session d is given:

    development bars   the last `required_bars` sessions on or before the development end (indicator warm-up)
    forward bars       every forward session strictly before d, then d itself once it is complete

Every read asks for exactly those two date ranges (a pyarrow filter: date <= development end OR forward start <= date
< end), and every returned row is checked again (HoldoutGuard): a holdout date anywhere is an error, never a warning.
Index closes come from the NSE file (protocol v19) under the same two ranges.

THE GAP. Between the last development bar and the first forward bar lies the holdout year, which is never read. An
indicator whose look-back reaches back past the first forward bar therefore spans a hole of ~250 sessions: a 252-session
momentum measured across it covers two calendar years, a 63-session window mixes two different markets. Warm-up does not
hide this: required_bars() says how far each strategy looks back, and gap_in_lookback() tells, for a signal on a given
bar, whether its look-back crosses the hole. Such a signal is recorded with that flag and never qualifies for paper
execution; once the forward period is longer than a strategy's look-back, its signals are clean.

Adjustment: processed prices are back-adjusted for every later split, holdout and future ones included. Development
bars are re-scaled to development-period events only, and forward bars evaluated at session D to events up to D only, so
neither a holdout corporate action nor a later one reaches an indicator.

State: the development warm-up is read once and kept in <home>/shadow/warmup_<dev end>_<bars>.parquet (derived data);
forward bars are re-read per session (a few rows), so nothing is recomputed from the raw history on a restart.
"""

import datetime as _dt
import json
from pathlib import Path

LOOKBACK_PARAMS = ("window", "lookback", "vol_n", "ma_long", "slow", "fast", "trend_ma", "exit_ma", "nr", "rsi_n")


class HoldoutAccess(RuntimeError):
    """A holdout observation reached the engine: a hard error, the read is discarded."""


def periods():
    from ..research import data as RD
    from ..research import runner as R
    p = RD.periods(R.load_protocol()[0])
    return {"development_end": p["development"][2], "holdout": (p["holdout"][0], p["holdout"][2]), "forward_from": p["forward"][0]}


class HoldoutGuard:
    def __init__(self, per=None):
        self.p = per or periods()
        self.lo, self.hi = self.p["holdout"]

    def check_dates(self, dates, where):
        bad = [d for d in dates if self.lo <= d <= self.hi]
        if bad:
            raise HoldoutAccess("%s returned %d holdout observation(s) (%s .. %s): refused" % (where, len(bad), min(bad), max(bad)))

    def filters(self, first_dev, forward_before=None, extra=None):
        """DNF filters: development [first_dev, dev end] OR forward [forward_from, forward_before)."""
        dev = [("date", ">=", first_dev), ("date", "<=", self.p["development_end"])]
        fwd = [("date", ">=", self.p["forward_from"])]
        if forward_before is not None:
            fwd.append(("date", "<", forward_before))
        if extra:
            dev, fwd = dev + extra, fwd + extra
        return [dev, fwd]


def required_bars(strategy):
    """How many past sessions a strategy reads: its largest look-back parameter (plus its skip), ATR(14) and a margin."""
    p = strategy.definition.p
    n = max([int(v) for k, v in p.items() if k in LOOKBACK_PARAMS and isinstance(v, (int, float))] + [20])
    n += int(p.get("skip", 0))
    return max(n, 14) + 30


def first_dev_date(n_bars, dev_end):
    """A calendar start that holds n_bars sessions before dev_end (about 245 sessions a year, with room)."""
    return dev_end - _dt.timedelta(days=int(n_bars * 1.6) + 30)


def _rows(data_root, filters, guard, where):
    import pyarrow.parquet as pq
    t = pq.read_table(Path(data_root) / "processed" / "cash_eq_adjusted.parquet",
                      columns=["date", "symbol", "open", "high", "low", "close", "close_raw", "volume", "adj_factor"], filters=filters)
    guard.check_dates(set(t["date"].to_pylist()), where)
    out = {}
    for r in sorted(t.to_pylist(), key=lambda r: (r["symbol"], r["date"])):
        out.setdefault(r["symbol"], []).append(r)
    return out


def _scaled(rows, ref):
    """Bars in the units of the reference factor: price x ref / factor removes every adjustment for events after the
    reference bar (processed prices are back-adjusted for ALL later events, holdout and future ones included)."""
    out = []
    for r in rows:
        k = r["adj_factor"] or 1.0
        m = ref / k                                    # adjusted / k_ref = raw x (k / k_ref)
        out.append({"d": r["date"], "o": r["open"] / ref, "h": r["high"] / ref, "l": r["low"] / ref, "c": r["close"] / ref,
                    "v": int(round((r["volume"] or 0) * ref)), "u": True, "rank": None, "raw_c": r["close_raw"], "k": k, "m": m})
    return out


def read_development(data_root, symbols, n_bars, guard=None):
    """{symbol: the last n_bars development bars}, adjusted for development-period events only (not for any split in the
    holdout or later): prices / factor of the last development bar."""
    guard = guard or HoldoutGuard()
    first = first_dev_date(n_bars, guard.p["development_end"])
    extra = [("symbol", "in", sorted(symbols))] if symbols is not None else []
    rows = _rows(data_root, [[("date", ">=", first), ("date", "<=", guard.p["development_end"])] + extra], guard, "development read")
    out = {}
    for sym, rs in rows.items():
        rs = rs[-n_bars:]
        out[sym] = _scaled(rs, rs[-1]["adj_factor"] or 1.0)
    return out


def read_forward(data_root, symbols, through, guard=None):
    """{symbol: forward bars up to and including `through`}, adjusted only for events on or before `through` (never for a
    later split): prices / factor of the symbol's last bar on or before `through`."""
    guard = guard or HoldoutGuard()
    extra = [("symbol", "in", sorted(symbols))] if symbols is not None else []
    rows = _rows(data_root, [[("date", ">=", guard.p["forward_from"]), ("date", "<=", through)] + extra], guard, "forward read")
    return {sym: _scaled(rs, rs[-1]["adj_factor"] or 1.0) for sym, rs in rows.items()}


def bars_at(dev, fwd):
    """The series a strategy sees at a forward session: development warm-up, then forward bars (the holdout hole between)."""
    out = {}
    for sym in set(dev) | set(fwd):
        out[sym] = list(dev.get(sym, [])) + list(fwd.get(sym, []))
    return out


def read_index(data_root, forward_before=None, guard=None, symbol="NIFTY"):
    """[{d, c}] Nifty 50 (or Nifty Bank) closes from processed/index_eod.parquet in the two permitted ranges."""
    import pyarrow.parquet as pq
    guard = guard or HoldoutGuard()
    path = Path(data_root) / "processed" / "index_eod.parquet"
    if not path.exists():
        return []
    t = pq.read_table(path, columns=["date", "symbol", "close"],
                      filters=guard.filters(_dt.date(2000, 1, 1), forward_before, [("symbol", "=", symbol)]))
    guard.check_dates(set(t["date"].to_pylist()), "index read")
    return sorted(({"d": d, "c": c} for d, c in zip(t["date"].to_pylist(), t["close"].to_pylist())), key=lambda b: b["d"])


MARKET_FILTER_BARS = 200


def context(index, industry=None):
    """The research strategies' context from index bars: market_up (close above its 200-session average) and index_close.
    The average is computed across the holdout gap like any other indicator; watch_market_filter() and
    market_filter_crosses_gap() tell whether a strategy consulted it while its 200-session window still spans the hole."""
    from ..strategy import features as F
    up = F.sma([b["c"] for b in index], MARKET_FILTER_BARS)
    return {"market_up": {b["d"]: (up[i] is not None and b["c"] > up[i]) for i, b in enumerate(index)},
            "index_close": {b["d"]: b["c"] for b in index}, "industry": industry or {}}


class _Watched(dict):
    """market_up, remembering whether it was looked at."""
    used = False

    def get(self, *a):
        self.used = True
        return dict.get(self, *a)

    def __getitem__(self, k):
        self.used = True
        return dict.__getitem__(self, k)

    def __contains__(self, k):
        self.used = True
        return dict.__contains__(self, k)


def watch_market_filter(ctx):
    """-> (the same context with a watched market_up, the watch: .used is True once a strategy consulted the filter)."""
    seen = _Watched((ctx or {}).get("market_up") or {})
    return dict(ctx or {}, market_up=seen), seen


def market_filter_crosses_gap(ctx, d, forward_from):
    """True when the 200-session average behind market_up at d still includes development closes (the holdout hole)."""
    n = sum(1 for x in ((ctx or {}).get("index_close") or {}) if forward_from <= x <= d)
    return n < MARKET_FILTER_BARS


def gap_in_lookback(bars, i, n, forward_from):
    """True when the n sessions ending at bar i include both a development bar and a forward bar (the holdout hole)."""
    lo = max(0, i - n)
    return bars[lo]["d"] < forward_from <= bars[i]["d"]


def evaluate_per_stock(impl, bars, d, ctx, forward_from, evaluate_gap=True):
    """THE per-stock evaluation of a research strategy at forward session d, used by shadow evaluation and by the actual
    forward paper path alike, so identical permitted histories give identical answers.
      bars   the symbol's series from bars_at(): development warm-up + forward bars through d (adjusted as of d)
      ctx    context() of the index read through d, with industry labels
    The strategy sees the last required_bars + 5 bars (window), as the shadow always has. -> {"status": ...}:
      no_bar         the series does not end on d
      insufficient   fewer bars than the look-back needs
      deferred_gap   (evaluate_gap False) the look-back crosses the holdout gap: not evaluated at all
      evaluated      with signal, plan (None without a signal), window, i, req and gap (True: the look-back crosses the
                     holdout gap; such a signal never qualifies for paper execution)"""
    if not bars or bars[-1]["d"] != d:
        return {"status": "no_bar"}
    req = required_bars(impl)
    if len(bars) < req:
        return {"status": "insufficient", "req": req, "have": len(bars)}
    w = bars[-(req + 5):]
    i = len(w) - 1
    gap = gap_in_lookback(w, i, req, forward_from)
    if gap and not evaluate_gap:
        held = sum(1 for b in bars if b["d"] >= forward_from)
        return {"status": "deferred_gap", "req": req, "forward_bars": held, "forward_bars_needed": req + 1}
    watched, seen = watch_market_filter(ctx)
    f = impl.prepare(w, watched)
    sig = impl.signal_at(i, w, f, watched)
    plan = impl.exit_plan(i, w, f, watched) if sig is not None else None
    if seen.used and market_filter_crosses_gap(ctx, d, forward_from):     # the filter's 200-session window is look-back too
        if not evaluate_gap:
            return {"status": "deferred_gap", "req": MARKET_FILTER_BARS, "what": "market filter",
                    "forward_bars": sum(1 for x in (ctx.get("index_close") or {}) if forward_from <= x <= d),
                    "forward_bars_needed": MARKET_FILTER_BARS}
        gap = True
    return {"status": "evaluated", "signal": sig, "plan": plan, "window": w, "i": i, "req": req, "gap": gap, "features": f}


def exit_rule_due(impl, bars, signal_date, ctx):
    """The research strategy's own exit rule (exit_fn of its exit plan at the signal bar) at the last bar of `bars`, the
    same series and context its signal was evaluated with (as the research simulator passes it). -> True or False."""
    if impl is None or not hasattr(impl, "exit_plan") or not signal_date:
        return False
    idx = {b["d"].isoformat(): k for k, b in enumerate(bars)}
    i = idx.get(signal_date)
    if i is None:
        return False
    f = impl.prepare(bars, ctx)
    plan = impl.exit_plan(i, bars, f, ctx)
    fn = getattr(plan, "exit_fn", None)
    return bool(fn and fn(len(bars) - 1))


def warmup_bars(strategies):
    """The development warm-up length both paths read (one cache file): the longest look-back among the candidates, + 5."""
    return max(required_bars(s) for s in strategies) + 5


def coverage(strategies, bars, forward_from):
    """Per strategy: its look-back, and how many forward sessions are still needed before a signal's look-back is free of the gap."""
    nfwd = max((sum(1 for b in bl if b["d"] >= forward_from) for bl in bars.values()), default=0)
    out = {}
    for sid, s in strategies.items():
        n = required_bars(s)
        out[sid] = {"required_bars": n, "forward_sessions_held": nfwd, "sessions_until_gap_free": max(0, n - nfwd)}
    return out


class BarsCache:
    """The development warm-up, read once: <dir>/warmup_<dev end>_<bars>.parquet (derived; development dates only).
    Forward bars are re-read per session (a few rows), so their adjustment is always as of that session."""

    def __init__(self, directory):
        self.dir = Path(directory)
        self.dir.mkdir(parents=True, exist_ok=True)

    def path(self, dev_end, n_bars):
        return self.dir / ("warmup_%s_%d.parquet" % (dev_end, n_bars))

    def load_or_build(self, data_root, symbols, n_bars, guard=None):
        import pyarrow as pa
        import pyarrow.parquet as pq
        guard = guard or HoldoutGuard()
        p = self.path(guard.p["development_end"], n_bars)
        have = {}
        if p.exists():
            t = pq.read_table(p)
            guard.check_dates(set(t["date"].to_pylist()), "warm-up cache")
            for r in t.to_pylist():
                have.setdefault(r["symbol"], []).append({"d": r["date"], "o": r["o"], "h": r["h"], "l": r["l"], "c": r["c"], "v": r["v"],
                                                         "u": True, "rank": None, "raw_c": r["raw_c"], "k": r["k"], "m": r["m"]})
        missing = sorted(set(symbols) - set(have) - set(self._absent(p)))
        if missing or not p.exists():
            got = read_development(data_root, missing if p.exists() else symbols, n_bars, guard)
            have.update(got)
            absent = sorted(set(self._absent(p)) | (set(missing if p.exists() else symbols) - set(got)))
            rows = [dict(b, date=b["d"], symbol=s) for s, bl in have.items() for b in bl]
            for r in rows:
                r.pop("d"), r.pop("u"), r.pop("rank")
            from ..data.atomic import publish_parquet
            t = pa.Table.from_pylist(rows) if rows else pa.table({"date": pa.array([], pa.date32())})
            publish_parquet(t.replace_schema_metadata({"absent": json.dumps(absent), "development_end": str(guard.p["development_end"])}), p)
        return {s: sorted(bl, key=lambda b: b["d"]) for s, bl in have.items()}

    @staticmethod
    def _absent(p):
        import pyarrow.parquet as pq
        if not p.exists():
            return []
        md = pq.read_metadata(p).metadata or {}
        return json.loads(md.get(b"absent", b"[]").decode())
