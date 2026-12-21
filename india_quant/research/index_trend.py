"""Development-only index trend and matched passive ETF research."""

import argparse
import bisect
import datetime as dt
import json
from collections import deque
from pathlib import Path

from .. import costs
from ..data.store import RawStore
from . import data, portfolio, runner

START = dt.date(2020, 7, 1)
END = dt.date(2025, 10, 31)


def simulate(bars, index, *, trend, capital=100000.0, allocation=0.175, slippage_bps=5):
    """Trade using only index closes strictly before each ETF open."""
    if capital <= 0 or not 0 < allocation <= 1 or not 0 <= slippage_bps < 10000:
        raise ValueError("invalid simulation parameters")
    if not bars or any(a["date"] >= b["date"] for a, b in zip(bars, bars[1:])):
        raise ValueError("ETF bars must be nonempty and strictly ordered")
    index = sorted(index)
    dates = [d for d, _ in index]
    if len(set(dates)) != len(dates) or any(c <= 0 for _, c in index):
        raise ValueError("invalid index closes")
    cash, qty, peak = capital, 0, capital
    paused, daily_pause = False, False
    equity = [(bars[0]["date"] - dt.timedelta(days=1), capital)]
    fills, total_cost = [], 0.0
    slip = slippage_bps / 10000
    for bar in bars:
        day, op, close = bar["date"], bar["open"], bar["close"]
        if not op or not close or min(op, close) <= 0:
            raise ValueError("invalid ETF bar")
        i = bisect.bisect_left(dates, day)
        if trend and i < 200:
            raise ValueError("200 completed index sessions required")
        if trend and (day - dates[i - 1]).days > 7:
            raise ValueError("index signal is stale")
        want = not trend or index[i - 1][1] > sum(c for _, c in index[i - 200:i]) / 200
        side, units, price = None, 0, None
        if qty and not want:
            side, units, price = "sell", qty, op * (1 - slip)
        elif not qty and want and not paused and not daily_pause:
            price = op * (1 + slip)
            units = int(min(cash, equity[-1][1] * allocation) / price)
            while units and units * price + costs.order_costs("cash_delivery", day, "buy", units * price).total > cash:
                units -= 1
            if units:
                side = "buy"
        if side:
            fee = costs.order_costs("cash_delivery", day, side, units * price).total
            cash += (units * price if side == "sell" else -units * price) - fee
            qty += units if side == "buy" else -units
            total_cost += fee
            fills.append({"date": str(day), "side": side, "units": units, "price": round(price, 4),
                          "fee": round(fee, 4)})
        nav = cash + qty * close
        daily_pause = (equity[-1][1] - nav) / capital >= 0.02
        peak = max(peak, nav)
        paused = paused or (peak - nav) / capital >= 0.17
        equity.append((day, nav))
    return {"metrics": portfolio.metrics(equity, capital), "fills": fills, "fees": round(total_cost, 2),
            "turnover_units": sum(f["units"] for f in fills), "open_units": qty, "entry_paused": paused}


def load_inputs(root):
    import pyarrow.parquet as pq

    protocol, _ = runner.load_protocol()
    if END > data.periods(protocol)["development"][2]:
        raise ValueError("experiment exceeds development window")
    index, key = data.read_index(RawStore(root))
    index = [(r["d"], r["c"]) for r in index if r["d"] <= END]
    path = Path(root) / "processed" / "cash_eq_adjusted.parquet"
    rows = pq.read_table(path, columns=["date", "open", "close", "adj_factor", "suspect_jump"],
                         filters=[("symbol", "=", "NIFTYBEES"), ("date", ">=", START), ("date", "<=", END)]).to_pylist()
    rows.sort(key=lambda r: r["date"])
    if not rows or any(r["adj_factor"] != 1 or r["suspect_jump"] for r in rows):
        raise ValueError("ETF price adjustments or suspect bars require review")
    if rows[0]["date"] > START + dt.timedelta(days=7) or rows[-1]["date"] < END - dt.timedelta(days=7):
        raise ValueError("incomplete ETF coverage")
    return rows, index, key


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args(argv)
    bars, index, key = load_inputs(args.root)
    result = {"hypothesis": "prior Nifty 50 close above 200-session average",
              "window": [str(START), str(END)], "index_source": key,
              "costs": "equity delivery proxy plus 5 bps adverse slippage per side",
              "production_equivalent": False,
              "trend": simulate(bars, index, trend=True),
              "passive": simulate(bars, index, trend=False)}
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for name in ("trend", "passive"):
        print(name, result[name]["metrics"], "fees", result[name]["fees"])


if __name__ == "__main__":
    main()
