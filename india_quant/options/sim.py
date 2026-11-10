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
from .. import liquidity as L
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


def run_structure(chain, sym, sessions, i, st, slip_bps=100.0, schedule="zerodha_nse", liquidity=None):
    """Simulate structure st signalled at sessions[i]. -> trade dict, None when it cannot be entered, or UNFINISHED.
    With the execution-liquidity policy, a leg too thin to exit when planned fills later (_delay_thin_legs)."""
    e = i + 1
    if e >= len(sessions):
        return None
    d0 = sessions[e]
    fills, lot_q, entry_q = [], None, []
    for l in st.legs:
        q = chain.quote(sym, d0, st.expiry, l.strike, l.kind)
        if q is None or q.contracts < 1 or q.open <= 0:
            return None
        fills.append(slipped(q.open, l.qty, slip_bps))
        entry_q.append(q)
        lot_q = lot_q or q.lot
    v0 = sum(l.qty * f for l, f in zip(st.legs, fills))
    risk = max_loss(st.legs, v0)
    if risk <= 0:
        return None
    credit = -v0 if v0 < 0 else 0.0
    exit_px, why, xi, stale, exit_fills, exit_info = None, None, None, 0, [], []
    forward = st.forward
    j = e
    while j < len(sessions):
        d = sessions[j]
        exp_now = chain.resolve(sym, st.expiry, d)
        forward = chain.forward(sym, d, exp_now) or forward
        qs = [chain.quote(sym, d, st.expiry, l.strike, l.kind) for l in st.legs]
        marked = all(q is not None and q.contracts >= 1 and q.close > 0 for q in qs)
        if d >= exp_now or weekdays_after(d, exp_now) <= st.exit_left:
            exit_px, stale, exit_fills, exit_info = _at_close_detail(st.legs, qs, slip_bps, forward)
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
                px, fills_out, info = _at_open_detail(chain, sym, sessions[j + 1], st, slip_bps)
                if px is not None:
                    exit_px, why, xi, exit_fills, exit_info = px, rule, j + 1, fills_out, info
                    break
        j += 1
    if why is None:
        return UNFINISHED
    leg_xi = [xi] * len(st.legs)
    leg_slip = [slip_bps] * len(st.legs)
    planned_xi = xi
    if liquidity:
        thin = _delay_thin_legs(chain, sym, sessions, e, xi, st, slip_bps, liquidity, exit_fills, exit_info, leg_xi, leg_slip)
        if thin is UNFINISHED:
            return UNFINISHED
        if thin:
            exit_px = sum(l.qty * f for l, f in zip(st.legs, exit_fills))
            xi = max(leg_xi)
    points = exit_px - v0
    lot, src = lot_of(lot_q, st.forward)
    c = 0.0
    for l, f in zip(st.legs, fills):
        c += costs.order_costs("options", d0, "buy" if l.qty > 0 else "sell", f * lot * abs(l.qty), schedule).total
    for l, price, k in zip(st.legs, exit_fills, leg_xi):
        c += costs.order_costs("options", sessions[k], "sell" if l.qty > 0 else "buy", price * lot * abs(l.qty), schedule).total
    gross = points * lot
    legs = _leg_records(chain, sym, sessions, i, e, planned_xi, st, lot, fills, entry_q, exit_fills, exit_info, why, schedule,
                        leg_xi, leg_slip)
    return {"entry_index": e, "exit_index": xi, "entry_date": d0, "exit_date": sessions[xi], "direction": st.label,
            "entry": round(v0, 2), "stop": None, "target": None, "exit": round(exit_px, 2), "exit_why": why,
            "risk": round(risk, 4), "points": round(points, 4), "r": round(points / risk, 4), "shares": lot,
            "lot_source": src, "segment": "options", "gross": round(gross, 2), "costs": round(c, 2),
            "net": round(gross - c, 2), "r_net": round((gross - c) / (risk * lot), 4), "stale_legs": stale,
            "rolls": 0, "expiry": st.expiry, "strikes": ",".join("%+d%s%g" % (l.qty, l.kind, l.strike) for l in st.legs),
            "turnover_inr": round((sum(abs(l.qty) * f for l, f in zip(st.legs, fills)) +
                                   sum(abs(l.qty) * x for l, x in zip(st.legs, exit_fills))) * lot, 2), "legs": legs,
            **({"legging_sessions": xi - planned_xi, "planned_exit_date": sessions[planned_xi]} if xi != planned_xi else {})}


CLOSE_TRADED, OPEN_TRADED = "traded close", "traded open"
DELAYED, SETTLED = "thin: traded close of a later session", "thin: settled at expiry at intrinsic value"


