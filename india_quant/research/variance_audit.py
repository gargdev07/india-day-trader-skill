"""Reconcile development fills and stress execution costs without opening a holdout."""

import argparse
import datetime as dt
import json
import math
from pathlib import Path
from statistics import variance

from .. import costs
from . import variance_managed as model


def reconcile(bars, result, slippage_bps=5, capital=100000.0, *, passive=False, passive_weight=model.MAX_WEIGHT):
    """Replay every session and require the exact decisions and executed sizes."""
    from . import portfolio
    first = dt.date.fromisoformat(result["metrics"]["start"]) + dt.timedelta(days=1)
    end = dt.date.fromisoformat(result["metrics"]["end"])
    if any(a["date"] >= b["date"] for a, b in zip(bars, bars[1:])):
        raise ValueError("unordered bars")
    cash, shares, fees, turnover, peak = capital, 0, 0.0, 0.0, capital
    paused, daily_pause, month = False, False, None
    equity = [(first - dt.timedelta(days=1), capital)]
    decisions, fills = iter(result["decisions"]), iter(result["fills"])
    count = 0
    for i, bar in enumerate(bars):
        day = bar["date"]
        if not first <= day <= end:
            continue
        current_month = (day.year, day.month)
        if current_month != month and (not passive or month is None):
            closes = [b["close"] for b in bars[i - 22:i]]
            if len(closes) != 22:
                raise ValueError("insufficient prior closes")
            returns = [math.log(closes[j] / closes[j-1]) for j in range(1, len(closes))]
            v = variance(returns) * 252
            expected = passive_weight if passive else (0.175 * min(1, 0.15 ** 2 / v) if v else 0.175)
            desired = int(equity[-1][1] * expected / closes[-1])
            if paused or daily_pause:
                desired = min(shares, desired)
            decision = next(decisions, None)
            if decision is None or decision["date"] != day.isoformat() or not math.isclose(decision["weight"], expected, abs_tol=1e-12) or decision["desired_units"] != desired:
                raise ValueError("missing or incorrect prior-close decision")
            side = "buy" if desired > shares else "sell"
            units = abs(desired - shares)
            price = bar["open"] * (1 + (1 if side == "buy" else -1) * slippage_bps / 10000)
            if side == "buy":
                lo, hi = 0, units
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    value = mid * price
                    if value + costs.order_costs("cash_delivery", day, side, value).total <= cash:
                        lo = mid
                    else:
                        hi = mid - 1
                units = lo
            if units:
                fill = next(fills, None)
                if fill is None or fill["date"] != day.isoformat() or fill["side"] != side or type(fill["units"]) is not int or fill["units"] != units:
                    raise ValueError("missing or incorrect fill size")
                if not math.isclose(fill["price"], price, rel_tol=1e-10):
                    raise ValueError("fill price mismatch")
                value = units * price
                fee = costs.order_costs("cash_delivery", day, side, value).total
                if not math.isclose(fill["fee"], fee, abs_tol=1e-7):
                    raise ValueError("fee mismatch")
                cash += (-value if side == "buy" else value) - fee
                shares += units if side == "buy" else -units
                fees += fee
                turnover += value
                count += 1
                if cash < -1e-7 or shares < 0:
                    raise ValueError("negative cash or inventory")
        month = current_month
        nav = cash + shares * bar["close"]
        daily_pause = (equity[-1][1] - nav) / equity[-1][1] >= 0.02
        peak = max(peak, nav)
        paused = paused or (peak - nav) / peak >= 0.17
        equity.append((day, nav))
    if next(decisions, None) is not None or next(fills, None) is not None:
        raise ValueError("unexpected extra decisions or fills")
    if (portfolio.metrics(equity, capital) != result["metrics"] or shares != result["open_units"]
            or round(fees, 2) != result["fees"] or round(turnover, 2) != result["turnover_inr"]
            or paused != result["entry_paused"]):
        raise ValueError("closing account or daily metrics do not reconcile")
    return {"final": round(equity[-1][1], 2), "fees": round(fees, 2), "units": shares, "fills": count}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error("output already exists")
    bars = model.load_bars(args.root)
    report = {"evidence": "development_only", "scenarios": {}}
    for bps in (5, 10, 20):
        managed = model.simulate(bars, slippage_bps=bps)
        passive = model.simulate(bars, passive=True, slippage_bps=bps)
        report["scenarios"][str(bps)] = {
            "managed_audit": reconcile(bars, managed, bps),
            "passive_audit": reconcile(bars, passive, bps, passive=True),
            "managed_metrics": managed["metrics"], "passive_metrics": passive["metrics"],
            "managed_fees": managed["fees"], "passive_fees": passive["fees"]}
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
