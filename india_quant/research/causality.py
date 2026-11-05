"""The look-ahead audit: would this strategy have made the same decision without the future?

audit(strategy, ds, protocol) recomputes decisions on data that ends at a cut, and compares them with the
full run. Anything that differs used information from after the cut. It reads no P&L and writes nothing.
Sampling is seeded, so a repeat is identical. See research/tester_validation/PREREGISTRATION_2_lookahead.md.

It cannot see hindsight built into a strategy's rules. That is what pre-registration and the holdout are for.
"""

import datetime as _dt
import math
import random

from . import data as D

SYMBOLS = 40
RANDOM_CUTS = 8
SIGNAL_CUTS = 12
CROSS_DATES = 10
CROSS_SYMBOLS = 60
ENGINE_CUTS = 8
SEED = 20261105
MAX_SHOWN = 20
SCALE = 0.5
SHIFT = 1234.5


class LookAheadAccess(RuntimeError):
    """A strategy read market data dated after the cut."""


class GuardedChain:
    """An option chain that refuses any date after the cut."""

    def __init__(self, chain, cut):
        self._chain, self._cut = chain, cut

    def __getattr__(self, name):
        fn = getattr(self._chain, name)
        if not callable(fn):
            raise LookAheadAccess("direct access to chain.%s" % name)

        def guarded(*args, **kw):
            # every chain look-up is (symbol, date, ...), except resolve, which is (symbol, expiry, date)
            at = 2 if name == "resolve" else 1
            if len(args) > at and isinstance(args[at], _dt.date) and args[at] > self._cut:
                raise LookAheadAccess("chain.%s read %s after the cut %s" % (name, args[at], self._cut))
            return fn(*args, **kw)
        return guarded


class _AsOf:
    """A dated table as of one date, without copying it: the direct scan makes a great many of these."""

    def __init__(self, table, cut):
        self._t, self._cut = table, cut

    def get(self, d, default=None):
        return self._t.get(d, default) if d <= self._cut else default

    def __getitem__(self, d):
        if d > self._cut:
            raise KeyError(d)
        return self._t[d]

    def __contains__(self, d):
        return d <= self._cut and d in self._t

    def __iter__(self):
        return iter(d for d in self._t if d <= self._cut)

    def keys(self):
        return [d for d in self._t if d <= self._cut]

    def values(self):
        return [v for d, v in self._t.items() if d <= self._cut]

    def items(self):
        return [(d, v) for d, v in self._t.items() if d <= self._cut]

    def __len__(self):
        return len(self.keys())


def _lazy_context(ctx, cut):
    out = {}
    for k, v in (ctx or {}).items():
        if isinstance(v, dict) and v and isinstance(next(iter(v)), _dt.date):
            out[k] = _AsOf(v, cut)
        elif hasattr(v, "quote") and hasattr(v, "expiries"):
            out[k] = GuardedChain(v, cut)
        else:
            out[k] = v
    return out


def truncate_context(ctx, cut):
    """The context as of the cut: any table keyed by date loses its later rows."""
    out = {}
    for k, v in (ctx or {}).items():
        if isinstance(v, dict) and v and isinstance(next(iter(v)), _dt.date):
            out[k] = {d: x for d, x in v.items() if d <= cut}
        elif hasattr(v, "quote") and hasattr(v, "expiries"):
            out[k] = GuardedChain(v, cut)
        else:
            out[k] = v
    return out


def _same(a, b):
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, float) or isinstance(b, float):
        try:
            return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9)
        except (TypeError, ValueError):
            return False
    return a == b


def _bar_date(b):
    v = b.get("d", b.get("t"))
    return v.date() if isinstance(v, _dt.datetime) else v


