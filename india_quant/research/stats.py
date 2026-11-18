"""Trade statistics, the monthly block bootstrap and CSCV probability of backtest overfitting.

Standard library only. Every function takes the engine's trade dicts (r, r_net, net, costs,
signal_date, exit_date, symbol, ...) and is deterministic for a given seed.
"""

import datetime as _dt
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


def _months(a, b):
    """Every (year, month) from a to b inclusive."""
    y, m, out = a.year, a.month, []
    while (y, m) <= (b.year, b.month):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def _merged_days(spans):
    """Calendar days covered by inclusive (from, to) date spans, overlaps counted once."""
    total, end = 0, None
    for a, b in sorted(spans):
        if end is None or a > end:
            total += (b - a).days + 1
            end = b
        elif b > end:
            total += (b - end).days
            end = b
    return total


def tail_loss(rs, pct=5):
    """Mean of the worst pct % of the values (at least one), the expected shortfall. None without values."""
    if not rs:
        return None
    worst = sorted(rs)[:max(1, int(math.ceil(len(rs) * pct / 100.0)))]
    return sum(worst) / len(worst)


def performance(trades, start=None, end=None):
    """The directive's fuller metric list, from realised trades. Definitions, all net of costs:

    monthly        {YYYY-MM: trades, sum_r_net, net_inr}, by exit month, empty months included
    sharpe         mean / sd of monthly sum R x sqrt(12), no risk-free rate taken off (R is not capital)
    sortino        the same over the downside deviation below 0, taken over all months
    recovery       sum of net R / maximum drawdown in R, exit-date order
    tail loss      worst trade, mean of the worst 5 % of trades, and worst month, all in R
    turnover       round trips a year, and rupees traded a year (every order, rolls included) where the
                   engine records them; for cash, entry and exit value when it does not
    cost share     costs / gross profit of the winning trades, and costs / total gross P&L when that is positive
    exposure       share of calendar days with any position open; average open positions
    consecutive    longest run of losing trades, exit-date order

    start and end fix the period (dates); by default it runs from the first entry to the last exit. P&L counts
    when a trade closes, so Sharpe and Sortino miss swings inside a holding period and flatter long holds."""
    if not trades:
        return {"trades": 0}
    entries = [_d(t["entry_date"]) for t in trades]
    exits = [_d(t["exit_date"]) for t in trades]
    lo, hi = (_d(start) if start else min(entries)), (_d(end) if end else max(exits))
    lo, hi = min(lo, min(entries)), max(hi, max(exits))
    months = {k: {"trades": 0, "sum_r_net": 0.0, "net_inr": 0.0} for k in _months(lo, hi)}
    for t, x in zip(trades, exits):
        m = months[(x.year, x.month)]
        m["trades"] += 1
        m["sum_r_net"] += t["r_net"]
        m["net_inr"] += t["net"]
    series = [months[k]["sum_r_net"] for k in sorted(months)]
    avg = mean(series)
    sd = math.sqrt(sum((x - avg) ** 2 for x in series) / (len(series) - 1)) if len(series) > 1 else 0.0
    down = math.sqrt(sum(min(x, 0.0) ** 2 for x in series) / len(series))
    ordered = sorted(trades, key=lambda t: (_d(t["exit_date"]), t["symbol"]))
    eq = peak = dd = 0.0
    run = longest = 0
    for t in ordered:
        eq += t["r_net"]
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
        run = run + 1 if t["r_net"] <= 0 else 0
        longest = max(longest, run)
    rn = [t["r_net"] for t in trades]
    years = ((hi - lo).days + 1) / 365.25
    known = []
    for t in trades:
        v = t.get("turnover_inr")
        if v in (None, "") and t.get("segment") not in ("futures", "options"):
            v = (t["entry"] + t["exit"]) * t["shares"]    # cash prices are real; futures ones are back-adjusted
        known.append(None if v in (None, "") else float(v))
    win_gross = sum(t["gross"] for t in trades if t["gross"] > 0)
    tot_gross = sum(t["gross"] for t in trades)
    tot_cost = sum(t["costs"] for t in trades)
    period_days = (hi - lo).days + 1
    held = [(a, b) for a, b in zip(entries, exits)]
    return {
        "trades": len(trades),
        "period": [lo.isoformat(), hi.isoformat()],
        "sharpe": round(avg / sd * math.sqrt(12), 3) if sd > 0 else None,
        "sortino": round(avg / down * math.sqrt(12), 3) if down > 0 else None,
        "recovery_factor": round(eq / dd, 3) if dd > 0 else None,
        "worst_trade_r": round(min(rn), 4),
        "tail_loss_5pct_r": round(tail_loss(rn), 4),
        "worst_month_r": round(min(series), 3),
        "round_trips_per_year": round(len(trades) / years, 1),
        "turnover_inr_per_year": round(sum(known) / years, 0) if all(v is not None for v in known) else None,
        "cost_to_gross_profit": round(tot_cost / win_gross, 4) if win_gross > 0 else None,
        "cost_to_total_gross": round(tot_cost / tot_gross, 4) if tot_gross > 0 else None,
        "exposure": round(_merged_days(held) / period_days, 4),
        "avg_open_positions": round(sum((b - a).days + 1 for a, b in held) / period_days, 3),
        "max_consecutive_losses": longest,
        "positive_months": round(sum(1 for x in series if x > 0) / len(series), 4),
        "monthly": {"%04d-%02d" % k: {"trades": v["trades"], "sum_r_net": round(v["sum_r_net"], 3),
                                      "net_inr": round(v["net_inr"], 2)} for k, v in sorted(months.items())},
    }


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


