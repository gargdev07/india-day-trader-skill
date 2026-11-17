"""The engine's pre-trade risk gate: the first of two layers every order passes before any fill can happen.

Layer 1 (here, config/engine/engine.json "risk"): kill switch, strategy enabled, instrument eligibility, stale market
data, duplicate entries, order quantity and value, and position, per-strategy and total exposure and risk, and concurrent
positions, all measured on exposure.py's unified book: open positions PLUS every entry order not yet final (pending,
partially filled, cancel-pending), so signals arriving together cannot add up past a limit.
Layer 2 (india_quant.risk.engine, run by the paper broker on submit): capital and cash buffer, risk per trade, open risk,
sector and group risk, daily and weekly loss, drawdown, participation in volume, quote age and feed outage.

Strategies cannot bypass either: only the engine submits orders, and it submits only what this gate passed. An order that
only reduces a held position (every exit) passes the exposure and risk limits and the kill switch (getting out is never
blocked), but not stale data or an ineligible instrument. Every decision, pass or fail, is a ledger record with its reasons.
"""

from dataclasses import dataclass, field
from typing import List

from . import exposure as X


@dataclass
class Decision:
    approved: bool
    reasons: List[str] = field(default_factory=list)
    checks: List[str] = field(default_factory=list)


def check(order, price, event_age, engine, limits, strategy_cfg, reducing):
    """-> Decision. price: the reference price (the event's); event_age: seconds between the event and the engine clock."""
    r, ok = [], []
    broker, state = engine.broker, engine.state
    s = broker.state
    if s.kill_reason and not reducing:
        r.append("kill switch engaged: %s" % s.kill_reason)
    bare = sorted(m["position_id"] for m in state.active_managed() if m.get("unprotected"))
    if bare and not reducing:                 # persisted on the ledger (engine_exit_update), so it holds across a restart
        r.append("no new risk while a position has no working protective exit: %s" % ", ".join(bare))
    if order.strategy in state.disabled and not reducing:
        r.append("strategy %s is disabled: %s" % (order.strategy, state.disabled[order.strategy]))
    if strategy_cfg is None and not reducing:
        r.append("strategy %s is not loaded by this engine" % order.strategy)
    if s.capital is None:
        r.append("no capital on record")
    # instrument eligibility
    if "cash" not in limits["eligible_kinds"]:
        r.append("instrument kind cash is not eligible")
    if order.instrument_id in limits["blocked_instruments"] and not reducing:
        r.append("instrument %s is blocked" % order.instrument_id)
    universe = (strategy_cfg or {}).get("instruments")
    if universe is not None and order.instrument_id not in universe and not reducing:
        r.append("instrument %s is outside strategy %s's list" % (order.instrument_id, order.strategy))
    if order.test and not limits["allow_test_strategy"] and not reducing:
        r.append("test strategies are not allowed by this engine's configuration")
    if order.test and not order.instrument_id.startswith(limits["test_instrument_prefix"]):
        r.append("a test strategy may only trade test instruments (%s*)" % limits["test_instrument_prefix"])
    # stale data: never waived, an exit included
    if event_age is None:
        r.append("no market event for %s" % order.instrument_id)
    elif event_age > limits["max_event_age_seconds"]:
        r.append("stale market data: %.0f s old (limit %s s)" % (event_age, limits["max_event_age_seconds"]))
    if not price or price <= 0:
        r.append("no reference price")
    # duplicates: another entry still open for the same strategy, instrument and side (exits are deduplicated by exits.py)
    if order.role == "entry":
        for o in state.open_orders():
            if (o.order_id != order.order_id and o.role == "entry" and o.strategy == order.strategy
                    and o.instrument_id == order.instrument_id and o.side == order.side):
                r.append("duplicate: order %s (%s) is still open for the same strategy, instrument and side" % (o.order_id, o.state))
    if order.qty <= 0:
        r.append("quantity %d" % order.qty)
    if order.qty > limits["max_order_qty"]:
        r.append("quantity %d over the limit %d" % (order.qty, limits["max_order_qty"]))
    if reducing:
        ok.append("reduces a held position: exposure, risk and kill-switch limits do not apply")
    elif price and s.capital:
        from .. import limits as L
        # this order's sleeve: its capital and its limits (the default sleeve's are the `limits` handed in)
        sl, limits, share = L.engine_limits(dict(engine.cfg, risk=limits), order.strategy)
        cap = s.capital * share
        value = order.qty * price
        risk = order.qty * max(price - order.stop_loss, 0.0) if order.stop_loss is not None else value
        t, rows = X.totals(engine, exclude_order=order.order_id, sleeve=sl["name"])   # the sleeve's held + reserved
        if value > limits["max_order_value"]:
            r.append("order value Rs %.2f over the limit Rs %s" % (value, limits["max_order_value"]))
        same = sum(x["value"] for x in rows if x["instrument_id"] == order.instrument_id and x["kind"] != "exit_pending")
        if 100.0 * (same + value) / cap > limits["max_position_pct"]:
            r.append("position in %s would be %.1f%% of capital (limit %s%%)" % (order.instrument_id, 100.0 * (same + value) / cap,
                                                                              limits["max_position_pct"]))
        st = t["by_strategy"].get(order.strategy, {"value": 0.0, "risk": 0.0})
        slim = (strategy_cfg or {}).get("max_exposure_pct", limits["max_strategy_exposure_pct"])
        if 100.0 * (st["value"] + value) / cap > slim:
            r.append("strategy %s exposure would be %.1f%% of capital (limit %s%%), %.0f of it reserved by working orders" % (
                order.strategy, 100.0 * (st["value"] + value) / cap, slim, sum(x["value"] for x in rows if x["kind"] == "entry_reserved"
                                                                              and x["strategy"] == order.strategy)))
        if limits["max_strategy_risk_pct"] is not None and 100.0 * (st["risk"] + risk) / cap > limits["max_strategy_risk_pct"]:
            r.append("strategy %s risk would be %.2f%% of capital (limit %s%%)" % (order.strategy, 100.0 * (st["risk"] + risk) / cap,
                                                                                limits["max_strategy_risk_pct"]))
        if 100.0 * (t["value"] + value) / cap > limits["max_total_exposure_pct"]:
            r.append("total exposure would be %.1f%% of capital (limit %s%%)" % (100.0 * (t["value"] + value) / cap,
                                                                              limits["max_total_exposure_pct"]))
        if limits["max_total_risk_pct"] is not None and 100.0 * (t["risk"] + risk) / cap > limits["max_total_risk_pct"]:
            r.append("total risk would be %.2f%% of capital (limit %s%%)" % (100.0 * (t["risk"] + risk) / cap, limits["max_total_risk_pct"]))
        n = len(t["instruments"] | {order.instrument_id})
        if n > limits["max_concurrent_positions"]:
            r.append("%d concurrent positions and reservations over the limit %d" % (n, limits["max_concurrent_positions"]))
        ok += ["order value", "position exposure", "strategy exposure and risk", "total exposure and risk (held + reserved)",
               "concurrent positions"] + (["in sleeve %s (%.0f %% of capital)" % (sl["name"], 100 * share)] if sl["name"] else [])
    ok += ["kill switch", "every open position protected", "strategy enabled", "eligibility", "fresh data", "no duplicate entry",
           "quantity"]
    return Decision(not r, r, [] if r else ok)