class _Audit:
    def __init__(self):
        self.violations, self.cuts, self.compared = [], 0, 0

    def flag(self, kind, where, detail):
        self.violations.append({"test": kind, "where": where, "detail": str(detail)[:200]})

    def result(self, sid):
        kinds = {}
        for v in self.violations:
            kinds[v["test"]] = kinds.get(v["test"], 0) + 1
        return {"strategy": sid, "clean": not self.violations, "violations_total": len(self.violations), "by_test": kinds,
                "shown": self.violations[:MAX_SHOWN], "cuts": self.cuts, "values_compared": self.compared}

    def features(self, where, full, cut_f, c):
        """Every list feature, up to the cut, must be what the full run computed."""
        for k, v in (cut_f or {}).items():
            if not isinstance(v, (list, tuple)) or k not in full:
                continue
            for i in range(min(len(v), c + 1)):
                self.compared += 1
                if not _same(v[i], full[k][i]):
                    self.flag("feature", where, "%s[%d] is %r on data cut at %d, %r on the full data" % (k, i, v[i], c, full[k][i]))
                    break


def _sig_key(sig):
    if sig is None:
        return None
    return (sig.direction, round(sig.stop_distance, 6) if sig.stop_distance is not None else None, sig.target_r, sig.reason)


def _plan_at(strategy, i, bars, f, ctx, sig):
    if strategy.definition.kind == "futures":
        return strategy.exit_plan(i, bars, f, ctx, 1 if sig.direction == "long" else -1)
    return strategy.exit_plan(i, bars, f, ctx)


def _window_indexes(bars, lo, hi):
    return [i for i, b in enumerate(bars) if lo <= _bar_date(b) <= hi and i + 1 < len(bars)]


def _sample_symbols(ds, rng, n):
    syms = sorted(ds.bars)
    return syms if len(syms) <= n else sorted(rng.sample(syms, n))


def _audit_bars(strategy, ds, a, rng, lo, hi, symbols, random_cuts, signal_cuts):
    """Per-stock and futures: features, signals, exits, scale or shift."""
    kind = strategy.definition.kind
    for sym in _sample_symbols(ds, rng, symbols):
        bars = ds.bars[sym]
        f = strategy.prepare(bars, ds.context)
        idx = _window_indexes(bars, lo, hi)
        if not idx:
            continue
        sigs = {}
        for i in idx:
            s = strategy.signal_at(i, bars, f, ds.context)
            if s is not None:
                sigs[i] = s
            # the direct scan, at every bar: code reading later bars or later context cannot do so here, and a
            # peek that only REMOVES trades leaves no trace on signal days, so sampling would rarely meet it
            a.compared += 1
            try:
                direct = strategy.signal_at(i, bars[:i + 1], f, _lazy_context(ds.context, _bar_date(bars[i])))
            except Exception as e:
                a.flag("signal", "%s %s" % (sym, _bar_date(bars[i])), "raised %s: %s" % (type(e).__name__, e))
                continue
            if _sig_key(direct) != _sig_key(s):
                a.flag("signal", "%s %s" % (sym, _bar_date(bars[i])), "%r reading only this bar and earlier, %r reading everything" %
                       (_sig_key(direct), _sig_key(s)))
        chosen = sorted(rng.sample(sorted(sigs), min(signal_cuts, len(sigs))))
        others = rng.sample(idx, min(random_cuts, len(idx)))
        for c in sorted(set(chosen) | set(others)):
            a.cuts += 1
            cut_date = _bar_date(bars[c])
            where = "%s %s" % (sym, cut_date)
            head, ctx = bars[:c + 1], truncate_context(ds.context, cut_date)
            try:
                cf = strategy.prepare(head, ctx)
                a.features(where, f, cf, c)
                s_cut = strategy.signal_at(c, head, cf, ctx)
            except Exception as e:               # reading past the end of the data is itself the finding
                a.flag("signal", where, "raised %s: %s" % (type(e).__name__, e))
                continue
            a.compared += 1
            if _sig_key(s_cut) != _sig_key(sigs.get(c)):
                a.flag("signal", where, "%r on data cut here, %r on the full data" % (_sig_key(s_cut), _sig_key(sigs.get(c))))
                continue
            _invariance(strategy, a, kind, head, c, s_cut, ctx, where)
            if s_cut is not None:
                _exits(strategy, a, bars, f, c, sigs[c], ds, where, rng)


