"""One execution model for every strategy (ported from trader-backtest, same conservative rules).

Daily:     enter at the next bar's open (+ slippage); stop rounded DOWN onto NSE's tick grid; an open
           through the stop fills at the open; a bar touching stop and target is the stop; exit_fn true
           at a close sells at the next open; max_bars sells at that bar's close; a hard exit sells at
           that bar's open. A trade the data cannot finish is not counted.
Intraday:  enter at the signal bar's close (+ slippage), the live entry timer's price; same stop and
           target rules inside the session; out at the close of the flat-by bar.
Costs:     india_quant.costs, dated: a position closed the day it opened is cash_intraday, otherwise
           cash_delivery (with the DP charge).
Sizing:    whole shares = min(max loss / risk, budget x position cap / entry) - trader-budget's rule.
"""

import bisect
import dataclasses
import datetime as _dt
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal

from .. import costs
from .. import liquidity as L

# 2: monthly picks no longer depend on a bar existing on the next rebalance date; the last rebalance trades;
# a position the data cannot finish keeps its instrument busy (research/tester_validation/PREREGISTRATION_3_engine_repair.md)
# 3: an option leg outside the stored strike band is priced at intrinsic value at the planned exit, so the position closes
# 4: cash bars may include exit-only bars (BE / BZ days, "series" set): no position opens on one; a timed exit counts
#    sessions when bars carry "k", and one that fell due while nothing traded fills at the next real open
# 5: the execution-liquidity policy (config/execution/liquidity.json): entries capped by trailing volume and traded value,
#    exits filled up to trailing capacity with the rest carried to later opens; options thin legs fill late (india_quant.options.sim)
# 6: conditional portfolio exits use a later open, and validation uses only completed training outcomes.
ENGINE_VERSION = 6
OVERDUE = "time (first trade after a halt)"
TICK_BANDS = [(250, "0.01"), (1000, "0.05"), (5000, "0.10"), (10000, "0.50"), (20000, "1.00")]
DEFAULT_SIZING = {"budget": 100000.0, "max_loss_per_trade_inr": 1000.0, "max_position_pct": 75.0}


def tick_size(price):
    for top, tick in TICK_BANDS:
        if price < top:
            return Decimal(tick)
    return Decimal("5.00")


def to_tick(x, tick, rounding):
    return float((Decimal(repr(x)) / tick).quantize(Decimal(1), rounding=rounding) * tick)


def _date(b):
    v = b.get("d", b.get("t"))
    return v.date() if isinstance(v, _dt.datetime) else v


def _entry_bar(b):
    """A position opens only on a normal-series bar: BE / BZ are trade-for-trade (delivery only, no same-day exit)."""
    return b.get("series", "EQ") == "EQ"


def _held(bars, e, j):
    """Sessions from entry bar e to bar j inclusive: by session position when bars carry it, else by bars."""
    if "k" in bars[e] and "k" in bars[j]:
        return bars[j]["k"] - bars[e]["k"] + 1
    return j - e + 1


def opens(bars, i, plan, slip_bps=3.0):
    """True when a position from signal bar i can be opened at all. When this is true and run_daily gives None,
    the position opened and the data ended before it finished: it is still open."""
    e = i + 1
    if e >= len(bars) or plan.stop_distance is None or plan.stop_distance <= 0 or not _entry_bar(bars[e]):
        return False
    o0 = bars[e]["o"]
    return o0 * (1 + slip_bps / 1e4) - to_tick(o0 - plan.stop_distance, tick_size(o0), ROUND_FLOOR) > 0


