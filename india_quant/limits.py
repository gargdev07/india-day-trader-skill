"""The account's sizing and portfolio limits: ONE file, config/limits/portfolio.json (fix plan B2, sleeves).

The capital is split into SLEEVES, each with its own share of the capital and its own limits, as percentages of ITS
capital (the user's decisions of 18 Nov 2026):

  trading     stop-based trades (per-stock, intraday, futures, options): the limits in force before, sized by risk
  portfolio   monthly cross-sectional portfolios: 10 names x 10 %, equal weight, no stop-based caps, and a pause on new
              entries at its own drawdown limit

Account-wide limits sit above both: the largest order, the cash buffer, the daily and weekly loss (config/risk/
limits.json) and the account drawdown kill switch, which may not fire before a sleeve's own pause.

  load()                        the shared limits, validated
  sleeve_of(strategy)           the sleeve a strategy belongs to (its research kind; anything else: the default sleeve)
  sleeve(shared, name)          one sleeve's limits plus the account-wide ones
  engine_config(cfg)            config/engine/engine.json with the shared limits attached ("limits")
  risk_limits(doc)              config/risk/limits.json likewise, with the account-wide keys filled in
  engine_limits / broker_limits one sleeve's limits under each consumer's own names (None: no such limit)
  position_size(...)            the one sizing rule

A book splits its capital only across the sleeves its strategies use (its ACTIVE sleeves, set by the engine from the
strategies it loads): a book of trading strategies alone (the intraday books, today's daily engine) has the whole capital
in the trading sleeve, as before; a book that also runs a portfolio strategy splits it 30 / 70. With no active set (a
broker or engine used on its own, as in tests), there is one pool: the default sleeve's limits on the whole capital.

engine.json and limits.json must not repeat a shared key: a copy that could drift is refused at load time.
"""

from . import config

PATH = "limits/portfolio.json"
ACCOUNT = ("max_order_value", "min_cash_buffer_pct", "account_drawdown_kill_pct")
SLEEVE = ("capital_pct", "kinds", "sizing", "sizing_risk_pct", "max_risk_per_trade_pct", "max_open_risk_pct",
          "max_positions", "max_position_pct", "max_gross_exposure_pct", "max_strategy_exposure_pct",
          "max_strategy_risk_pct", "drawdown_pause_pct")
OPTIONAL = ("sizing_risk_pct", "max_risk_per_trade_pct", "max_open_risk_pct", "max_strategy_risk_pct")
SIZING = ("risk", "equal_weight")

# shared name -> each consumer's own name
ENGINE_RISK = {"max_positions": "max_concurrent_positions", "max_position_pct": "max_position_pct",
               "max_gross_exposure_pct": "max_total_exposure_pct", "max_open_risk_pct": "max_total_risk_pct",
               "max_strategy_exposure_pct": "max_strategy_exposure_pct", "max_strategy_risk_pct": "max_strategy_risk_pct",
               "max_order_value": "max_order_value"}