def _invariance(strategy, a, kind, head, c, sig, ctx, where):
    """Adjusted price levels depend on later corporate actions or rolls. A rule must not read them."""
    if kind == "per_stock":
        moved = [dict(b, o=b["o"] * SCALE, h=b["h"] * SCALE, l=b["l"] * SCALE, c=b["c"] * SCALE) for b in head]
        name, expect = "price scale", SCALE
    elif kind == "futures":
        moved = [dict(b, o=b["o"] + SHIFT, h=b["h"] + SHIFT, l=b["l"] + SHIFT, c=b["c"] + SHIFT) for b in head]
        name, expect = "price shift", 1.0
    else:
        return
    try:
        s2 = strategy.signal_at(c, moved, strategy.prepare(moved, ctx), ctx)
    except Exception as e:
        a.flag(name, where, "raised %s: %s" % (type(e).__name__, e))
        return
    a.compared += 1
    if (sig is None) != (s2 is None):
        a.flag(name, where, "signal %s on prices as given, %s after the change" % (sig is not None, s2 is not None))
    elif sig is not None and (sig.direction != s2.direction or not math.isclose(sig.stop_distance * expect, s2.stop_distance, rel_tol=1e-6)):
        a.flag(name, where, "stop %r became %r" % (sig.stop_distance, s2.stop_distance))


def _exits(strategy, a, bars, f, i, sig, ds, where, rng):
    """During a position held from signal i, the exit rule at bar j must not depend on what follows j."""
    plan = _plan_at(strategy, i, bars, f, ds.context, sig)
    if plan.exit_fn is None:
        return
    last = min(i + 40, len(bars) - 2)
    first_true = next((j for j in range(i + 1, last + 1) if plan.exit_fn(j)), None)
    before = list(range(i + 1, first_true if first_true else last + 1))
    cuts = rng.sample(before, min(2, len(before))) + ([first_true] if first_true else [])
    for j in cuts:
        a.cuts += 1
        cut_date = _bar_date(bars[j])
        head, ctx = bars[:j + 1], truncate_context(ds.context, cut_date)
        try:
            cf = strategy.prepare(head, ctx)
            p2 = _plan_at(strategy, i, head, cf, ctx, sig)
            got = bool(p2.exit_fn(j))
        except Exception as e:
            a.flag("exit", "%s, position from %s" % (where, _bar_date(bars[i])), "raised %s: %s" % (type(e).__name__, e))
            continue
        a.compared += 1
        if got != bool(plan.exit_fn(j)) or not _same(p2.stop_distance, plan.stop_distance):
            a.flag("exit", "%s, position from %s" % (where, _bar_date(bars[i])), "exit rule at %s differs on data cut there" % cut_date)


