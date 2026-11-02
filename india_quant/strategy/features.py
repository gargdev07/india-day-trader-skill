"""Causal feature series. Standard library only.

Every function takes plain lists (oldest first) and returns a list of the same
length, where value i uses ONLY inputs 0..i (None until enough history). That
is the no-look-ahead contract; tests/test_strategy.py checks it for every
function by recomputing on truncated inputs.

Bars are dicts with keys o, h, l, c, v (and d or t for the time).
"""

import math


def sma(x, n):
    out, run = [None] * len(x), 0.0
    for i, v in enumerate(x):
        run += v
        if i >= n:
            run -= x[i - n]
        if i >= n - 1:
            out[i] = run / n
    return out


def ema(x, n):
    """Exponential average seeded with the SMA of the first n values."""
    out = [None] * len(x)
    if len(x) < n:
        return out
    k = 2.0 / (n + 1)
    e = sum(x[:n]) / n
    out[n - 1] = e
    for i in range(n, len(x)):
        e = x[i] * k + e * (1 - k)
        out[i] = e
    return out


def rsi(closes, n=14):
    """Wilder's RSI (identical to trader-scanner's rsi() at each point)."""
    out = [None] * len(closes)
    if len(closes) <= n:
        return out
    g = [max(0.0, closes[i] - closes[i - 1]) for i in range(1, len(closes))]
    lo = [max(0.0, closes[i - 1] - closes[i]) for i in range(1, len(closes))]
    ag, al = sum(g[:n]) / n, sum(lo[:n]) / n
    out[n] = 100 - 100 / (1 + ag / al) if al else 100.0
    for i in range(n, len(g)):
        ag = (ag * (n - 1) + g[i]) / n
        al = (al * (n - 1) + lo[i]) / n
        out[i + 1] = 100 - 100 / (1 + ag / al) if al else 100.0
    return out


def true_range(bars):
    return [None] + [max(bars[j]["h"] - bars[j]["l"], abs(bars[j]["h"] - bars[j - 1]["c"]),
                         abs(bars[j]["l"] - bars[j - 1]["c"])) for j in range(1, len(bars))]


def atr(bars, n=14):
    """Simple average of the last n true ranges (the backtester's ATR)."""
    tr = true_range(bars)
    out = [None] * len(bars)
    for i in range(n, len(bars)):
        out[i] = sum(tr[i - n + 1:i + 1]) / n
    return out


def highest(x, n, include_current=True):
    """Max of the last n values ending at i (or ending at i-1 when include_current is False)."""
    out = [None] * len(x)
    for i in range(len(x)):
        hi = i + 1 if include_current else i
        lo = hi - n
        if lo >= 0:
            out[i] = max(x[lo:hi])
    return out


def lowest(x, n, include_current=True):
    out = [None] * len(x)
    for i in range(len(x)):
        hi = i + 1 if include_current else i
        lo = hi - n
        if lo >= 0:
            out[i] = min(x[lo:hi])
    return out


def macd(closes, fast=12, slow=26, signal=9):
    """-> (macd line, signal line, histogram)."""
    ef, es = ema(closes, fast), ema(closes, slow)
    line = [None if a is None or b is None else a - b for a, b in zip(ef, es)]
    first = next((i for i, v in enumerate(line) if v is not None), None)
    sig = [None] * len(closes)
    if first is not None:
        tail = ema(line[first:], signal)
        sig[first:] = tail
    hist = [None if a is None or b is None else a - b for a, b in zip(line, sig)]
    return line, sig, hist


def bollinger(closes, n=20, k=2.0):
    """-> (middle, upper, lower) with the population standard deviation."""
    mid = sma(closes, n)
    up, dn = [None] * len(closes), [None] * len(closes)
    for i in range(n - 1, len(closes)):
        w = closes[i - n + 1:i + 1]
        sd = math.sqrt(sum((v - mid[i]) ** 2 for v in w) / n)
        up[i], dn[i] = mid[i] + k * sd, mid[i] - k * sd
    return mid, up, dn