ENGINE_EXECUTION = {"sizing_risk_pct": "sizing_risk_pct"}
BROKER = {"max_positions": "max_open_positions", "max_gross_exposure_pct": "max_gross_exposure_pct",
          "max_open_risk_pct": "max_open_risk_pct", "max_risk_per_trade_pct": "max_risk_per_trade_pct",
          "min_cash_buffer_pct": "min_cash_buffer_pct", "account_drawdown_kill_pct": "max_drawdown_pct"}


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def load(base=config.CONFIG_DIR):
    doc = config.load(PATH, base)
    where = "config/" + PATH
    config.require(doc, ACCOUNT + ("sleeves",), where)
    for k in ACCOUNT:
        if not _num(doc[k]) or doc[k] <= 0:
            raise config.ConfigError("%s: %s must be a positive number, not %r" % (where, k, doc[k]))
    sl = doc["sleeves"]
    if not isinstance(sl, dict) or not sl:
        raise config.ConfigError("%s: sleeves must name at least one sleeve" % where)
    defaults, kinds, total, worst = [], {}, 0.0, 0.0
    for name, s in sl.items():
        w = "%s sleeve %s" % (where, name)
        config.require(s, SLEEVE, w)
        if s["sizing"] not in SIZING:
            raise config.ConfigError("%s: sizing must be one of %s" % (w, ", ".join(SIZING)))
        for k in SLEEVE:
            if k in ("kinds", "sizing"):
                continue
            v = s[k]
            if v is None and k in OPTIONAL:
                continue
            if not _num(v) or v <= 0:
                raise config.ConfigError("%s: %s must be a positive number%s, not %r"
                                         % (w, k, " or null" if k in OPTIONAL else "", v))
        if not float(s["max_positions"]).is_integer():
            raise config.ConfigError("%s: max_positions must be a whole number" % w)
        if s["sizing"] == "risk":
            for k in ("sizing_risk_pct", "max_risk_per_trade_pct"):
                if s[k] is None:
                    raise config.ConfigError("%s: sizing by risk needs %s" % (w, k))
            if s["sizing_risk_pct"] > s["max_risk_per_trade_pct"]:
                raise config.ConfigError("%s: sizing_risk_pct is above max_risk_per_trade_pct" % w)
        for kind in s["kinds"]:
            if kind in kinds:
                raise config.ConfigError("%s: kind %s is in sleeves %s and %s" % (where, kind, kinds[kind], name))
            kinds[kind] = name
        if s.get("default"):
            defaults.append(name)
        total += s["capital_pct"]
        worst += s["capital_pct"] * s["drawdown_pause_pct"] / 100.0
    if len(defaults) != 1:
        raise config.ConfigError("%s: exactly one sleeve must be the default, not %s" % (where, defaults or "none"))
    if abs(total - 100.0) > 1e-9:
        raise config.ConfigError("%s: the sleeves' capital_pct must add up to 100, not %s" % (where, total))
    if doc["account_drawdown_kill_pct"] + 1e-9 < worst:
        raise config.ConfigError("%s: account_drawdown_kill_pct %s would fire before the sleeves' own pauses (%.2f)"
                                 % (where, doc["account_drawdown_kill_pct"], worst))
    out = {k: doc[k] for k in ACCOUNT}
    out["sleeves"] = {n: {k: s[k] for k in SLEEVE} for n, s in sl.items()}
    out["default_sleeve"] = defaults[0]
    out["kind_sleeve"] = kinds
    return out


def _kind(strategy_id):
    """The research kind of a strategy id (the registry), or None for one that is not a research strategy."""
    if not strategy_id:
        return None
    try:
        from .strategy import registry
        return registry.get(str(strategy_id).split("@")[0]).definition.kind
    except Exception:
        return None


def sleeve_of(strategy_id, shared=None):
    shared = shared or load()
    return shared["kind_sleeve"].get(_kind(strategy_id), shared["default_sleeve"])


def sleeve(shared, name):
    """One sleeve's limits with the account-wide ones (its percentages are of its own capital)."""
    out = dict(shared["sleeves"][name])
    out.update({k: shared[k] for k in ACCOUNT})
    out["name"] = name
    return out


def _check_no_copy(section, names, where):
    clash = sorted(n for n in names if n in section)
    if clash:
        raise config.ConfigError("%s repeats %s: these are set only in config/%s" % (where, ", ".join(clash), PATH))
    return dict(section)


def engine_config(cfg, shared=None):
    """engine.json with the shared limits attached ("limits"), and its own limit names filled from the default sleeve
    (the one-pool values every reader that does not know about sleeves sees)."""
    shared = shared or load()
    cfg = dict(cfg)
    cfg["risk"] = _check_no_copy(cfg.get("risk", {}), ENGINE_RISK.values(), "config/engine/engine.json risk")
    cfg["execution"] = _check_no_copy(cfg.get("execution", {}), ENGINE_EXECUTION.values(),
                                      "config/engine/engine.json execution")
    d = sleeve(shared, shared["default_sleeve"])
    cfg["risk"].update({theirs: d[ours] for ours, theirs in ENGINE_RISK.items()})
    cfg["execution"].update({theirs: d[ours] for ours, theirs in ENGINE_EXECUTION.items()})
    cfg["limits"] = shared
    return cfg


