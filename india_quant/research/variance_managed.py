"""Exploratory, development-only variance-managed ETF allocation."""

import argparse
import datetime as dt
import json
import math
from pathlib import Path
from statistics import variance

from .. import costs
from . import portfolio

START, END = dt.date(2020, 7, 1), dt.date(2025, 10, 31)
LOOKBACK, TARGET_VOL, MAX_WEIGHT, SLIP_BPS = 21, 0.15, 0.175, 5


def weight(prior_closes):
    if len(prior_closes) != LOOKBACK + 1 or any(not math.isfinite(c) or c <= 0 for c in prior_closes):
        raise ValueError("21 completed returns are required")
    returns = [math.log(b / a) for a, b in zip(prior_closes, prior_closes[1:])]
    annual_variance = variance(returns) * 252
    return MAX_WEIGHT * min(1.0, TARGET_VOL ** 2 / annual_variance) if annual_variance else MAX_WEIGHT


def simulate(bars, *, passive=False, start=START, end=END, capital=100000.0, passive_weight=MAX_WEIGHT,
             slippage_bps=SLIP_BPS):
    if not math.isfinite(capital) or capital <= 0 or start > end or not 0 < passive_weight <= MAX_WEIGHT or not 0 <= slippage_bps < 10000:
        raise ValueError("invalid capital or window")
    if any(a["date"] >= b["date"] for a, b in zip(bars, bars[1:])):
        raise ValueError("bars must be strictly ordered")
    if any(not math.isfinite(b[k]) or b[k] <= 0 for b in bars for k in ("open", "close")):
        raise ValueError("invalid price")
    indices = [i for i, b in enumerate(bars) if start <= b["date"] <= end]
    if not indices or indices[0] < LOOKBACK + 1:
        raise ValueError("evaluation window and 22 prior closes are required")
    cash, qty, peak, paused, daily_pause = capital, 0, capital, False, False
    equity = [(bars[indices[0]]["date"] - dt.timedelta(days=1), capital)]
    fills, decisions, fees, turnover, month = [], [], 0.0, 0.0, None
    for i in indices:
        bar = bars[i]
        day, op, close = bar["date"], bar["open"], bar["close"]
        current_month = (day.year, day.month)
        if current_month != month and (not passive or month is None):
            w = passive_weight if passive else weight([b["close"] for b in bars[i - LOOKBACK - 1:i]])
            prior_nav, prior_close = equity[-1][1], bars[i - 1]["close"]
            desired = int(prior_nav * w / prior_close)
            if paused or daily_pause:
                desired = min(qty, desired)
            decisions.append({"date": str(day), "weight": w, "desired_units": desired})
            delta = desired - qty
            side = "buy" if delta > 0 else "sell"
            units = abs(delta)
            price = op * (1 + (slippage_bps if side == "buy" else -slippage_bps) / 10000)
            if side == "buy":
                while units and units * price + costs.order_costs("cash_delivery", day, side, units * price).total > cash:
                    units -= 1
            if units:
                value = units * price
                fee = costs.order_costs("cash_delivery", day, side, value).total
                cash += (value if side == "sell" else -value) - fee
                qty += units if side == "buy" else -units
                fees += fee
                turnover += value
                fills.append({"date": str(day), "side": side, "units": units, "price": price, "fee": fee})
        month = current_month
        nav = cash + qty * close
        daily_pause = (equity[-1][1] - nav) / equity[-1][1] >= 0.02
        peak = max(peak, nav)
        paused = paused or (peak - nav) / peak >= 0.17
        equity.append((day, nav))
    return {"metrics": portfolio.metrics(equity, capital), "fees": round(fees, 2),
            "turnover_inr": round(turnover, 2), "fills": fills, "decisions": decisions,
            "open_units": qty, "entry_paused": paused}


def passive_volatility_sensitivity(bars, target_pct):
    """Ex-post comparison only. The chosen weight is not available at entry."""
    if not math.isfinite(target_pct) or target_pct <= 0:
        raise ValueError("target volatility must be positive")
    lo, hi, best = 0.0, MAX_WEIGHT, None
    for _ in range(24):
        w = (lo + hi) / 2
        try:
            result = simulate(bars, passive=True, passive_weight=w)
        except ValueError:
            raise
        vol = result["metrics"]["volatility_pct"]
        if best is None or abs(vol - target_pct) < abs(best["volatility_pct"] - target_pct):
            best = {"initial_weight": w, "volatility_pct": vol, "metrics": result["metrics"],
                    "fees": result["fees"]}
        if vol < target_pct:
            lo = w
        else:
            hi = w
    return dict(best, matched=abs(best["volatility_pct"] - target_pct) <= 0.02,
                target_volatility_pct=target_pct, evidence="ex_post_diagnostic_only")


def load_bars(root):
    import pyarrow.parquet as pq
    import pyarrow.compute as pc

    rows = pq.read_table(Path(root) / "processed" / "cash_eq_adjusted.parquet",
                         columns=["date", "open", "close", "adj_factor", "suspect_jump"],
                         filters=[("symbol", "=", "NIFTYBEES"), ("date", ">=", START - dt.timedelta(days=60)),
                                  ("date", "<=", END)]).to_pylist()
    rows.sort(key=lambda r: r["date"])
    if not rows or any(r["adj_factor"] != 1 or r["suspect_jump"] for r in rows):
        raise ValueError("ETF adjustments or suspect prices require review")
    if rows[-1]["date"] < END - dt.timedelta(days=7):
        raise ValueError("incomplete ETF coverage")
    # Cross-check all ETF dates against the underlying cash dataset. This
    # catches missing ETF rows, but cannot detect a market-wide missing file.
    market = pq.read_table(Path(root) / "processed" / "cash_eq_adjusted.parquet",
                           columns=["date"], filters=[("date", ">=", rows[0]["date"]), ("date", "<=", END)])
    if set(pc.unique(market["date"]).to_pylist()) != {r["date"] for r in rows}:
        raise ValueError("ETF session coverage differs from cash-market coverage")
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--volatility-sensitivity", action="store_true",
                        help="also report an ex-post volatility-matched passive comparator")
    args = parser.parse_args(argv)
    bars = load_bars(args.root)
    result = {"evidence": "exploratory_development", "window": [str(START), str(END)],
              "production_equivalent": False, "slippage_bps": SLIP_BPS,
              "managed": simulate(bars), "passive": simulate(bars, passive=True)}
    if args.volatility_sensitivity:
        result["volatility_sensitivity"] = passive_volatility_sensitivity(bars, result["managed"]["metrics"]["volatility_pct"])
    if args.output.exists():
        parser.error("output already exists")
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for name in ("managed", "passive"):
        print(name, result[name]["metrics"], "fees", result[name]["fees"])
    if args.volatility_sensitivity:
        print("ex-post sensitivity", result["volatility_sensitivity"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
