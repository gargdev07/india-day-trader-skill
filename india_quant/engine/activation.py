"""The strategy activation gate: the single place that decides whether a strategy may produce ACTUAL paper orders.

A research strategy is active only when ALL hold:
  1. its registry status (research/strategy_status.json, read through india_quant.strategy.registry) is PAPER_APPROVED or
     PAPER_ACTIVE, the statuses the research protocol gives a strategy that passed every gate (config "registry_statuses");
  2. it is explicitly listed for paper trading in config/engine/engine.json "paper_enabled" (approval alone never trades);
  3. its kind is one this engine can trade (per-stock daily, cash);
  4. it is not disabled by an operator (engine_strategy_disabled).
The engine's TEST strategy is a separate, controlled path: active only when "allow_test_strategy" is true, labelled TEST,
trading TEST* instruments only, never a research result.

Nothing here changes a status, a verdict or a threshold: the gate only reads them. A strategy that generates shadow signals
(shadow.py) gains nothing from them. Every change of the gate's answer is recorded (engine_strategy_activation), and the
engine re-checks the gate before any order reaches the OMS. Zero active research strategies is a normal operating state.
"""

from ..strategy import registry

TRADABLE_KINDS = ("per_stock",)


def evaluate(cfg, disabled=None, status_fn=None):
    """-> {strategy id: {status, approved, paper_enabled, kind, disabled, active, reasons}} for every registered strategy."""
    status_fn = status_fn or registry.status
    disabled = disabled or {}
    out = {}
    for key in registry.keys():
        d = registry.REGISTRY[key]().definition
        st = status_fn(d.id)
        approved = st in cfg["registry_statuses"]
        enabled = d.id in cfg.get("paper_enabled", [])
        reasons = []
        if not approved:
            reasons.append("registry status %s (needs %s)" % (st, " or ".join(cfg["registry_statuses"])))
        if not enabled:
            reasons.append("not listed in paper_enabled")
        if d.kind not in TRADABLE_KINDS:
            reasons.append("kind %s is not traded by this engine" % d.kind)
        if d.id in disabled:
            reasons.append("disabled by an operator: %s" % disabled[d.id])
        out[d.id] = {"version": d.version, "kind": d.kind, "status": st, "approved": approved, "paper_enabled": enabled,
                     "disabled": d.id in disabled, "active": not reasons, "reasons": reasons}
    return out


def active_ids(cfg, disabled=None, status_fn=None):
    return sorted(k for k, v in evaluate(cfg, disabled, status_fn).items() if v["active"])


def record_changes(engine, now, table):
    """Record an engine_strategy_activation for every strategy whose answer differs from the last recorded one."""
    last = engine.state.activation
    changed = []
    for sid, v in table.items():
        prev = last.get(sid)
        if prev is None or prev["active"] != v["active"]:
            if prev is None and not v["active"]:
                continue                                       # never active, nothing to record
            engine.record(now, "engine_strategy_activation", strategy=sid, active=v["active"], status=v["status"],
                          reasons=v["reasons"], event="activated" if v["active"] else "deactivated")
            changed.append(sid)
    return changed


def allows(engine, order):
    """The last check before the OMS: may this order's strategy trade? Exits of held positions always may."""
    if order.role == "exit":
        return True, []
    s = engine.strategies.get(order.strategy)
    if s is not None and s.test:
        return (engine.cfg["risk"]["allow_test_strategy"], [] if engine.cfg["risk"]["allow_test_strategy"]
                else ["test strategies are not allowed"])
    if order.strategy in (engine.cfg.get("shadow_unapproved") or []):
        # the intraday SHADOW book only (india_quant.intraday.shadow_book, requested by the user on 2026-11-16): an
        # UNAPPROVED strategy trades simulated orders in its own separate ledger, labelled. Never set for the daily
        # engine or the main paper book; nothing here approves anything.
        return True, ["SHADOW: unapproved research strategy, simulated only"]
    v = evaluate(engine.cfg, engine.state.disabled, engine.status_fn).get(order.strategy)
    if v is None:
        # e.g. intraday_orb, the runtime plumbing probe: it is not a research strategy, so it can never be approved
        return False, ["strategy %s is not in the research registry: it cannot be approved for paper trading "
                       "(the main book trades approved strategies only)" % order.strategy]
    return v["active"], v["reasons"]
