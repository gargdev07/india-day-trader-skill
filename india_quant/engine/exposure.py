"""Unified exposure and risk accounting: what is held plus what is reserved, valued the same way everywhere.

Rows, per strategy and instrument:
  position         an open position: value = |qty| x mark (the last price, else the average), risk = qty x (mark - stop),
                   the stop being the position's managed protective stop (exits.py), else its entry stop
  entry_reserved   an entry order not yet final (CREATED, RISK_APPROVED, SUBMITTED, PARTIALLY_FILLED, CANCEL_PENDING): its
                   unfilled quantity x the price it was decided at, risk to its stop. A cancel-pending order may still
                   fill, so it stays reserved until the broker says it is cancelled. The filled part is already a position.
  exit_pending     a working exit order: listed, never netted against the position (a pending exit has not reduced risk)

Every number comes from the ledger-replayed broker and engine state, so reservations are right after fills,
cancellations, rejections and restarts by construction: nothing is incremented or decremented by hand.
"""

from . import models as MD

RESERVING = (MD.CREATED, MD.RISK_APPROVED, MD.SUBMITTED, MD.PARTIALLY_FILLED, MD.CANCEL_PENDING)


def _stop_of(engine, iid, pos):
    for m in engine.state.active_managed(iid):
        if m.get("stop"):
            return m["stop"]
    return None


def rows(engine, exclude_order=None):
    out = []
    b = engine.broker
    for iid, pos in b.state.open_positions().items():
        mark = engine.last_price(iid)[0] or pos["avg"]
        stop = _stop_of(engine, iid, pos)
        risk = abs(pos["qty"]) * max(mark - stop, 0.0) if stop is not None else abs(pos["qty"]) * mark
        out.append({"kind": "position", "strategy": pos.get("strategy"), "instrument_id": iid, "qty": pos["qty"],
                    "value": abs(pos["qty"]) * mark, "risk": risk})
    for o in engine.state.orders.values():
        if o.order_id == exclude_order or o.state not in RESERVING:
            continue
        left = o.qty - o.filled
        if left <= 0:
            continue
        if o.role == "exit":
            out.append({"kind": "exit_pending", "strategy": o.strategy, "instrument_id": o.instrument_id, "qty": -left,
                        "value": 0.0, "risk": 0.0, "order_id": o.order_id, "state": o.state})
            continue
        px = o.limit_price or o.ref_price or engine.last_price(o.instrument_id)[0] or 0.0
        risk = left * max(px - o.stop_loss, 0.0) if o.stop_loss is not None else left * px
        out.append({"kind": "entry_reserved", "strategy": o.strategy, "instrument_id": o.instrument_id, "qty": left,
                    "value": left * px, "risk": risk, "order_id": o.order_id, "state": o.state})
    return out


def totals(engine, exclude_order=None, sleeve=None):
    """sleeve: only rows of strategies in that sleeve (india_quant.limits), as each sleeve has its own limits."""
    rs = rows(engine, exclude_order)
    if sleeve is not None:
        from .. import limits as L
        shared = engine.cfg["limits"]
        rs = [r for r in rs if L.sleeve_of(r["strategy"], shared) == sleeve]
    t = {"value": 0.0, "risk": 0.0, "by_strategy": {}, "instruments": set(), "reserved_value": 0.0, "exits_pending": 0}
    for r in rs:
        t["value"] += r["value"]
        t["risk"] += r["risk"]
        s = t["by_strategy"].setdefault(r["strategy"], {"value": 0.0, "risk": 0.0})
        s["value"] += r["value"]
        s["risk"] += r["risk"]
        if r["kind"] != "exit_pending":
            t["instruments"].add(r["instrument_id"])
        if r["kind"] == "entry_reserved":
            t["reserved_value"] += r["value"]
        if r["kind"] == "exit_pending":
            t["exits_pending"] += 1
    return t, rs


def utilization(engine):
    """Risk utilization against the engine's limits, for monitoring: the account, then each sleeve against its own
    capital and limits (india_quant.limits)."""
    from .. import limits as L
    cap = engine.broker.state.capital
    if not cap:
        return {}
    t, rs = totals(engine)
    lim = engine.cfg["risk"]
    out = {"total_exposure_pct": round(100 * t["value"] / cap, 2), "total_exposure_limit_pct": lim["max_total_exposure_pct"],
           "total_risk_pct": round(100 * t["risk"] / cap, 3), "total_risk_limit_pct": lim["max_total_risk_pct"],
           "reserved_entries_value": round(t["reserved_value"], 2), "exits_pending": t["exits_pending"],
           "positions_and_reserved_instruments": len(t["instruments"]), "max_concurrent_positions": lim["max_concurrent_positions"],
           "by_strategy": {k: {"exposure_pct": round(100 * v["value"] / cap, 2), "risk_pct": round(100 * v["risk"] / cap, 3)}
                           for k, v in t["by_strategy"].items()}, "sleeves": {}}
    shared, active = engine.cfg.get("limits"), engine.cfg.get("limits_active")
    if not shared or not active:
        return out
    for name in active:
        s = L.sleeve(shared, name)
        scap = cap * L.active_share(shared, name, active)
        st, _ = totals(engine, sleeve=name)
        out["sleeves"][name] = {"capital": round(scap, 2), "exposure_pct": round(100 * st["value"] / scap, 2),
                                "exposure_limit_pct": s["max_gross_exposure_pct"],
                                "risk_pct": round(100 * st["risk"] / scap, 3), "risk_limit_pct": s["max_open_risk_pct"],
                                "positions": len(st["instruments"]), "max_positions": s["max_positions"]}
    return out
