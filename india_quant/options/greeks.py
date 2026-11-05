"""Black-76 prices, Greeks and implied volatility, with no rate term (a forward and a margined option)."""

import math


def _n(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def _cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def price(kind, f, k, t, vol):
    if t <= 0 or vol <= 0:
        return max(f - k, 0.0) if kind == "CE" else max(k - f, 0.0)
    s = vol * math.sqrt(t)
    d1 = (math.log(f / k) + 0.5 * s * s) / s
    d2 = d1 - s
    return f * _cdf(d1) - k * _cdf(d2) if kind == "CE" else k * _cdf(-d2) - f * _cdf(-d1)


def implied_vol(kind, f, k, t, value):
    """By bisection; None when the value is outside what any volatility can give."""
    if t <= 0 or value <= 0 or f <= 0:
        return None
    lo, hi = 1e-4, 5.0
    if value < price(kind, f, k, t, lo) or value > price(kind, f, k, t, hi):
        return None
    for _ in range(80):
        mid = (lo + hi) / 2
        if price(kind, f, k, t, mid) < value:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def greeks(kind, f, k, t, vol):
    """{delta, gamma, vega (per 1 vol point), theta (per calendar day)}."""
    s = vol * math.sqrt(t)
    d1 = (math.log(f / k) + 0.5 * s * s) / s
    delta = _cdf(d1) if kind == "CE" else _cdf(d1) - 1
    return {"delta": delta, "gamma": _n(d1) / (f * s), "vega": f * _n(d1) * math.sqrt(t) / 100.0,
            "theta": -f * _n(d1) * vol / (2 * math.sqrt(t)) / 365.0}