def _audit_cross(strategy, ds, a, rng, lo, hi, n_dates, n_symbols):
    dates = strategy.rebalance_dates(ds.calendar)
    inside = [d for d in dates if lo <= d <= hi]
    if not inside:
        return
    chosen = sorted(rng.sample(inside, min(n_dates, len(inside))))
    feats = {}
    for d in chosen:
        a.cuts += 1
        head_cal = [x for x in ds.calendar if x <= d]
        if [x for x in strategy.rebalance_dates(head_cal)] != [x for x in dates if x <= d]:
            a.flag("calendar", str(d), "rebalance dates differ on a calendar cut here")
        ctx = truncate_context(ds.context, d)
        live = {}
        for s, bars in ds.bars.items():
            k = next((j for j in range(len(bars) - 1, -1, -1) if bars[j]["d"] == d), None) if bars[-1]["d"] >= d >= bars[0]["d"] else None
            if k is not None and bars[k].get("u", True):
                live[s] = k
        names = sorted(live)
        names = names if len(names) <= n_symbols else sorted(rng.sample(names, n_symbols))
        full_snap, cut_snap, scaled_snap = {}, {}, {}
        try:
            for s in names:
                bars, k = ds.bars[s], live[s]
                if s not in feats:
                    feats[s] = strategy.prepare(bars, ds.context)
                head = bars[:k + 1]
                cf = strategy.prepare(head, ctx)
                a.features("%s %s" % (s, d), feats[s], cf, k)
                full_snap[s], cut_snap[s] = (k, bars, feats[s]), (k, head, cf)
                moved = [dict(b, o=b["o"] * SCALE, h=b["h"] * SCALE, l=b["l"] * SCALE, c=b["c"] * SCALE) for b in head]
                scaled_snap[s] = (k, moved, strategy.prepare(moved, ctx))
            picks_full = strategy.select(d, full_snap, ds.context)
            picks_cut = strategy.select(d, cut_snap, ctx)
            picks_scaled = strategy.select(d, scaled_snap, ctx)
        except Exception as e:
            a.flag("signal", str(d), "raised %s: %s" % (type(e).__name__, e))
            continue
        a.compared += 1
        key = lambda ps: [(p.instrument, p.direction) for p in ps]  # noqa: E731
        if key(picks_full) != key(picks_cut):
            a.flag("signal", str(d), "picks %s on data cut here, %s on the full data" % (key(picks_cut), key(picks_full)))
        elif key(picks_cut) != key(picks_scaled):
            a.flag("price scale", str(d), "picks changed when prices were halved")


def _audit_options(strategy, ds, a, rng, lo, hi, random_cuts, signal_cuts):
    chain = ds.context["chain"]
    for sym in sorted(ds.bars):
        bars = ds.bars[sym]
        f = strategy.prepare(bars, ds.context)
        idx = _window_indexes(bars, lo, hi)
        full = {}
        for i in idx:
            st = strategy.structure_at(i, bars, f, chain, sym, ds.context)
            if st is not None:
                full[i] = st
        chosen = sorted(rng.sample(sorted(full), min(signal_cuts, len(full))))
        others = rng.sample(idx, min(random_cuts, len(idx)))
        for c in sorted(set(chosen) | set(others)):
            a.cuts += 1
            d = _bar_date(bars[c])
            where = "%s %s" % (sym, d)
            head, ctx = bars[:c + 1], truncate_context(ds.context, d)
            try:
                cf = strategy.prepare(head, ctx)
                a.features(where, f, cf, c)
                got = strategy.structure_at(c, head, cf, GuardedChain(chain, d), sym, ctx)
            except Exception as e:
                a.flag("signal", where, "raised %s: %s" % (type(e).__name__, e))
                continue
            a.compared += 1
            if got != full.get(c):
                a.flag("signal", where, "%r on data cut here, %r on the full data" % (got, full.get(c)))


