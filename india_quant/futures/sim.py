"""The futures execution model: long or short, one lot, on a continuous back-adjusted series.

Same conservative rules as the cash engine (strategy/sim.py), mirrored for shorts:
  entry at the next bar's open (+/- slippage against you); stop rounded onto the 0.05 tick away
  from the entry; an open through the stop fills at the open; a bar touching stop and target is
  the stop; exit_fn true at a close exits at the next open; max_bars exits at that bar's close.
Rolls: a position held over a roll day's close pays two more orders (close the old contract,
open the new) at the real contract prices, each with slippage. P&L in points comes from the
adjusted series, which equals the real P&L of rolling at the close.
Costs: india_quant.costs "futures", dated, per order (brokerage, STT on the sell side, exchange,
SEBI, stamp on the buy side, GST).
Lot: NSE's lot where the file has one (UDiFF, from 2024-07-05); before that the lot is assumed
to make a contract worth Rs 5 lakh (SEBI's minimum contract value then). Only brokerage, capped
at Rs 20 an order, depends on it: a smaller contract makes it a larger share, so the assumption
errs towards higher costs.
"""

import math
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal

from .. import costs

TICK = Decimal("0.05")
MIN_CONTRACT_VALUE = 500000.0


def _tick(x, rounding):
    return float((Decimal(repr(x)) / TICK).quantize(Decimal(1), rounding=rounding) * TICK)


def lot_of(bar):
    if bar.get("lot"):
        return bar["lot"], "nse"
    return max(1, math.ceil(MIN_CONTRACT_VALUE / bar["raw_c"])), "assumed_5_lakh"


def run_trade(bars, i, direction, plan, slip_bps=2.0):
    """Simulate a position from signal bar i. direction +1 long, -1 short. -> trade dict or None."""
    s = 1 if direction > 0 else -1
    e = i + 1
    if e >= len(bars) or not plan.stop_distance or plan.stop_distance <= 0:
        return None
    slip = slip_bps / 1e4
    o0 = bars[e]["o"]
    entry = o0 * (1 + s * slip)
    stop = _tick(o0 - s * plan.stop_distance, ROUND_FLOOR if s > 0 else ROUND_CEILING)
    risk = (entry - stop) * s
    if risk <= 0:
        return None
    target = (_tick(o0 + s * plan.target_r * abs(o0 - stop), ROUND_CEILING if s > 0 else ROUND_FLOOR)
              if plan.target_r else None)
    exit_px = why = xi = None
    j = e
    while j < len(bars):
        b = bars[j]
        o = b["o"] if j > e else entry
        hit_stop_open = o <= stop if s > 0 else o >= stop
        hit_stop = b["l"] <= stop if s > 0 else b["h"] >= stop
        hit_tgt_open = target is not None and (o >= target if s > 0 else o <= target)
        hit_tgt = target is not None and (b["h"] >= target if s > 0 else b["l"] <= target)
        if plan.hard_exit_index is not None and j == plan.hard_exit_index and j > e:
            exit_px, why, xi = b["o"], "rebalance", j
        elif hit_stop_open:
            exit_px, why, xi = b["o"], "stop (gap)", j
        elif hit_stop:
            exit_px, why, xi = stop, "stop", j
        elif hit_tgt_open:
            exit_px, why, xi = b["o"], "target (gap)", j
        elif hit_tgt:
            exit_px, why, xi = target, "target", j
        elif plan.exit_fn is not None and plan.exit_fn(j):
            if j + 1 >= len(bars):
                return None
            exit_px, why, xi = bars[j + 1]["o"], "exit signal", j + 1
        elif plan.max_bars is not None and j - e + 1 >= plan.max_bars:
            exit_px, why, xi = b["c"], "time", j
        if why:
            break
        j += 1
    if why is None:
        return None
    exit_px *= (1 - s * slip)
    rolls = [k for k in range(e, xi) if bars[k]["roll"]]
    roll_slip = sum((bars[k]["raw_c"] + bars[k]["next_raw_c"]) * slip for k in rolls)
    points = s * (exit_px - entry) - roll_slip
    return {"entry_index": e, "exit_index": xi, "entry_date": bars[e]["d"], "exit_date": bars[xi]["d"],
            "direction": "long" if s > 0 else "short", "entry": round(entry, 2), "stop": stop, "target": target,
            "risk": round(risk, 4), "exit": round(exit_px, 2), "exit_why": why, "rolls": len(rolls),
            "roll_indices": rolls, "r": round(points / risk, 4), "points": round(points, 4)}


