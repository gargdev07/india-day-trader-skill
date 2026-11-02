"""Trade statistics, the monthly block bootstrap and CSCV probability of backtest overfitting.

Standard library only. Every function takes the engine's trade dicts (r, r_net, net, costs,
signal_date, exit_date, symbol, ...) and is deterministic for a given seed.
"""

import itertools
import math
import random


def _d(x):
    return x if not isinstance(x, str) else __import__("datetime").date.fromisoformat(x[:10])


def recost(trades, cost_multiplier):
    """The same trades with costs scaled: r_net recomputed from gross, costs and the rupee risk."""
    out = []
    for t in trades:
        risk_inr = t["risk"] * t["shares"]
        c = t["costs"] * cost_multiplier
        out.append(dict(t, costs=round(c, 2), net=round(t["gross"] - c, 2), r_net=round((t["gross"] - c) / risk_inr, 4)))
    return out


def summary(trades):
    n = len(trades)
    if not n:
        return {"trades": 0}
    rn = [t["r_net"] for t in trades]
    wins = [x for x in rn if x > 0]
    losses = [x for x in rn if x <= 0]
    eq = peak = dd = 0.0
    for t in sorted(trades, key=lambda t: (_d(t["exit_date"]), t["symbol"])):
        eq += t["r_net"]
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    hold = [(_d(t["exit_date"]) - _d(t["entry_date"])).days for t in trades]
    years = {}
    for t in trades:
        y = _d(t["signal_date"]).year
        years.setdefault(y, []).append(t["r_net"])
    return {
        "trades": n,
        "win_rate": round(len(wins) / n, 4),
        "avg_r": round(sum(t["r"] for t in trades) / n, 4),
        "avg_r_net": round(sum(rn) / n, 4),
        "sum_r_net": round(sum(rn), 2),
        "profit_factor": round(sum(wins) / -sum(losses), 3) if losses and sum(losses) < 0 else None,
        "max_drawdown_r": round(dd, 2),
        "net_inr": round(sum(t["net"] for t in trades), 2),
        "costs_inr": round(sum(t["costs"] for t in trades), 2),
        "avg_hold_days": round(sum(hold) / n, 1),
        "data_ended": sum(1 for t in trades if t.get("exit_why") == "data ended"),
        "by_year": {str(y): {"trades": len(v), "avg_r_net": round(sum(v) / len(v), 4)} for y, v in sorted(years.items())},
    }


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def block_bootstrap(trades, resamples=5000, seed=20261102, lower_pct=5):
    """Mean net R with calendar months of the exit as blocks (keeps a month's correlated trades
    together). -> {mean, lower, upper, p_le_0}."""
    if not trades:
        return {"mean": None, "lower": None, "upper": None, "p_le_0": None, "blocks": 0}
    blocks = {}
    for t in trades:
        d = _d(t["exit_date"])
        blocks.setdefault((d.year, d.month), []).append(t["r_net"])
    bl = [(sum(v), len(v)) for _, v in sorted(blocks.items())]
    rng = random.Random(seed)
    k = len(bl)
    means = []
    for _ in range(resamples):
        s = n = 0
        for _ in range(k):
            a, b = bl[rng.randrange(k)]
            s += a
            n += b
        means.append(s / n)
    means.sort()
    lo = means[int(len(means) * lower_pct / 100)]
    hi = means[int(len(means) * (100 - lower_pct) / 100) - 1]
    return {"mean": round(mean([t["r_net"] for t in trades]), 4), "lower": round(lo, 4), "upper": round(hi, 4),
            "p_le_0": round(sum(1 for m in means if m <= 0) / len(means), 4), "blocks": k}


def time_blocks(start, end, n):
    """n equal calendar slices of [start, end] -> list of (from, to) dates."""
    import datetime as dt
    span = (end - start).days + 1
    edges = [start + dt.timedelta(days=round(span * i / n)) for i in range(n + 1)]
    return [(edges[i], edges[i + 1] - dt.timedelta(days=1)) for i in range(n)]


def pbo_cscv(variant_trades, start, end, blocks=10):
    """Probability of backtest overfitting by combinatorially symmetric cross-validation.

    variant_trades = {variant: [trades]}. The period is cut into `blocks` time slices; for every
    way to pick half the slices as "in sample", the variant with the best average net R in sample
    is ranked out of sample. PBO = the share of splits where that choice ranks in the bottom half
    (logit <= 0). Needs at least 2 variants. -> {pbo, splits, median_logit}."""
    names = sorted(variant_trades)
    if len(names) < 2:
        return {"pbo": None, "splits": 0, "median_logit": None}
    sl = time_blocks(start, end, blocks)
    # per variant per block: (sum r_net, count)
    M = {v: [[0.0, 0] for _ in sl] for v in names}
    for v in names:
        for t in variant_trades[v]:
            d = _d(t["signal_date"])
            for b, (a, z) in enumerate(sl):
                if a <= d <= z:
                    M[v][b][0] += t["r_net"]
                    M[v][b][1] += 1
                    break

    def perf(v, idx):
        s = sum(M[v][b][0] for b in idx)
        n = sum(M[v][b][1] for b in idx)
        return s / n if n else 0.0

    logits = []
    for ins in itertools.combinations(range(blocks), blocks // 2):
        oos = [b for b in range(blocks) if b not in ins]
        best = max(names, key=lambda v: (perf(v, ins), v == names[0]))
        perf_oos = {v: perf(v, oos) for v in names}
        # relative rank of the chosen variant out of sample, in (0, 1)
        below = sum(1 for v in names if perf_oos[v] < perf_oos[best])
        ties = sum(1 for v in names if perf_oos[v] == perf_oos[best])
        w = (below + (ties + 1) / 2.0) / (len(names) + 1)
        logits.append(math.log(w / (1 - w)))
    logits.sort()
    return {"pbo": round(sum(1 for x in logits if x <= 0) / len(logits), 4), "splits": len(logits),
            "median_logit": round(logits[len(logits) // 2], 4)}