def risk_limits(doc, shared=None):
    """limits.json with the shared limits attached ("limits") and its own names filled from the default sleeve."""
    shared = shared or load()
    out = _check_no_copy(doc, BROKER.values(), "config/risk/limits.json")
    d = sleeve(shared, shared["default_sleeve"])
    out.update({theirs: d[ours] for ours, theirs in BROKER.items()})
    out["limits"] = shared
    return out


def active_share(shared, name, active):
    """A sleeve's share of the book's capital: its capital_pct over the active sleeves' (it counts as active itself)."""
    names = set(active or ()) | {name}
    return shared["sleeves"][name]["capital_pct"] / sum(shared["sleeves"][n]["capital_pct"] for n in names)


def active_sleeves(strategy_ids, shared=None):
    shared = shared or load()
    return sorted({sleeve_of(sid, shared) for sid in strategy_ids})


def engine_limits(cfg, strategy_id):
    """-> (sleeve limits, the engine's risk limits under its own names, the sleeve's share of the book's capital).
    With no active sleeves on the config (cfg["limits_active"]): one pool, the default sleeve, the whole capital; the
    sleeve's "name" is then None (no sleeve filtering)."""
    shared = cfg["limits"]
    active = cfg.get("limits_active")
    if not active:
        s = sleeve(shared, shared["default_sleeve"])
        s["name"] = None
        return s, dict(cfg["risk"]), 1.0
    name = sleeve_of(strategy_id, shared)
    s = sleeve(shared, name)
    lim = dict(cfg["risk"])
    if name == shared["default_sleeve"]:
        # the config's own names hold the default sleeve's values, as loaded or as a caller has tightened them in process
        s.update({ours: cfg["risk"][theirs] for ours, theirs in ENGINE_RISK.items()})
        s.update({ours: cfg["execution"][theirs] for ours, theirs in ENGINE_EXECUTION.items()})
    else:
        lim.update({theirs: s[ours] for ours, theirs in ENGINE_RISK.items()})
    return s, lim, active_share(shared, name, active)


def broker_limits(doc, strategy_id):
    """-> (sleeve limits, the broker's limits for that sleeve under its own names, the sleeve's share of the capital).
    Requires the book's active sleeves (doc["active_sleeves"])."""
    shared = doc["limits"]
    name = sleeve_of(strategy_id, shared)
    s = sleeve(shared, name)
    lim = dict(doc)
    if name != shared["default_sleeve"]:     # the default sleeve's values are the doc's own names (see engine_limits)
        lim.update({theirs: s[ours] for ours, theirs in BROKER.items() if ours not in ACCOUNT})
    return s, lim, active_share(shared, name, doc.get("active_sleeves"))


def position_size(capital, entry, stop, s, max_order_qty=None):
    """Whole shares for one entry in sleeve `s` (sleeve(...)), `capital` being the SLEEVE's capital.
    risk:          sizing_risk_pct of it lost at the stop, capped by the position cap and the largest order
    equal_weight:  the position cap, capped by the largest order
    0 when nothing fits or a stop is not below the entry."""
    if not capital or capital <= 0 or not entry or entry <= 0:
        return 0
    if stop is not None and entry <= stop:
        return 0
    room = min(s["max_order_value"], capital * s["max_position_pct"] / 100.0)
    if s["sizing"] == "risk":
        if stop is None:
            return 0
        units = min(capital * s["sizing_risk_pct"] / 100.0 / (entry - stop), room / entry)
    else:
        units = room / entry
    units = int(units)
    return min(units, max_order_qty) if max_order_qty else units