def engine_prefix(strategy, ds, protocol, run_fn, cuts=ENGINE_CUTS, seed=SEED):
    """Trades that finished by a cut must be identical on data ending at the cut. -> (violations, trades compared)."""
    lo, hi = D.periods(protocol)[ds.period][:2]
    rng = random.Random(seed)
    span = [d for d in ds.calendar if lo <= d <= hi]
    if not span:
        return [], 0
    full = run_fn(strategy, ds, protocol)
    out, n = [], 0
    for cut in sorted(rng.sample(span[len(span) // 4:], min(cuts, len(span) - len(span) // 4))):
        bars = {s: [b for b in bl if _bar_date(b) <= cut] for s, bl in ds.bars.items()}
        bars = {s: bl for s, bl in bars.items() if bl}
        # a stock still trading at the cut has not ended: its open position must not be closed for it
        ended = {s for s in ds.force_end if s in bars and _bar_date(ds.bars[s][-1]) < cut}
        ds2 = D.Dataset(ds.period, bars, ds.index, truncate_context(ds.context, cut), [d for d in ds.calendar if d <= cut],
                        ds.suspect, ended, dict(ds.manifest))
        got = run_fn(strategy, ds2, protocol)
        ds2.manifest.pop("unfilled_attempts", None)
        key = lambda t: (t["symbol"], t["signal_date"])  # noqa: E731
        short = {key(t): t for t in got}
        long_ = {key(t): t for t in full}
        # both ways: a trade finished before the cut, on either version of the data, must be the same trade on the other
        for t, other, name in [(t, short, "the data cut at %s" % cut) for t in full] + [(t, long_, "the full data") for t in got]:
            if t["exit_date"] < cut:
                n += 1
                o = other.get(key(t))
                if o is None:
                    out.append("%s %s: missing on %s" % (t["symbol"], t["signal_date"], name))
                elif (o["exit_date"], o["exit"], o["entry"], o["r"]) != (t["exit_date"], t["exit"], t["entry"], t["r"]):
                    out.append("%s %s: exit %s at %s becomes %s at %s on %s" %
                               (t["symbol"], t["signal_date"], t["exit_date"], t["exit"], o["exit_date"], o["exit"], name))
    ds.manifest.pop("unfilled_attempts", None)
    return out, n


def audit(strategy, ds, protocol, run_fn=None, symbols=SYMBOLS, random_cuts=RANDOM_CUTS, signal_cuts=SIGNAL_CUTS,
          n_dates=CROSS_DATES, n_symbols=CROSS_SYMBOLS, seed=SEED):
    """-> {strategy, clean, violations_total, by_test, shown, cuts, values_compared, engine_trades_compared}."""
    a = _Audit()
    rng = random.Random(seed)
    lo, hi = D.periods(protocol)[ds.period][:2]
    kind = strategy.definition.kind
    if kind in ("per_stock", "futures"):
        _audit_bars(strategy, ds, a, rng, lo, hi, symbols, random_cuts, signal_cuts)
    elif kind == "cross_sectional":
        _audit_cross(strategy, ds, a, rng, lo, hi, n_dates, n_symbols)
    elif kind == "options":
        _audit_options(strategy, ds, a, rng, lo, hi, random_cuts, signal_cuts)
    else:
        raise ValueError("%s: intraday strategies use audit_intraday" % strategy.definition.key())
    engine_n = 0
    if run_fn is not None:
        problems, engine_n = engine_prefix(strategy, ds, protocol, run_fn, seed=seed)
        for p in problems:
            a.flag("engine prefix", "", p)
    out = a.result(strategy.definition.key())
    out["engine_trades_compared"] = engine_n
    return out


def audit_intraday(strategy, sessions, context=None, seed=SEED, cuts_per_session=6):
    """sessions = {symbol: {date: [bar or None]}}. A session cut at bar k must give the same decision up to k."""
    a = _Audit()
    rng = random.Random(seed)
    for sym in sorted(sessions):
        prev = None
        for d in sorted(sessions[sym]):
            day = sessions[sym][d]
            ctx = dict(context or {}, prev_close=prev)
            full = strategy.session_signal(day, ctx)
            cuts = rng.sample(range(len(day)), min(cuts_per_session, len(day)))
            if full:
                cuts = sorted(set(cuts) | {full[0], max(full[0] - 1, 0)})
            for k in sorted(cuts):
                a.cuts += 1
                head = list(day[:k + 1]) + [None] * (len(day) - k - 1)
                try:
                    got = strategy.session_signal(head, ctx)
                except Exception as e:
                    a.flag("signal", "%s %s bar %d" % (sym, d, k), "raised %s: %s" % (type(e).__name__, e))
                    continue
                a.compared += 1
                want = full[:3] if full and full[0] <= k else None
                have = got[:3] if got else None
                same = (want is None and have is None) or (want is not None and have is not None and want[0] == have[0] and
                                                           _same(float(want[1]), float(have[1])) and want[2] == have[2])
                if not same:
                    a.flag("signal", "%s %s bar %d" % (sym, d, k), "%r on a session cut here, %r on the full session" % (have, want))
            bars = [b for b in day if b is not None]
            prev = bars[-1]["c"] if bars else prev
    return a.result(strategy.definition.key())
