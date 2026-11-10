"""The execution-liquidity policy (config/execution/liquidity.json), one implementation for the backtest and the paper bridge.

Strategy selection, risk sizing and execution feasibility stay separate: a strategy decides what to trade, risk sizing how
much it may lose, and this module how much the market could take. Nothing here reads a session that was not complete when
the decision was made.
"""

import math

from . import config

_POLICY = {}


def policy():
    if not _POLICY:
        _POLICY.update(config.load("execution/liquidity.json"))
    return dict(_POLICY)


def _median(xs):
    s = sorted(xs)
    n = len(s)
    if not n:
        return None
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def trailing(bars, last, lookback):
    """Median volume and median traded value of the `lookback` completed sessions ending at index `last` (inclusive).
    -> (median volume, median value, sessions used). Zero-volume sessions count as zero."""
    if last < 0:
        return 0.0, 0.0, 0
    window = bars[max(0, last - lookback + 1):last + 1]
    vols = [float(b.get("v") or 0) for b in window]
    vals = [float(b.get("v") or 0) * b["c"] for b in window]
    return _median(vols) or 0.0, _median(vals) or 0.0, len(window)


def stock_entry_cap(bars, decision, price, pol, lookback=None):
    """Most shares an entry decided at bars[decision] may order: participation x the smaller of the median volume and the
    median traded value / price, over completed sessions up to the decision session. -> (shares, detail)."""
    n = lookback or pol["lookback_sessions"]
    vol, val, used = trailing(bars, decision, n)
    p = pol["participation_pct"] / 100.0
    by_vol = math.floor(p * vol)
    by_val = math.floor(p * val / price) if price > 0 else 0
    cap = max(0, min(by_vol, by_val))
    return cap, {"median_volume": vol, "median_value": round(val, 2), "sessions": used, "cap_by_volume": by_vol, "cap_by_value": by_val}


def stock_exit_capacity(bars, order_index, pol, lookback=None):
    """Shares an exit order on bars[order_index] can fill there: participation x the median volume of the sessions completed
    before it. The order's own session is not known in advance, so it is never used."""
    vol, _, _ = trailing(bars, order_index - 1, lookback or pol["lookback_sessions"])
    return max(0, math.floor(pol["participation_pct"] / 100.0 * vol))


def option_leg_capacity(decision_contracts, pol):
    """Lots of one contract an order can take, from contracts traded in the decision session."""
    return max(0, math.floor(pol["participation_pct"] / 100.0 * (decision_contracts or 0)))