def _month_shift(d, months):
    m = d.month - 1 + months
    return _dt.date(d.year + m // 12, m % 12 + 1, 1)


def pbo_distribution(variant_trades, start, end, blocks=(6, 8, 10, 12, 14), offsets=range(6), seeds=range(100), drop=0.10):
    """PBO over a fixed evaluation set (research/tester_validation/PREREGISTRATION_9_pbo_distribution.md): every block count,
    the period start moved 0 to 5 months, each year left out, and seeded subsamples each dropping `drop` of signal dates from
    every variant alike. -> {median, share_le_030, min, max, n}."""
    import random
    vals = [pbo_cscv(variant_trades, start, end, b)["pbo"] for b in blocks]
    for k in offsets:
        st = start if k == 0 else _month_shift(start, k)
        vals.append(pbo_cscv({v: [t for t in tr if _d(t["signal_date"]) >= st] for v, tr in variant_trades.items()}, st, end, 10)["pbo"])
    years = sorted({_d(t["signal_date"]).year for tr in variant_trades.values() for t in tr})
    for y in years:
        vals.append(pbo_cscv({v: [t for t in tr if _d(t["signal_date"]).year != y] for v, tr in variant_trades.items()}, start, end, 10)["pbo"])
    dates = sorted({_d(t["signal_date"]) for tr in variant_trades.values() for t in tr})
    for seed in seeds:
        gone = set(random.Random(seed).sample(dates, max(1, len(dates) // 10))) if dates else set()
        vals.append(pbo_cscv({v: [t for t in tr if _d(t["signal_date"]) not in gone] for v, tr in variant_trades.items()}, start, end, 10)["pbo"])
    vals = sorted(v for v in vals if v is not None)
    if not vals:
        return {"median": None, "share_le_030": None, "min": None, "max": None, "n": 0}
    return {"median": vals[len(vals) // 2], "share_le_030": round(sum(v <= 0.30 for v in vals) / len(vals), 3), "min": vals[0],
            "max": vals[-1], "n": len(vals)}


# ---------------------------------------------------------------- the deflated Sharpe ratio (fix plan B8)

EULER_GAMMA = 0.5772156649015329


def _moments(xs):
    n = len(xs)
    m = sum(xs) / n
    d = [x - m for x in xs]
    var = sum(v * v for v in d) / (n - 1)
    sd = math.sqrt(var)
    if sd == 0:
        return m, 0.0, 0.0, 3.0
    m2 = sum(v * v for v in d) / n
    skew = (sum(v ** 3 for v in d) / n) / m2 ** 1.5
    kurt = (sum(v ** 4 for v in d) / n) / m2 ** 2
    return m, sd, skew, kurt


def expected_max_sharpe(n_trials, sr_variance):
    """The Sharpe ratio the best of `n_trials` independent trials with no skill would show, given the variance of the
    trials' Sharpe ratios (Bailey and Lopez de Prado 2014, eq. for SR_0). Same units as the trials' Sharpe ratios."""
    from statistics import NormalDist
    if n_trials < 2 or sr_variance <= 0:
        return 0.0
    z = NormalDist().inv_cdf
    return math.sqrt(sr_variance) * ((1 - EULER_GAMMA) * z(1 - 1.0 / n_trials) +
                                     EULER_GAMMA * z(1 - 1.0 / (n_trials * math.e)))


def probabilistic_sharpe(sr, benchmark, n_obs, skew=0.0, kurt=3.0):
    """P(true Sharpe > benchmark) given an observed per-observation Sharpe `sr` over n_obs observations with these
    skewness and (non-excess) kurtosis (Bailey and Lopez de Prado 2012)."""
    from statistics import NormalDist
    if n_obs < 2:
        return None
    den = 1 - skew * sr + (kurt - 1) / 4.0 * sr * sr
    if den <= 0:
        return None
    return NormalDist().cdf((sr - benchmark) * math.sqrt(n_obs - 1) / math.sqrt(den))


def deflated_sharpe(returns, n_trials, sr_variance):
    """The deflated Sharpe ratio of one strategy's returns (per trade: its net R), against the best of `n_trials` trials
    with no skill (research/TRIALS.md counts them; `sr_variance` is the variance of the trials' per-trade Sharpe ratios).
    -> {sr, sr0, dsr, trades, skew, kurtosis}: dsr is the probability that the true Sharpe exceeds what the best of that
    many skill-less trials would show. Per-trade units throughout."""
    xs = [float(x) for x in returns if x is not None]
    if len(xs) < 3:
        return {"sr": None, "sr0": None, "dsr": None, "trades": len(xs), "skew": None, "kurtosis": None}
    m, sd, skew, kurt = _moments(xs)
    sr = m / sd if sd else 0.0
    sr0 = expected_max_sharpe(n_trials, sr_variance)
    p = probabilistic_sharpe(sr, sr0, len(xs), skew, kurt)
    return {"sr": round(sr, 5), "sr0": round(sr0, 5), "dsr": None if p is None else round(p, 5), "trades": len(xs),
            "skew": round(skew, 4), "kurtosis": round(kurt, 4)}


def monthly_r(trades, start, end):
    """A fixed-risk account's monthly result: net R summed by the month a trade closed, every month from `start` to `end`
    (a month with no trade counts as 0). The common frequency the deflated Sharpe compares trials on: per-trade Sharpe
    ratios of strategies trading 100 and 14,000 times are not comparable."""
    start, end = _d(start), _d(end)
    months = []
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        months.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    acc = dict.fromkeys(months, 0.0)
    for t in trades:
        d = _d(t.get("exit_date") or t["signal_date"])
        if (d.year, d.month) in acc and t.get("r_net") is not None:
            acc[(d.year, d.month)] += float(t["r_net"])
    return [acc[k] for k in months]
