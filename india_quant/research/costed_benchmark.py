"""Development-only, costed ETF and cash comparator using raw daily closes."""

import argparse
import datetime as dt
import json
import math
from pathlib import Path

from .. import costs
from . import portfolio


def buy_hold(rows, capital=100000.0, allocation=0.175, slippage_bps=5.0, schedule=None):
    """Buy at the first close and liquidate at the last. Rows contain date, close_raw, adj_factor.

    The allocation caps initial cash spent, including fees. Verified adjustment
    factors change the share count. Fractional entitlements require review.
    """
    if not (math.isfinite(capital) and capital > 0 and 0 < allocation <= 1
            and math.isfinite(slippage_bps) and 0 <= slippage_bps < 10000):
        raise ValueError("invalid capital, allocation or slippage")
    rows = list(rows)
    if len(rows) < 2:
        raise ValueError("at least two sessions are required")
    for i, (day, price, factor) in enumerate(rows):
        if not isinstance(day, dt.date) or not math.isfinite(price) or price <= 0 or not math.isfinite(factor) or factor <= 0:
            raise ValueError("invalid price or adjustment factor")
        if i and day <= rows[i - 1][0]:
            raise ValueError("sessions must be strictly increasing")
    first, price, factor = rows[0]
    buy_price = price * (1 + slippage_bps / 10000)
    budget = capital * allocation

    def debit(qty):
        value = qty * buy_price
        return value + costs.order_costs("cash_delivery", first, "buy", value, schedule).total

    low, high = 0, int(budget // buy_price)
    while low < high:
        mid = (low + high + 1) // 2
        if debit(mid) <= budget:
            low = mid
        else:
            high = mid - 1
    if not low:
        raise ValueError("allocation cannot afford one share and charges")
    qty = low
    buy_value = qty * buy_price
    buy_fee = costs.order_costs("cash_delivery", first, "buy", buy_value, schedule).total
    cash = capital - buy_value - buy_fee
    fees, equity = buy_fee, []
    for i, (day, price, next_factor) in enumerate(rows):
        if i:
            adjusted_qty = qty * next_factor / factor
            if not math.isclose(adjusted_qty, round(adjusted_qty), abs_tol=1e-7, rel_tol=0):
                raise ValueError("fractional share entitlement requires reconciliation on %s" % day)
            qty = round(adjusted_qty)
        factor = next_factor
        if i == len(rows) - 1:
            value = qty * price * (1 - slippage_bps / 10000)
            fee = costs.order_costs("cash_delivery", day, "sell", value, schedule).total
            fees += fee
            cash += value - fee
            equity.append((day, cash))
        else:
            equity.append((day, cash + qty * price))
    return {"metrics": portfolio.metrics(equity, capital), "fees": round(fees, 2),
            "allocation": allocation, "slippage_bps_each_side": slippage_bps,
            "schedule": schedule or costs.DEFAULT, "evidence": "development_diagnostic",
            "limitations": "Initial exposure cap only; volatility is not matched. Price-only, no dividends."}


def match_volatility(rows, target_pct, max_allocation=0.175, **kwargs):
    """Approximate an in-sample volatility match for diagnostic comparison only."""
    rows = list(rows)
    if not math.isfinite(target_pct) or target_pct <= 0:
        raise ValueError("target volatility must be positive")
    ceiling = buy_hold(rows, allocation=max_allocation, **kwargs)
    if ceiling["metrics"]["volatility_pct"] < target_pct:
        return dict(ceiling, matched=False, target_volatility_pct=target_pct)
    best = ceiling
    lo, hi = 0.0, max_allocation
    for _ in range(30):
        mid = (lo + hi) / 2
        try:
            candidate = buy_hold(rows, allocation=mid, **kwargs)
        except ValueError as exc:
            if "cannot afford one share" not in str(exc):
                raise
            lo = mid
            continue
        vol = candidate["metrics"]["volatility_pct"]
        if abs(vol - target_pct) < abs(best["metrics"]["volatility_pct"] - target_pct):
            best = candidate
        if vol < target_pct:
            lo = mid
        else:
            hi = mid
    return dict(best, matched=abs(best["metrics"]["volatility_pct"] - target_pct) <= 0.02,
                target_volatility_pct=target_pct,
                limitations="In-sample volatility match uses future outcomes; diagnostic only. Price-only, no dividends.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--start", type=dt.date.fromisoformat, required=True)
    parser.add_argument("--end", type=dt.date.fromisoformat, required=True)
    parser.add_argument("--allocation", type=float, default=0.175)
    parser.add_argument("--match-volatility", type=float, help="in-sample diagnostic volatility in percent")
    args = parser.parse_args(argv)
    from . import runner, data
    protocol, _ = runner.load_protocol()
    lo, _, hi = data.periods(protocol)["development"]
    if not lo <= args.start < args.end <= hi:
        parser.error("use only the development window")
    import pyarrow.parquet as pq
    table = pq.read_table(args.root / "processed" / "cash_eq_adjusted.parquet",
                          columns=["date", "close_raw", "adj_factor", "suspect_jump"],
                          filters=[("symbol", "=", "NIFTYBEES"), ("date", ">=", args.start),
                                   ("date", "<=", args.end)])
    records = sorted(table.to_pylist(), key=lambda r: r["date"])
    if not records or any(r["suspect_jump"] for r in records):
        parser.error("missing or suspect ETF prices")
    rows = [(r["date"], r["close_raw"], r["adj_factor"]) for r in records]
    result = (match_volatility(rows, args.match_volatility, max_allocation=args.allocation)
              if args.match_volatility is not None else buy_hold(rows, allocation=args.allocation))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
