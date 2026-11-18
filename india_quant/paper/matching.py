"""Conservative fills: what one quote lets a working order do. Pure functions, no state.

  - An order only sees quotes at least `latency_ms` after it was placed or modified.
  - A market order pays the far side of the book plus slippage, rounded on the tick against you.
  - A limit order that is marketable on arrival fills like a market order, capped at its limit.
    A RESTING limit fills only when the market trades THROUGH its price, never on a touch, at its
    price, and for a small share of what traded (it may be behind others in the queue).
  - A stop becomes a market order once the last price reaches its trigger; a gap fills at the worse
    market price, not at the trigger.
  - Size is limited to a share of the displayed size or session volume, in whole lots. With neither
    known, nothing fills: liquidity is never assumed.
  - With no book in the quote, the spread is modelled from config and the fill says so.
  - An algo MARKET entry carries the broker's protection limit (india_quant.protection, fix plan B6): it is matched as a
    LIMIT at that price, so a market that ran past the band leaves it resting instead of filling at any price.
"""

import datetime as _dt
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal

from ..strategy.sim import tick_size


def tick_of(instrument, price, config):
    if instrument.kind == "cash":
        return tick_size(price)
    return Decimal(repr(config["tick"][instrument.kind]))


def _to_tick(x, tick, rounding):
    return float((Decimal(repr(x)) / tick).quantize(Decimal(1), rounding=rounding) * tick)


def on_tick(price, tick):
    return abs(price / float(tick) - round(price / float(tick))) < 1e-9


def book(instrument, q, config):
    if q.bid is not None:
        return q.bid, q.ask, False
    h = config["modelled_half_spread_bps"][instrument.kind] / 1e4
    return q.last * (1 - h), q.last * (1 + h), True


def _liquidity(side, instrument, q, config, resting, traded_since):
    """Units this quote can fill, in whole lots; 0 with the reason when none. A resting order gets a share of
    what traded since the last quote, never of the whole session again."""
    pct = config["resting_limit_participation_pct" if resting else "participation_pct"] / 100.0
    if resting:
        base = traded_since
    else:
        base = q.ask_size if side == "BUY" else q.bid_size
        if base is None:
            base = traded_since if traded_since is not None else q.volume
    if base is None:
        return 0, "no liquidity information"
    lots = int(base * pct // instrument.lot)
    if lots < 1:
        return 0, "too thin for one lot"
    return lots * instrument.lot, None


def match(order, q, config, now, traded_since=None):
    """order = broker order state (dict); traded_since = units traded since the previous quote, when known.
    -> dict(qty, price, modelled_spread, triggered, note)."""
    out = {"qty": 0, "price": None, "modelled_spread": False, "triggered": False, "note": None}
    instrument, side = order["instrument"], order["side"]
    eligible = order["active_from"]
    if q.ts < eligible:
        out["note"] = "latency"
        return out
    bid, ask, modelled = book(instrument, q, config)
    resting = False
    otype = order["order_type"]
    if otype == "STOP" and not order.get("triggered"):
        hit = q.last >= order["trigger"] if side == "BUY" else q.last <= order["trigger"]
        if not hit:
            out["note"] = "stop not reached"
            return out
        out["triggered"] = True
    protected = otype == "MARKET" and order.get("protection_limit") is not None
    if protected:
        otype = "LIMIT"
        order = dict(order, price=order["protection_limit"])
    if otype == "LIMIT":
        limit = order["price"]
        marketable = ask <= limit if side == "BUY" else bid >= limit
        if not marketable or order.get("rested"):
            through = q.last < limit if side == "BUY" else q.last > limit
            if not through:
                out["note"] = "limit not traded through"
                return out
            resting = True
    avail, why = _liquidity(side, instrument, q, config, resting, traded_since)
    if avail <= 0:
        out["note"] = why
        return out
    remaining = order["qty"] - order["filled"]
    qty = min(avail, remaining)
    qty -= qty % instrument.lot
    if qty <= 0:
        out["note"] = "too thin for one lot"
        return out
    if resting:
        px = order["price"]
    else:
        slip = config["slippage_bps"][instrument.kind] / 1e4
        raw = ask * (1 + slip) if side == "BUY" else bid * (1 - slip)
        t = tick_of(instrument, raw, config)
        px = _to_tick(raw, t, ROUND_CEILING if side == "BUY" else ROUND_FLOOR)
        if px <= 0:
            out["note"] = "no sellable price"
            return out
        if otype == "LIMIT":
            px = min(px, order["price"]) if side == "BUY" else max(px, order["price"])
    # the exchange's price band: nothing trades beyond it
    if q.upper_band is not None and px > q.upper_band:
        out["note"] = "beyond the upper band"
        return out
    if q.lower_band is not None and px < q.lower_band:
        out["note"] = "beyond the lower band"
        return out
    out.update(qty=qty, price=px, modelled_spread=modelled and not resting)
    return out


def eligible_from(now, config):
    return now + _dt.timedelta(milliseconds=config["latency_ms"])