def _delay_thin_legs(chain, sym, sessions, e, xi, st, slip_bps, pol, exit_fills, exit_info, leg_xi, leg_slip):
    """The execution-liquidity policy for option exits (config/execution/liquidity.json, options.thin_exit), in place.

    A leg is thin when the session before its exit order traded too few contracts to give it capacity for its lots. It is
    never rejected: it fills at the close of the next session its contract trades, with thin slippage, or settles at expiry
    at intrinsic value. While a short leg is open, the long legs of the same option type stay open with it and close in the
    same session, so no short is ever uncovered. -> list of delayed leg numbers, [] if none, or UNFINISHED."""
    dec = xi - 1
    thin = []
    for n, l in enumerate(st.legs):
        q = chain.quote(sym, sessions[dec], st.expiry, l.strike, l.kind) if dec >= e else None
        n_dec = q.contracts if q is not None else 0
        if dec >= e and abs(l.qty) > L.option_leg_capacity(n_dec, pol):
            thin.append(n)
    if not thin:
        return []
    hedged = {n for n, l in enumerate(st.legs) if l.qty > 0 and any(st.legs[t].qty < 0 and st.legs[t].kind == l.kind for t in thin)}
    delayed = sorted(set(thin) | hedged)
    thin_slip = pol["options"]["thin_slippage_bps"]
    when = {}
    for n in thin:                                     # each thin leg: its first later session with a trade, or expiry
        l = st.legs[n]
        k, done = xi + 1, None
        while k < len(sessions):
            d = sessions[k]
            exp_now = chain.resolve(sym, st.expiry, d)
            if d > exp_now:                            # expiry was not a session in the data: settle at the last one before it
                done = (k - 1, "expiry", None) if k - 1 > xi else (xi, "expiry", None)
                break
            q = chain.quote(sym, d, st.expiry, l.strike, l.kind)
            if q is not None and q.contracts >= 1 and q.close > 0:
                done = (k, "traded", q)
                break
            if d == exp_now:
                done = (k, "expiry", None)
                break
            k += 1
        if done is None:
            return UNFINISHED                           # the data ends before the contract trades again or expires
        when[n] = done
    for n in delayed:                                  # a hedge closes with the latest short it covers
        l = st.legs[n]
        if n in when:
            k, how, q = when[n]
        else:
            k = max(when[t][0] for t in thin if st.legs[t].qty < 0 and st.legs[t].kind == l.kind)
            q = chain.quote(sym, sessions[k], st.expiry, l.strike, l.kind)
            how = "traded" if q is not None and q.contracts >= 1 and q.close > 0 else "stale"
        d = sessions[k]
        if how == "traded":
            bps = thin_slip if n in thin else slip_bps
            px = q.close
            f = slipped(px, -l.qty, bps)
            info = (px, DELAYED if n in thin else CLOSE_TRADED, q.contracts)
        elif how == "stale" and q is not None:
            bps = slip_bps
            px = min(q.close, q.settle) if l.qty > 0 else max(q.close, q.settle)
            f = slipped(px, -l.qty, bps) if px > 0 else (0.0 if l.qty > 0 else MIN_FILL)
            info = (px, STALE, q.contracts)
        else:                                          # expiry: index options settle in cash at intrinsic value
            bps = 0.0
            fwd = chain.forward(sym, d, chain.resolve(sym, st.expiry, d)) or st.forward
            px = max(fwd - l.strike, 0.0) if l.kind == "CE" else max(l.strike - fwd, 0.0)
            f = px
            info = (px, SETTLED, None)
        exit_fills[n], exit_info[n], leg_xi[n], leg_slip[n] = f, info, k, bps
    return delayed
STALE, INTRINSIC = "stale: worse of close and settlement", "outside the strike band: intrinsic from the forward"


def _at_close(legs, qs, slip_bps, forward):
    """(value, stale legs, fills) at this session's close, worst-case for untraded legs."""
    v, stale, prices, _ = _at_close_detail(legs, qs, slip_bps, forward)
    return v, stale, prices


def _at_close_detail(legs, qs, slip_bps, forward):
    """_at_close, plus for each leg (price before slippage, how it was priced, contracts traded that session)."""
    v, stale, prices, info = 0.0, 0, [], []
    for l, q in zip(legs, qs):
        if q is None:                       # outside the stored strike band
            stale += 1
            px = max(forward - l.strike, 0.0) if l.kind == "CE" else max(l.strike - forward, 0.0)
            how, n = INTRINSIC, None
        elif q.contracts >= 1 and q.close > 0:
            px, how, n = q.close, CLOSE_TRADED, q.contracts
        else:
            stale += 1
            px = min(q.close, q.settle) if l.qty > 0 else max(q.close, q.settle)
            how, n = STALE, q.contracts
        f = slipped(px, -l.qty, slip_bps) if px > 0 else (0.0 if l.qty > 0 else MIN_FILL)
        prices.append(f)
        info.append((px, how, n))
        v += l.qty * f
    return v, stale, prices, info


