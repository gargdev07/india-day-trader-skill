"""Development-only equity and gold rotation experiment."""

import argparse
import datetime as dt
import json
from pathlib import Path

from .. import costs
from . import index_trend, portfolio

SYMBOLS = ("NIFTYBEES", "GOLDBEES")
SPLIT_DATE = dt.date(2019, 12, 19)
SPLIT_RATIOS = {"NIFTYBEES": 10, "GOLDBEES": 100}


def simulate(bars, *, passive=False, capital=100000.0):
    """Bars contain aligned ETF opens and closes, including 253 warm-up sessions."""
    if len(bars) < 254 or capital <= 0:
        raise ValueError("253 warm-up sessions and positive capital required")
    if any(a["date"] >= b["date"] for a, b in zip(bars, bars[1:])):
        raise ValueError("bars must be strictly ordered")
    cash, units, held, target = capital, 0, None, None
    peak, paused, daily_pause = capital, False, False
    first = next((i for i, b in enumerate(bars) if b["date"] >= index_trend.START), None)
    if first is None or first < 253:
        raise ValueError("insufficient warm-up")
    equity = [(bars[first]["date"] - dt.timedelta(days=1), capital)]
    fills, fees, month = [], 0.0, None
    for i in range(first, len(bars)):
        bar = bars[i]
        day = bar["date"]
        if any(min(bar["prices"][s]["open"], bar["prices"][s]["close"]) <= 0 for s in SYMBOLS):
            raise ValueError("invalid ETF price")
        current_month = (day.year, day.month)
        if month != current_month:
            if passive:
                target = SYMBOLS[0]
            else:
                scores = [(bars[i - 1]["prices"][s]["close"] / bars[i - 253]["prices"][s]["close"] - 1, s)
                          for s in SYMBOLS]
                score, winner = max(scores, key=lambda x: x[0])
                target = winner if score > 0 else None
            month = current_month
        side, symbol, qty, price = None, None, 0, 0
        if held and held != target:
            side, symbol, qty = "sell", held, units
            price = bar["prices"][held]["open"] * 0.9995
        elif held is None and target and not paused and not daily_pause:
            symbol = target
            price = bar["prices"][symbol]["open"] * 1.0005
            qty = int(min(cash, equity[-1][1] * 0.175) / price)
            while qty and qty * price + costs.order_costs("cash_delivery", day, "buy", qty * price).total > cash:
                qty -= 1
            if qty:
                side = "buy"
        if side:
            fee = costs.order_costs("cash_delivery", day, side, qty * price).total
            cash += (qty * price if side == "sell" else -qty * price) - fee
            held, units = (None, 0) if side == "sell" else (symbol, qty)
            fees += fee
            fills.append({"date": str(day), "side": side, "symbol": symbol, "units": qty,
                          "price": round(price, 4), "fee": round(fee, 4)})
        nav = cash + (units * bar["prices"][held]["close"] if held else 0)
        daily_pause = (equity[-1][1] - nav) / capital >= 0.02
        peak = max(peak, nav)
        paused = paused or (peak - nav) / capital >= 0.17
        equity.append((day, nav))
    return {"metrics": portfolio.metrics(equity, capital), "fills": fills, "fees": round(fees, 2),
            "held": held, "units": units, "entry_paused": paused}


def load_bars(root):
    import pyarrow.parquet as pq

    table = pq.read_table(Path(root) / "processed" / "cash_eq_adjusted.parquet",
                          columns=["date", "symbol", "open", "close", "adj_factor", "suspect_jump"],
                          filters=[("symbol", "in", list(SYMBOLS)), ("date", ">=", dt.date(2019, 1, 1)),
                                   ("date", "<=", index_trend.END)])
    by_day = {}
    for r in table.to_pylist():
        if r["adj_factor"] != 1 or (r["suspect_jump"] and r["date"] != SPLIT_DATE):
            raise ValueError("ETF adjustment or suspect price requires review")
        prices = by_day.setdefault(r["date"], {})
        if r["symbol"] in prices:
            raise ValueError("duplicate ETF bar")
        # NSE split notices establish the 2019 unit changes. They are used
        # only to express warm-up prices in the units known by the test start.
        divisor = SPLIT_RATIOS[r["symbol"]] if r["date"] < SPLIT_DATE else 1
        prices[r["symbol"]] = {"open": r["open"] / divisor, "close": r["close"] / divisor}
    if any(set(p) != set(SYMBOLS) for p in by_day.values()):
        raise ValueError("ETF sessions do not align")
    bars = [{"date": d, "prices": p} for d, p in sorted(by_day.items())]
    if not bars or bars[-1]["date"] < index_trend.END - dt.timedelta(days=7):
        raise ValueError("incomplete ETF coverage")
    return bars


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args(argv)
    bars = load_bars(args.root)
    result = {"window": [str(index_trend.START), str(index_trend.END)], "production_equivalent": False,
              "costs": "equity delivery proxy plus 5 bps adverse slippage per side",
              "rotation": simulate(bars), "passive": simulate(bars, passive=True)}
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for name in ("rotation", "passive"):
        print(name, result[name]["metrics"], "fees", result[name]["fees"])


if __name__ == "__main__":
    main()
