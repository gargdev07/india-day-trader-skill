"""The daily-bar execution model: what one completed session's open, high, low and close let an order do. Pure functions.

Daily data has no intraday path, so the model is deliberately conservative and fully deterministic:

  market entry (BUY)    decided on a completed session, filled at the NEXT session's open + the adverse cost
  limit entry (BUY L)   open <= L: at the open (never worse than L); else low <= L: at L; else not filled
  market exit (SELL)    at the next session's open - the adverse cost
  protective stop T     open <= T: at the open - the adverse cost (a gap through the stop, recorded as such);
                        else low <= T: at T - the adverse cost; never better than T
  target / partial G    open >= G: at the open - the adverse cost; else high >= G: at G (a resting limit: no slippage)
  both touched          when the low reaches the stop and the high reaches a target in the same bar (and the open decided
                        neither), the stop is assumed first: the adverse outcome
  trailing stop         recomputed from a session's high AFTER that session completes; it applies from the next session

"The adverse cost" is the modelled half-spread plus slippage of config/paper/execution.json (cash: 5 + 3 bps), rounded
to NSE's tick against the trader. Brokerage, STT and the rest come from india_quant.costs on every fill. Size is limited
to participation_pct of the PREVIOUS session's volume (the current session's is not known when its open trades); with no
previous volume the fill waits. A bar whose open, high, low or close is missing or inconsistent is not executed on:
the order stays working and the bar is recorded as refused.
"""

from decimal import ROUND_CEILING, ROUND_FLOOR

from ..strategy.sim import tick_size, to_tick


def bar_problem(o, h, l, c):
    for name, v in (("open", o), ("high", h), ("low", l), ("close", c)):
        if v is None or not isinstance(v, (int, float)) or v != v or v <= 0:
            return "%s %r" % (name, v)
    if l > min(o, c) or h < max(o, c) or l > h:
        return "inconsistent bar: low %s, high %s, open %s, close %s" % (l, h, o, c)
    return None


def half_spread_bps(cfg, median_value, kind="cash"):
    """The modelled cash half-spread for a stock whose median daily traded value is `median_value` (Rs; None: unknown):
    config/paper/execution.json cash_half_spread_by_traded_value, never below the flat value (fix plan B7)."""
    flat = cfg["modelled_half_spread_bps"][kind]
    rule = cfg.get("cash_half_spread_by_traded_value")
    if kind != "cash" or not rule or not median_value:
        return flat
    for floor, bps in rule["tiers"]:
        if median_value >= floor:
            return max(flat, bps)
    return flat


def with_spread(cfg, median_value, kind="cash"):
    """cfg with this stock's modelled half-spread in place of the flat one (the same dict when nothing changes)."""
    h = half_spread_bps(cfg, median_value, kind)
    if h == cfg["modelled_half_spread_bps"][kind]:
        return cfg
    out = dict(cfg)
    out["modelled_half_spread_bps"] = dict(cfg["modelled_half_spread_bps"], **{kind: h})
    return out


def adverse_bps(cfg, kind="cash"):
    return cfg["modelled_half_spread_bps"][kind] + cfg["slippage_bps"][kind]


def adverse(price, side, cfg, kind="cash"):
    """A market fill near `price`: buy higher, sell lower, on the tick against the trader."""
    b = adverse_bps(cfg, kind) / 1e4
    if side == "BUY":
        x = price * (1 + b)
        return to_tick(x, tick_size(x), ROUND_CEILING)
    x = price * (1 - b)
    return to_tick(x, tick_size(x), ROUND_FLOOR)


def entry(order_type, limit, bar, cfg):
    """-> (price, note) or (None, why) for a BUY working since before this session."""
    o, h, l, c = bar
    if order_type == "MARKET":
        return adverse(o, "BUY", cfg), "next-session open %.2f + adverse cost" % o
    if order_type == "LIMIT":
        if o <= limit:
            return min(adverse(o, "BUY", cfg), limit), "opened at %.2f, at or below the limit %.2f" % (o, limit)
        if l <= limit:
            return limit, "low %.2f reached the limit %.2f" % (l, limit)
        return None, "limit %.2f not reached (low %.2f)" % (limit, l)
    return None, "order type %s is not executed on daily bars" % order_type


def long_exit(stop, levels, bar, cfg):
    """Exit decision for a long position this session. levels = [(name, price)] ascending (partials, then the target).
    -> list of (name, price, note): at most one stop, else the levels reached (in order). The stop wins every ambiguity."""
    o, h, l, c = bar
    if stop is not None and o <= stop:
        return [("stop", adverse(o, "SELL", cfg), "gap: opened at %.2f, at or below the stop %.2f" % (o, stop))]
    hits = []
    for name, g in levels:
        if o >= g:
            hits.append((name, adverse(o, "SELL", cfg), "opened at %.2f, at or above %s %.2f" % (o, name, g)))
    if hits:
        return hits
    touched = [(name, g) for name, g in levels if h >= g]
    if stop is not None and l <= stop:
        note = "low %.2f reached the stop %.2f" % (l, stop)
        if touched:
            note += "; the high %.2f also reached %s: daily bars do not say which came first, the stop is assumed" % (h, touched[0][0])
        return [("stop", min(adverse(stop, "SELL", cfg), stop), note)]
    return [(name, g, "high %.2f reached %s %.2f" % (h, name, g)) for name, g in touched]


def liquidity_cap(prev_volume, cfg):
    """Units a daily-bar fill may take: participation_pct of the previous session's volume; None when unknown."""
    if not prev_volume:
        return None
    return int(prev_volume * cfg["participation_pct"] / 100.0)