def run_daily(bars, i, plan, slip_bps=3.0, force_close=False):
    """Simulate a position from signal bar i. -> trade dict, or None. With force_close a position the data
    cannot finish is closed at the last close (for a stock whose data stops: suspended or delisted)."""
    e = i + 1
    if e >= len(bars) or plan.stop_distance is None or plan.stop_distance <= 0 or not _entry_bar(bars[e]):
        return None
    slip = slip_bps / 1e4
    o0 = bars[e]["o"]
    entry = o0 * (1 + slip)
    tick = tick_size(o0)
    stop = to_tick(o0 - plan.stop_distance, tick, ROUND_FLOOR)
    risk = entry - stop
    if not plan.stop_active:
        # no stop (momentum v2): the position is never stopped out; 1 R is a nominal share of the entry price
        risk = entry * plan.nominal_risk_pct if plan.nominal_risk_pct else risk
        stop = -1.0                                  # below any price: the stop branches below never fire
    if risk <= 0:
        return None
    target = to_tick(o0 + plan.target_r * (o0 - stop), tick, ROUND_HALF_UP) if plan.target_r else None
    exit_px = why = xi = None
    j = e
    while j < len(bars):
        b = bars[j]
        o = b["o"] if j > e else entry
        if plan.hard_exit_index is not None and j == plan.hard_exit_index and j > e:
            exit_px, why, xi = b["o"], "rebalance", j
        elif o <= stop:
            exit_px, why, xi = b["o"], "stop (gap)", j
        elif plan.max_bars is not None and j > e and _held(bars, e, j - 1) < plan.max_bars < _held(bars, e, j):
            exit_px, why, xi = b["o"], OVERDUE, j      # it fell due while nothing traded: the first real price is this open
        elif b["l"] <= stop:
            exit_px, why, xi = stop, "stop", j
        elif target is not None and o >= target:
            exit_px, why, xi = b["o"], "target (gap)", j
        elif target is not None and b["h"] >= target:
            exit_px, why, xi = target, "target", j
        elif plan.exit_fn is not None and plan.exit_fn(j):
            if j + 1 >= len(bars):
                if not force_close:
                    return None
                exit_px, why, xi = b["c"], "data ended", j
                break
            exit_px, why, xi = bars[j + 1]["o"], "exit signal", j + 1
        elif plan.max_bars is not None and _held(bars, e, j) >= plan.max_bars:
            exit_px, why, xi = b["c"], "time", j
        if why:
            break
        j += 1
    if why is None:
        if not force_close or e >= len(bars):
            return None
        xi = len(bars) - 1
        exit_px, why = bars[xi]["c"], "data ended"
    exit_px *= (1 - slip)
    return {"entry_index": e, "exit_index": xi, "entry_date": _date(bars[e]), "exit_date": _date(bars[xi]),
            "entry": round(entry, 2), "stop": stop if plan.stop_active else None, "target": target, "risk": round(risk, 4),
            "exit": round(exit_px, 2), "exit_why": why, "r": round((exit_px - entry) / risk, 4)}