def _opens(bars, i, s, plan, slip_bps):
    """True when a position from signal bar i can be opened at all: None from run_trade then means still open."""
    e = i + 1
    if e >= len(bars) or not plan.stop_distance or plan.stop_distance <= 0:
        return False
    o0 = bars[e]["o"]
    stop = _tick(o0 - s * plan.stop_distance, ROUND_FLOOR if s > 0 else ROUND_CEILING)
    return (o0 * (1 + s * slip_bps / 1e4) - stop) * s > 0


def cost_trade(t, bars, schedule="zerodha_nse"):
    """Lot, rupee costs and net R for a simulated futures trade (in place)."""
    s = 1 if t["direction"] == "long" else -1
    lot, src = lot_of(bars[t["entry_index"]])
    e_bar, x_bar = bars[t["entry_index"]], bars[t["exit_index"]]
    # entry and exit at real prices: the adjusted price minus the bar's adjustment
    e_real = t["entry"] - (e_bar["c"] - e_bar["raw_c"])
    x_real = t["exit"] - (x_bar["c"] - x_bar["raw_c"])
    side_in, side_out = ("buy", "sell") if s > 0 else ("sell", "buy")
    c = costs.order_costs("futures", t["entry_date"], side_in, e_real * lot, schedule).total
    c += costs.order_costs("futures", t["exit_date"], side_out, x_real * lot, schedule).total
    traded = e_real + x_real
    for k in t["roll_indices"]:
        b = bars[k]
        c += costs.order_costs("futures", b["d"], side_out, b["raw_c"] * lot, schedule).total
        c += costs.order_costs("futures", b["d"], side_in, b["next_raw_c"] * lot, schedule).total
        traded += b["raw_c"] + b["next_raw_c"]
    gross = t["points"] * lot
    t.update(shares=lot, lot_source=src, segment="futures", gross=round(gross, 2), costs=round(c, 2),
             net=round(gross - c, 2), r_net=round((gross - c) / (t["risk"] * lot), 4),
             turnover_inr=round(traded * lot, 2))
    return t


def run_futures(strategy, series, context=None, slip_bps=2.0, schedule="zerodha_nse"):
    """Every signal of a futures strategy on each instrument, one position at a time. A new position
    may open at the same open where the previous one closed (a reversal or a monthly re-entry).
    -> (trades, signals)."""
    context = context or {}
    trades, signals = [], []
    for sym in sorted(series):
        bars = series[sym]
        f = strategy.prepare(bars, context)
        free_from = 0                       # first signal bar allowed
        for i in range(len(bars) - 1):
            if i < free_from:
                continue
            sig = strategy.signal_at(i, bars, f, context)
            if sig is None:
                continue
            sig.instrument = sym
            s = 1 if sig.direction == "long" else -1
            plan = strategy.exit_plan(i, bars, f, context, s)
            t = run_trade(bars, i, s, plan, slip_bps)
            if t is None:
                if _opens(bars, i, s, plan, slip_bps):
                    break                     # still open when the data ends: no further entries on this instrument
                continue
            cost_trade(t, bars, schedule)
            t.update(symbol=sym, strategy=strategy.definition.key(), signal_date=bars[i]["d"], reason=sig.reason)
            trades.append(t)
            signals.append(sig)
            at_open = t["exit_why"] in ("exit signal", "stop (gap)", "target (gap)", "rebalance")
            free_from = t["exit_index"] - 1 if at_open else t["exit_index"]
    return trades, signals
