"""The options execution model: defined-risk structures on real contracts, end-of-day data.

Entry:  at the next session's open, every leg. A leg with no trade or no open that session means
        no trade. Liquidity is judged on the signal day (the entry day's volume is not known yet).
Slippage (no bid/ask history exists): max(slip_bps of the premium, 0.10 point) against you per
        leg, per fill; a sale never fills under 0.05.
Exits:  a rule checked at the close exits at the next open; the planned exit is at the close of
        the session with `exit_left` or fewer weekdays to expiry, so nothing is held to exercise.
        A rule cannot be checked on a session where a leg did not trade (no mark).
Stale:  a leg that did not trade at the exit is priced from the session's close and settlement
        price, whichever is worse for the position, and counted in stale_legs. A leg with no row at all has
        moved outside the stored strike band (20 % from the future): it is priced at intrinsic value from
        the latest forward, also worse-case on the fill, and counted too.
Risk:   the structure's largest possible loss at expiry, computed from its legs: R. A structure
        whose loss has no limit (a naked short) is refused.
Costs:  india_quant.costs "options", dated, per order on the premium, every leg both ways.
Lot:    NSE's where the file has one (from 2024-07-05), else a lot worth Rs 5 lakh of the forward
        (SEBI's minimum then): a smaller lot makes the flat Rs 20 brokerage a larger share.
"""

import math
from dataclasses import dataclass
from typing import Any, List, Optional

from .. import costs
from .chain import weekdays_after

MIN_SLIP = 0.10
MIN_FILL = 0.05
MIN_CONTRACT_VALUE = 500000.0


UNFINISHED = "unfinished"       # run_structure: the position opened, and the data ended before it finished


class StructureError(ValueError):
    pass


@dataclass(frozen=True)
class Leg:
    strike: float
    kind: str        # CE or PE
    qty: int         # +1 long, -1 short


@dataclass
class Structure:
    label: str
    expiry: Any
    legs: List[Leg]
    forward: float
    exit_left: int
    reason: str = ""
    profit_take: Optional[float] = None    # exit once profit >= this x the credit (credit structures)
    stop_mult: Optional[float] = None      # exit once loss >= this x the credit (credit structures)


def payoff(legs, s):
    return sum(l.qty * (max(s - l.strike, 0.0) if l.kind == "CE" else max(l.strike - s, 0.0)) for l in legs)


def max_loss(legs, entry_value):
    """Largest loss at expiry, in points, for a position opened at entry_value (debit > 0, credit < 0)."""
    if sum(l.qty for l in legs if l.kind == "CE") < 0:
        raise StructureError("unlimited loss: more calls sold than bought")
    points = [0.0] + sorted({l.strike for l in legs}) + [max(l.strike for l in legs) * 10]
    return -min(payoff(legs, x) - entry_value for x in points)


def slipped(price, side, slip_bps):
    """side +1 buying, -1 selling: always against you."""
    s = max(price * slip_bps / 1e4, MIN_SLIP)
    return price + s if side > 0 else max(price - s, MIN_FILL)


def lot_of(quote_lot, forward):
    if quote_lot:
        return quote_lot, "nse"
    return max(1, math.ceil(MIN_CONTRACT_VALUE / forward)), "assumed_5_lakh"