def size_and_cost(t, sizing=None, schedule=None, bars=None):
    """Shares, costs and net R for a simulated trade (in place). False if no whole share fits (t["skip_reason"] says why).
    With sizing["liquidity"] (the policy) and the bars, the entry is capped by trailing liquidity and the exit fills up to
    trailing capacity, the rest at later opens (engine 5)."""
    s = dict(DEFAULT_SIZING, **(sizing or {}))
    by_loss = int(s["max_loss_per_trade_inr"] // t["risk"]) if t["risk"] > 0 else 0
    by_cap = int(s["budget"] * s["max_position_pct"] / 100 // t["entry"])
    shares = max(0, min(by_loss, by_cap))
    pol = s.get("liquidity")
    if pol and bars is not None:
        cap, info = L.stock_entry_cap(bars, t["entry_index"] - 1, t["entry"], pol)
        t["sizing"] = dict(info, by_risk=by_loss, by_capital=by_cap, by_liquidity=cap,
                           binding="liquidity" if cap < shares else ("risk" if by_loss <= by_cap else "capital"))
        shares = max(0, min(shares, cap))
    if shares <= 0:
        t["skip_reason"] = ("below 1 share after the liquidity cap" if pol and bars is not None and t["sizing"]["by_liquidity"] < 1
                            else "below 1 share by risk or capital")
        return False
    if pol and bars is not None and _split_exit(t, bars, shares, pol):
        return _cost_split(t, shares, schedule)
    segment = "cash_intraday" if t["entry_date"] == t["exit_date"] else "cash_delivery"
    cost = costs.round_trip(segment, t["entry_date"], t["entry"] * shares, t["exit"] * shares, t["exit_date"],
                            schedule)[0]
    gross = (t["exit"] - t["entry"]) * shares
    t.update(shares=shares, segment=segment, gross=round(gross, 2), costs=round(cost, 2),
             net=round(gross - cost, 2), r_net=round((gross - cost) / (t["risk"] * shares), 4))
    return True


# ---------------------------------------------------------------- engines

def _split_exit(t, bars, shares, pol):
    """Fill the exit up to trailing capacity at its bar, the rest at following opens with residual slippage. -> True if split."""
    xi = t["exit_index"]
    cap = L.stock_exit_capacity(bars, xi, pol)
    if shares <= cap:
        return False
    slip = pol["stock"]["residual_slippage_bps"] / 1e4
    fills, left = [], shares
    if cap > 0:
        fills.append({"index": xi, "date": _date(bars[xi]), "qty": cap, "price": t["exit"], "how": t["exit_why"]})
        left -= cap
    k = xi + 1
    while left > 0 and k < len(bars):
        c = L.stock_exit_capacity(bars, k, pol)
        if c > 0:
            q = min(left, c)
            fills.append({"index": k, "date": _date(bars[k]), "qty": q, "price": round(bars[k]["o"] * (1 - slip), 2),
                          "how": "residual at the open"})
            left -= q
        k += 1
    if left > 0:                          # the data ends first: the rest at the last close, flagged
        last = len(bars) - 1
        fills.append({"index": last, "date": _date(bars[last]), "qty": left, "price": round(bars[last]["c"] * (1 - slip), 2),
                      "how": "residual at the last close (data ended)"})
    t["exit_fills"] = fills
    t["rule_exit_index"] = xi
    t["residual_sessions"] = fills[-1]["index"] - xi
    t["exit_index"], t["exit_date"] = fills[-1]["index"], fills[-1]["date"]
    t["exit"] = round(sum(f["qty"] * f["price"] for f in fills) / shares, 4)
    t["r"] = round((t["exit"] - t["entry"]) / t["risk"], 4)
    return True


def _cost_split(t, shares, schedule):
    """A split exit is a multi-day position whatever its first fill: delivery, one buy order and one sell order per fill."""
    segment = "cash_delivery"
    cost = costs.order_costs(segment, t["entry_date"], "buy", t["entry"] * shares, schedule).total
    for f in t["exit_fills"]:
        cost += costs.order_costs(segment, f["date"], "sell", f["price"] * f["qty"], schedule).total
    gross = sum((f["price"] - t["entry"]) * f["qty"] for f in t["exit_fills"])
    t.update(shares=shares, segment=segment, gross=round(gross, 2), costs=round(cost, 2),
             net=round(gross - cost, 2), r_net=round((gross - cost) / (t["risk"] * shares), 4))
    return True


def run_per_stock(strategy, charts, context=None, sizing=None, slip_bps=3.0, force_end=(), skipped=None):
    """Every signal of a per-stock daily strategy, one open trade per stock at a time. -> (trades, signals).
    force_end: symbols whose data stops early; their last open position is closed at the last close."""
    context = context or {}
    trades, signals = [], []
    for sym in sorted(charts):
        bars = charts[sym]
        f = strategy.prepare(bars, context)
        busy = -1
        for i in range(len(bars) - 1):
            if i < busy:
                continue
            sig = strategy.signal_at(i, bars, f, context)
            if sig is None:
                continue
            sig.instrument = sym
            plan = strategy.exit_plan(i, bars, f, context)
            t = run_daily(bars, i, plan, slip_bps, sym in force_end)
            if t is None:
                if opens(bars, i, plan, slip_bps):
                    break                     # still open when the data ends: no further entries on this stock
                continue
            if not size_and_cost(t, sizing, bars=bars):
                if skipped is not None:
                    skipped.append({"symbol": sym, "signal_date": _date(bars[i]), "reason": t.get("skip_reason")})
                continue
            t.update(symbol=sym, strategy=strategy.definition.key(), signal_date=_date(bars[i]),
                     reason=sig.reason)
            trades.append(t)
            signals.append(sig)
            busy = t["exit_index"] + 1
    return trades, signals


def run_cross_sectional(strategy, charts, calendar, context=None, sizing=None, slip_bps=3.0, force_end=(), skipped=None):
    """A rebalancing strategy: at each rebalance date strategy.select() picks signals; each position
    is held to the next rebalance or its stop. It is sold at the open of the first bar at or after that date, so a
    stock with no bar that day is sold when it next trades. A pick with no bar before the next rebalance lapses. The
    last rebalance has no next date: its positions run to their stop or the end of the data."""
    context = context or {}
    idx = {s: {_date(b): i for i, b in enumerate(bars)} for s, bars in charts.items()}
    days = {s: [_date(b) for b in bars] for s, bars in charts.items()}
    feats = {s: strategy.prepare(bars, context) for s, bars in charts.items()}
    dates = strategy.rebalance_dates(calendar)
    if getattr(strategy, "HOLD_WHILE_SELECTED", False):
        return _run_holding(strategy, charts, dates, idx, days, feats, context, sizing, slip_bps, force_end, skipped)
    trades, signals = [], []
    for k, d in enumerate(dates):
        snapshot = {s: (idx[s][d], charts[s], feats[s]) for s in charts if d in idx[s]}
        for sig in strategy.select(d, snapshot, context):
            s = sig.instrument
            i = idx[s][d]
            hard = None
            if k + 1 < len(dates):
                hard = bisect.bisect_left(days[s], dates[k + 1])
                if hard <= i + 1:
                    continue                  # no bar before the next rebalance: the order lapses
                if hard >= len(days[s]):
                    hard = None               # no bar at or after it: the position runs until the data ends
            plan = strategy.exit_plan(i, charts[s], feats[s], context)
            plan = dataclasses.replace(plan, hard_exit_index=hard)
            t = run_daily(charts[s], i, plan, slip_bps, s in force_end)
            if t is None:
                continue
            if not size_and_cost(t, sizing, bars=charts[s]):
                if skipped is not None:
                    skipped.append({"symbol": s, "signal_date": d, "reason": t.get("skip_reason")})
                continue
            t.update(symbol=s, strategy=strategy.definition.key(), signal_date=d, reason=sig.reason)
            trades.append(t)
            signals.append(sig)
    return trades, signals


def _run_holding(strategy, charts, dates, idx, days, feats, context, sizing, slip_bps, force_end, skipped):
    """Momentum v2 (fix plan B9): a name selected at rebalance k and still selected at k+1, k+2 ... is ONE trade, bought
    at the open after rebalance k and sold at the first tradable open strictly after the decision to remove it (or
    marked when the data ends)."""
    picks = []
    for d in dates:
        snapshot = {s: (idx[s][d], charts[s], feats[s]) for s in charts if d in idx[s]}
        picks.append({sig.instrument: sig for sig in strategy.select(d, snapshot, context)})
    trades, signals = [], []
    for k, chosen in enumerate(picks):
        for s, sig in sorted(chosen.items()):
            if k > 0 and s in picks[k - 1]:
                continue                              # already held: the trade that began earlier continues
            end = next((m for m in range(k + 1, len(dates)) if s not in picks[m]), None)
            d = dates[k]
            i = idx[s][d]
            hard = None
            if end is not None:
                hard = bisect.bisect_right(days[s], dates[end])
                if hard <= i + 1:
                    continue                          # no bar before it is sold: the order lapses
                if hard >= len(days[s]):
                    hard = None
            plan = dataclasses.replace(strategy.exit_plan(i, charts[s], feats[s], context), hard_exit_index=hard)
            # a name still held when the period's data ends is closed at the last close ("data ended"): momentum v2
            # holds for months, and dropping those trades would remove the longest-held names from every result
            t = run_daily(charts[s], i, plan, slip_bps, s in force_end or hard is None)
            if t is None:
                continue
            if not size_and_cost(t, sizing, bars=charts[s]):
                if skipped is not None:
                    skipped.append({"symbol": s, "signal_date": d, "reason": t.get("skip_reason")})
                continue
            t.update(symbol=s, strategy=strategy.definition.key(), signal_date=d, reason=sig.reason,
                     weight=(sig.features or {}).get("weight"), rebalances_held=(end if end is not None else len(dates)) - k)
            trades.append(t)
            signals.append(sig)
    return trades, signals


def run_intraday_strategy(strategy, sessions_by_symbol, context=None, sizing=None, slip_bps=3.0, protection=True,
                          unresolved=None):
    """sessions_by_symbol = {symbol: {date: [bar or None] * bars_per_session}}. One trade per symbol per day.

    Fix plan B3: ONE intraday simulator. The registry strategy's own session_signal is run exactly as the live shadow
    book runs it (india_quant.intraday.strategies.registry_decision, on completed candles only) and executed by the
    intraday harness's model (india_quant.intraday.research.trade_path): entry at the next bar's open, the protection
    band, slippage on every exit, one square-off time. The previous session's close is NSE's official close
    (close_raw), given as context["prev_close_by_symbol"] = {symbol: {date: close}}; without it a strategy that needs one
    (gap_and_go) does not trade. It is never the last 5-minute bar's close."""
    from ..intraday import research as IR
    from ..intraday import strategies as IS
    from .base import Signal
    context = context or {}
    prev = context.get("prev_close_by_symbol") or {}

    def rule(c, prior, p):
        return IS.registry_decision(strategy, c, prior, p.get("prev_close_by_date", {}).get(c["start"].date()))[0]

    trades, signals = [], []
    for sym in sorted(sessions_by_symbol):
        params = {"prev_close_by_date": prev.get(sym, {})}
        for d in sorted(sessions_by_symbol[sym]):
            day = IR.candles(d, sessions_by_symbol[sym][d])
            p = IR.trade_path(rule, params, day, slip_bps, protection=protection)
            if p is not None and p.get("unresolved"):
                if unresolved is None:
                    raise ValueError(f"Unresolved intraday trade: {sym} {d}: {p['skipped']}")
                unresolved.append(dict(p, symbol=sym, date=d))
            if p is None or "skipped" in p:
                continue
            t = {"entry_index": p["entry_index"], "exit_index": p["exit_index"], "entry": round(p["entry"], 2),
                 "stop": p["stop"], "target": p["target"], "risk": round(p["entry"] - p["stop"], 4),
                 "exit": round(p["exit"], 2), "exit_why": p["exit_reason"],
                 "r": round((p["exit"] - p["entry"]) / (p["entry"] - p["stop"]), 4)}
            t.update(entry_date=d, exit_date=d, symbol=sym, strategy=strategy.definition.key(), signal_date=d,
                     reason=p["decision"]["reason"], date=d.isoformat())
            if not size_and_cost(t, sizing):
                continue
            trades.append(t)
            dfn = strategy.definition
            k, dec = p["signal_index"], p["decision"]
            signals.append(Signal(dfn.id, dfn.version, sym, (d, k), dfn.direction, day[k]["c"],
                                  t["entry"] - t["stop"],
                                  round((dec["target"] - dec["entry_ref"]) / (dec["entry_ref"] - dec["stop"]), 4),
                                  dec["reason"], {}))
    return trades, signals
