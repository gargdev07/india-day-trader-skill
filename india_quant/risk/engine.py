"""The portfolio risk engine: pure, deterministic, independent of any AI model.

check(request, view, limits) answers one question: may this order add risk? It rejects by default:
an essential input that is missing or stale is itself a rejection. Portfolio checks count open
positions AND working entry orders, so trades that are each acceptable cannot add up to too much.

Getting out is never blocked. An order that only reduces an existing position passes every limit,
the kill switch included (whether it can fill still depends on a fresh quote).

The broker builds the view from its ledger state; this module reads nothing else.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .. import config


def load_limits():
    """config/risk/limits.json, its portfolio limits filled from config/limits/portfolio.json (india_quant.limits)."""
    from .. import limits as L
    return L.risk_limits(config.load("risk/limits.json"))


@dataclass
class View:
    """What the engine knows at the moment of a check. None means unknown, and unknown means no."""
    capital: Optional[float] = None
    equity: Optional[float] = None
    available: Optional[float] = None         # cash left after margin and working orders
    reducing: bool = False
    kill_engaged: bool = False
    strategy_allowed: bool = False
    strategy_suspended: bool = False
    quote_age: Optional[float] = None         # seconds
    feed_silence: Optional[float] = None      # seconds since any quote at all
    price: Optional[float] = None             # expected fill price
    notional: Optional[float] = None          # this order, rupees
    cash_needed: Optional[float] = None       # margin or premium or purchase value, with costs
    order_risk: Optional[float] = None        # rupees lost if the order goes to its stop
    participation: Optional[float] = None     # this order as a percent of the session's volume or the book
    kind: str = "cash"
    sector: Optional[str] = None
    naked_short_option: bool = False
    day_loss: Optional[float] = None
    week_loss: Optional[float] = None
    drawdown: Optional[float] = None
    positions_after: Optional[int] = None
    gross_after: Optional[float] = None
    open_risk_after: Optional[float] = None
    group_risk_after: Optional[float] = None
    sector_after: Optional[float] = None
    futures_after: Optional[float] = None
    delta_after: Optional[float] = None       # rupee delta, options and futures; None when it cannot be computed
    vega_after: Optional[float] = None        # rupees per volatility point
    consecutive_losses: Optional[int] = None
    sleeve: Optional[str] = None              # the order's sleeve (india_quant.limits); None: one pool
    sleeve_capital: Optional[float] = None    # its share of the capital: portfolio limits are percentages of it
    sleeve_drawdown: Optional[float] = None   # rupees below the sleeve's peak
    extras: Dict[str, str] = field(default_factory=dict)


def _pct(x, capital):
    return 100.0 * x / capital


def check(v: View, limits) -> List[str]:
    """-> reasons to reject; an empty list means the order may proceed."""
    if v.reducing:
        return []
    out = []
    if v.kill_engaged:
        out.append("kill switch engaged")
    essential = ("capital", "equity", "available", "quote_age", "feed_silence", "price", "notional", "cash_needed",
                 "order_risk", "participation", "day_loss", "week_loss", "drawdown", "positions_after", "gross_after",
                 "open_risk_after", "consecutive_losses")
    if v.kind == "cash":
        essential += ("sector_after", "group_risk_after")
    else:
        essential += ("group_risk_after",)
    if v.kind == "futures":
        essential += ("futures_after", "delta_after")
    if v.kind == "options":
        essential += ("delta_after", "vega_after")
    missing = [k for k in essential if getattr(v, k) is None]
    for k in missing:
        out.append("missing input: %s (%s)" % (k, v.extras.get(k, "not known")))
    if not v.capital or v.capital <= 0:
        out.append("no capital on record")
        return out
    c = v.capital
    if not v.strategy_allowed:
        out.append("strategy is not approved for paper trading")
    if v.strategy_suspended:
        out.append("strategy is suspended")
    if v.naked_short_option and not limits["allow_naked_short_options"]:
        out.append("a short option needs a covering long option first (unlimited loss otherwise)")

    def over(name, value, limit_key, unit="%"):
        if value is not None and limits.get(limit_key) is not None and value > limits[limit_key]:
            out.append("%s %.2f%s over the limit %s%s" % (name, value, unit, limits[limit_key], unit))

    cs = v.sleeve_capital or c                # portfolio limits: of the sleeve's capital; losses and cash: the account's
    where = " in sleeve %s" % v.sleeve if v.sleeve else ""

    if v.quote_age is not None and v.quote_age > limits["max_quote_age_seconds"]:
        out.append("stale quote: %.0f s old (limit %s s)" % (v.quote_age, limits["max_quote_age_seconds"]))
    if v.feed_silence is not None and v.feed_silence > limits["max_feed_silence_seconds"]:
        out.append("market data outage: no quote for %.0f s" % v.feed_silence)
    if v.order_risk is not None:
        over("risk on this trade" + where, _pct(v.order_risk, cs), "max_risk_per_trade_pct")
    if v.open_risk_after is not None:
        over("total open risk" + where, _pct(v.open_risk_after, cs), "max_open_risk_pct")
    if v.group_risk_after is not None:
        over("risk in correlated group %s%s" % (v.sector or "?", where), _pct(v.group_risk_after, cs), "max_group_risk_pct")
    if v.day_loss is not None:
        over("today's loss", _pct(v.day_loss, c), "daily_loss_pct")
    if v.week_loss is not None:
        over("this week's loss", _pct(v.week_loss, c), "weekly_loss_pct")
    if v.drawdown is not None:
        over("drawdown", _pct(v.drawdown, c), "max_drawdown_pct")
    if v.gross_after is not None:
        over("gross exposure" + where, _pct(v.gross_after, cs), "max_gross_exposure_pct")
    if v.sector_after is not None:
        over("exposure to %s%s" % (v.sector or "?", where), _pct(v.sector_after, cs), "max_sector_exposure_pct")
    if v.sleeve_drawdown is not None:
        over("sleeve %s drawdown (paused: no new entries until it recovers or the limit is changed)" % v.sleeve,
             _pct(v.sleeve_drawdown, cs), "sleeve_drawdown_pause_pct")
    if v.futures_after is not None:
        over("futures notional", _pct(v.futures_after, c), "max_futures_notional_pct")
    if v.delta_after is not None:
        over("net delta", _pct(abs(v.delta_after), c), "max_net_delta_pct")
    if v.vega_after is not None:
        over("vega per volatility point", _pct(abs(v.vega_after), c), "max_vega_per_point_pct")
    if v.participation is not None:
        over("order size against liquidity", v.participation, "max_participation_pct")
    if v.positions_after is not None and v.positions_after > limits["max_open_positions"]:
        out.append("%d open positions%s over the limit %s" % (v.positions_after, where, limits["max_open_positions"]))
    if v.consecutive_losses is not None and v.consecutive_losses >= limits["max_consecutive_losses"]:
        out.append("%d losses in a row: limit %s" % (v.consecutive_losses, limits["max_consecutive_losses"]))
    if v.available is not None and v.cash_needed is not None:
        buffer = c * limits["min_cash_buffer_pct"] / 100.0
        if v.cash_needed > v.available - buffer:
            out.append("needs Rs %.2f with Rs %.2f available after the %s%% cash buffer" %
                       (v.cash_needed, max(v.available - buffer, 0.0), limits["min_cash_buffer_pct"]))
    return out


def size_by_risk(capital, risk_pct, entry, stop, lot=1, max_notional=None):
    """Whole lots whose loss at the stop fits risk_pct of capital (and an optional notional cap). -> units."""
    per_unit = abs(entry - stop)
    if capital <= 0 or per_unit <= 0 or entry <= 0 or lot < 1:
        return 0
    units = capital * risk_pct / 100.0 / per_unit
    if max_notional is not None:
        units = min(units, max_notional / entry)
    return int(units // lot) * lot


def size_by_volatility(capital, risk_pct, entry, daily_vol_points, atr_mult=2.0, lot=1, max_notional=None):
    """As size_by_risk with the stop placed atr_mult x the daily volatility away."""
    if not daily_vol_points or daily_vol_points <= 0:
        return 0
    return size_by_risk(capital, risk_pct, entry, entry - atr_mult * daily_vol_points, lot, max_notional)