def _at_open(chain, sym, d, st, slip_bps):
    v, prices, _ = _at_open_detail(chain, sym, d, st, slip_bps)
    return v, prices


def _at_open_detail(chain, sym, d, st, slip_bps):
    v, prices, info = 0.0, [], []
    for l in st.legs:
        q = chain.quote(sym, d, st.expiry, l.strike, l.kind)
        if q is None or q.contracts < 1 or q.open <= 0:
            return None, [], []
        f = slipped(q.open, -l.qty, slip_bps)
        prices.append(f)
        info.append((q.open, OPEN_TRADED, q.contracts))
        v += l.qty * f
    return v, prices, info


def contract_id(sym, strike, kind, expiry):
    """The paper broker's identifier for an option contract (india_quant.paper.models.Instrument.id)."""
    return "%s-%g-%s-%s" % (sym, strike, kind, expiry)


def _components(segment_date, side, value, schedule):
    return {k: round(v, 6) for k, v in costs.order_costs("options", segment_date, side, value, schedule).components.items()}


def _leg_records(chain, sym, sessions, i, e, xi, st, lot, fills, entry_q, exit_fills, exit_info, why, schedule, leg_xi=None,
                 leg_slip=None):
    """One record per leg: the whole life of the contract position inside this structure. Liquidity is recorded as of the
    session BEFORE each order (the decision session), never the order's own session: its volume is not known in advance."""
    exit_at = "open" if why in ("profit take", "stop") else "close"
    leg_xi = leg_xi or [xi] * len(st.legs)
    out = []
    for n, (l, f_in, q_in, f_out, (px_out, how, n_out)) in enumerate(zip(st.legs, fills, entry_q, exit_fills, exit_info)):
        side_in, side_out = ("buy", "sell") if l.qty > 0 else ("sell", "buy")
        units = abs(l.qty) * lot
        q_dec = chain.quote(sym, sessions[i], st.expiry, l.strike, l.kind)
        dec_out = xi - 1 if exit_at == "open" else xi - 1
        q_xdec = chain.quote(sym, sessions[dec_out], st.expiry, l.strike, l.kind) if dec_out >= e else None
        c_in = _components(sessions[e], side_in, f_in * units, schedule)
        lx = leg_xi[n]
        c_out = _components(sessions[lx], side_out, f_out * units, schedule)
        gross = l.qty * (f_out - f_in) * lot
        cost = sum(c_in.values()) + sum(c_out.values())
        out.append({
            "leg": n, "contract": contract_id(sym, l.strike, l.kind, st.expiry), "underlying": sym, "expiry": str(st.expiry),
            "expiry_at_exit": str(chain.resolve(sym, st.expiry, sessions[xi])), "strike": l.strike, "option_type": l.kind,
            "side": side_in.upper(), "lots": abs(l.qty), "lot": lot, "qty_ordered": units, "qty_filled": units,
            "qty_exited": units, "open_qty": 0, "fill_status": "filled",
            "entry_date": str(sessions[e]), "entry_time": "open", "entry_price": q_in.open, "entry_fill": f_in,
            "entry_slippage": round(abs(f_in - q_in.open), 6), "entry_contracts": q_in.contracts,
            "entry_decision_contracts": q_dec.contracts if q_dec else 0,
            "exit_date": str(sessions[lx]), "exit_time": exit_at if lx == xi else "close", "exit_price": px_out,
            "exit_priced_by": how, "exit_fill": f_out,
            "exit_slippage": round(abs(f_out - px_out), 6), "exit_contracts": n_out,
            "exit_decision_contracts": q_xdec.contracts if q_xdec else None,
            **({"exit_delayed_sessions": lx - xi, "planned_exit_date": str(sessions[xi]), "exit_slippage_bps": leg_slip[n]}
               if lx != xi else {}),
            "entry_costs": c_in, "exit_costs": c_out, "costs": round(cost, 6),
            "gross": round(gross, 6), "net": round(gross - cost, 6)})
    return out


def run_options(strategy, series, chain, context=None, slip_bps=100.0, schedule="zerodha_nse", liquidity=None):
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
            t = run_structure(chain, sym, sessions, i, st, slip_bps, schedule, liquidity)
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