def run_structure(chain, sym, sessions, i, st, slip_bps=100.0, schedule="zerodha_nse"):
    """Simulate structure st signalled at sessions[i]. -> trade dict, None when it cannot be entered, or UNFINISHED."""
    e = i + 1
    if e >= len(sessions):
        return None
    d0 = sessions[e]
    fills, lot_q = [], None
    for l in st.legs:
        q = chain.quote(sym, d0, st.expiry, l.strike, l.kind)
        if q is None or q.contracts < 1 or q.open <= 0:
            return None
        fills.append(slipped(q.open, l.qty, slip_bps))
        lot_q = lot_q or q.lot
    v0 = sum(l.qty * f for l, f in zip(st.legs, fills))
    risk = max_loss(st.legs, v0)
    if risk <= 0:
        return None
    credit = -v0 if v0 < 0 else 0.0
    exit_px, why, xi, stale, exit_fills = None, None, None, 0, []
    forward = st.forward
    j = e
    while j < len(sessions):
        d = sessions[j]
        exp_now = chain.resolve(sym, st.expiry, d)
        forward = chain.forward(sym, d, exp_now) or forward
        qs = [chain.quote(sym, d, st.expiry, l.strike, l.kind) for l in st.legs]
        marked = all(q is not None and q.contracts >= 1 and q.close > 0 for q in qs)
        if d >= exp_now or weekdays_after(d, exp_now) <= st.exit_left:
            exit_px, stale, exit_fills = _at_close(st.legs, qs, slip_bps, forward)
            if exit_px is None:
                j += 1
                continue
            why, xi = "planned", j
            break
        if marked and credit > 0 and (st.profit_take or st.stop_mult):
            pnl = sum(l.qty * q.close for l, q in zip(st.legs, qs)) - v0
            rule = ("profit take" if st.profit_take and pnl >= st.profit_take * credit else
                    "stop" if st.stop_mult and -pnl >= st.stop_mult * credit else None)
            if rule and j + 1 < len(sessions):
                px, fills_out = _at_open(chain, sym, sessions[j + 1], st, slip_bps)
                if px is not None:
                    exit_px, why, xi, exit_fills = px, rule, j + 1, fills_out
                    break
        j += 1
    if why is None:
        return UNFINISHED
    points = exit_px - v0
    lot, src = lot_of(lot_q, st.forward)
    c = 0.0
    for l, f in zip(st.legs, fills):
        c += costs.order_costs("options", d0, "buy" if l.qty > 0 else "sell", f * lot, schedule).total
    for l, price in zip(st.legs, exit_fills):
        c += costs.order_costs("options", sessions[xi], "sell" if l.qty > 0 else "buy", price * lot, schedule).total
    gross = points * lot
    return {"entry_index": e, "exit_index": xi, "entry_date": d0, "exit_date": sessions[xi], "direction": st.label,
            "entry": round(v0, 2), "stop": None, "target": None, "exit": round(exit_px, 2), "exit_why": why,
            "risk": round(risk, 4), "points": round(points, 4), "r": round(points / risk, 4), "shares": lot,
            "lot_source": src, "segment": "options", "gross": round(gross, 2), "costs": round(c, 2),
            "net": round(gross - c, 2), "r_net": round((gross - c) / (risk * lot), 4), "stale_legs": stale,
            "rolls": 0, "expiry": st.expiry, "strikes": ",".join("%+d%s%g" % (l.qty, l.kind, l.strike) for l in st.legs),
            "turnover_inr": round((sum(fills) + sum(exit_fills)) * lot, 2)}


def _at_close(legs, qs, slip_bps, forward):
    """(value, stale legs, fills) at this session's close, worst-case for untraded legs."""
    v, stale, prices = 0.0, 0, []
    for l, q in zip(legs, qs):
        if q is None:                       # outside the stored strike band
            stale += 1
            px = max(forward - l.strike, 0.0) if l.kind == "CE" else max(l.strike - forward, 0.0)
        elif q.contracts >= 1 and q.close > 0:
            px = q.close
        else:
            stale += 1
            px = min(q.close, q.settle) if l.qty > 0 else max(q.close, q.settle)
        f = slipped(px, -l.qty, slip_bps) if px > 0 else (0.0 if l.qty > 0 else MIN_FILL)
        prices.append(f)
        v += l.qty * f
    return v, stale, prices


def _at_open(chain, sym, d, st, slip_bps):
    v, prices = 0.0, []
    for l in st.legs:
        q = chain.quote(sym, d, st.expiry, l.strike, l.kind)
        if q is None or q.contracts < 1 or q.open <= 0:
            return None, []
        f = slipped(q.open, -l.qty, slip_bps)
        prices.append(f)
        v += l.qty * f
    return v, prices


def run_options(strategy, series, chain, context=None, slip_bps=100.0, schedule="zerodha_nse"):
    """Every signal of an options strategy, one structure per instrument at a time and one per expiry.
    series = {symbol: continuous futures bars}, used for sessions and features. -> (trades, unfilled)."""
    context = context or {}
    trades, unfilled = [], 0
    for sym in sorted(series):
        bars = series[sym]
        sessions = [b["d"] for b in bars]
        f = strategy.prepare(bars, context)
        free_from, used = 0, set()
        for i in range(len(bars) - 1):
            if i < free_from:
                continue
            st = strategy.structure_at(i, bars, f, chain, sym, context)
            if st is None or st.expiry in {chain.resolve(sym, u, sessions[i]) for u in used}:
                continue                    # one structure per contract, also after NSE re-dates it
            t = run_structure(chain, sym, sessions, i, st, slip_bps, schedule)
            if t is UNFINISHED:
                break                       # still open when the data ends: no further entries on this instrument
            if t is None:                   # no fill: the next session in the window may try again
                unfilled += 1
                continue
            used.add(st.expiry)
            t.update(symbol=sym, strategy=strategy.definition.key(), signal_date=sessions[i], reason=st.reason)
            trades.append(t)
            free_from = t["exit_index"] - 1 if t["exit_why"] in ("profit take", "stop") else t["exit_index"]
    return trades, unfilled