def adx(bars, n=14):
    """Wilder's ADX. -> (adx, +DI, -DI)."""
    L = len(bars)
    pdm, mdm = [0.0] * L, [0.0] * L
    for i in range(1, L):
        up, dn = bars[i]["h"] - bars[i - 1]["h"], bars[i - 1]["l"] - bars[i]["l"]
        pdm[i] = up if up > dn and up > 0 else 0.0
        mdm[i] = dn if dn > up and dn > 0 else 0.0
    tr = true_range(bars)
    adx_, pdi, mdi = [None] * L, [None] * L, [None] * L
    if L <= 2 * n:
        return adx_, pdi, mdi
    atr_, p, m = sum(tr[1:n + 1]), sum(pdm[1:n + 1]), sum(mdm[1:n + 1])
    dx = []
    for i in range(n, L):
        if i > n:
            atr_ = atr_ - atr_ / n + tr[i]
            p = p - p / n + pdm[i]
            m = m - m / n + mdm[i]
        pdi[i] = 100 * p / atr_ if atr_ else 0.0
        mdi[i] = 100 * m / atr_ if atr_ else 0.0
        s = pdi[i] + mdi[i]
        dx.append(100 * abs(pdi[i] - mdi[i]) / s if s else 0.0)
        if len(dx) == n:
            adx_[i] = sum(dx) / n
        elif len(dx) > n:
            adx_[i] = (adx_[i - 1] * (n - 1) + dx[-1]) / n
    return adx_, pdi, mdi


def supertrend(bars, n=10, mult=3.0):
    """-> (line, direction +1 up / -1 down), from the ATR above."""
    a = atr(bars, n)
    L = len(bars)
    line, dirn = [None] * L, [None] * L
    fu = fl = None
    for i in range(L):
        if a[i] is None:
            continue
        mid = (bars[i]["h"] + bars[i]["l"]) / 2
        bu, bl = mid + mult * a[i], mid - mult * a[i]
        if fu is None:
            fu, fl, d = bu, bl, 1
        else:
            pc = bars[i - 1]["c"]
            fu = bu if bu < fu or pc > fu else fu
            fl = bl if bl > fl or pc < fl else fl
            d = dirn[i - 1]
            if d == -1 and bars[i]["c"] > fu:
                d = 1
            elif d == 1 and bars[i]["c"] < fl:
                d = -1
        dirn[i] = d
        line[i] = fl if d == 1 else fu
    return line, dirn


def donchian(bars, n=20):
    """-> (upper, lower) of the n bars BEFORE i: a breakout compares today with the past channel."""
    return highest([b["h"] for b in bars], n, False), lowest([b["l"] for b in bars], n, False)


def relative_volume(bars, n=20):
    """Volume / average volume of the n bars before i."""
    v = [b.get("v") or 0 for b in bars]
    base = sma(v, n)
    return [None if i == 0 or base[i - 1] in (None, 0) else v[i] / base[i - 1] for i in range(len(v))]


def gap_pct(bars):
    """Open versus the previous close, in percent."""
    return [None] + [(bars[i]["o"] / bars[i - 1]["c"] - 1) * 100 if bars[i - 1]["c"] else None
                     for i in range(1, len(bars))]


def realized_vol(closes, n=20, periods_per_year=248):
    """Annualised standard deviation of log returns over the last n returns."""
    r = [None] + [math.log(closes[i] / closes[i - 1]) if closes[i - 1] > 0 and closes[i] > 0 else None
                  for i in range(1, len(closes))]
    out = [None] * len(closes)
    for i in range(n, len(closes)):
        w = r[i - n + 1:i + 1]
        if None in w:
            continue
        m = sum(w) / n
        out[i] = math.sqrt(sum((x - m) ** 2 for x in w) / (n - 1)) * math.sqrt(periods_per_year)
    return out


def session_vwap(bars, day_of):
    """Volume-weighted average price from each session's first bar to bar i (typical price)."""
    out, pv, vv, day = [None] * len(bars), 0.0, 0.0, None
    for i, b in enumerate(bars):
        if day_of(b) != day:
            day, pv, vv = day_of(b), 0.0, 0.0
        tp = (b["h"] + b["l"] + b["c"]) / 3
        pv += tp * (b.get("v") or 0)
        vv += b.get("v") or 0
        out[i] = pv / vv if vv else None
    return out


def trailing_return(closes, start_lag, end_lag=0):
    """closes[i - end_lag] / closes[i - start_lag] - 1 (e.g. 252, 21 for 12-1 momentum)."""
    out = [None] * len(closes)
    for i in range(start_lag, len(closes)):
        a, b = closes[i - start_lag], closes[i - end_lag]
        out[i] = b / a - 1 if a else None
    return out


def narrowest_range(bars, n=7):
    """True when bar i's high-low range is the smallest of the last n bars (NR7)."""
    rng = [b["h"] - b["l"] for b in bars]
    return [None if i < n - 1 else rng[i] <= min(rng[i - n + 1:i + 1]) for i in range(len(bars))]
