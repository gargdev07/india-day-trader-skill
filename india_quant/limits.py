"""The account's sizing and portfolio limits: ONE file, config/limits/portfolio.json (fix plan B2).

Before this, the research backtest, the daily engine and the paper broker each had their own numbers (1 % risk and a 75 %
position cap in research; 0.5 % risk, 20 % positions and 5 positions live), so a backtest measured a strategy the live
engine could not run. Now:

  * load()                 the shared limits, validated
  * engine_config(cfg)     config/engine/engine.json with its "risk" and "execution" filled from them
  * risk_limits(doc)       config/risk/limits.json with its portfolio keys filled from them
  * position_size(...)     the one sizing rule: sizing_risk_pct of capital lost at the stop, capped by the largest order
                           and the position cap, and by the engine's largest quantity. Only ever smaller than the risk size.

engine.json and limits.json must not repeat a shared key: a copy that could drift is refused at load time.
"""

from . import config

PATH = "limits/portfolio.json"
KEYS = ("max_positions", "max_position_pct", "max_gross_exposure_pct", "sizing_risk_pct", "max_risk_per_trade_pct",
        "max_open_risk_pct", "max_strategy_exposure_pct", "max_strategy_risk_pct", "max_order_value", "min_cash_buffer_pct")

# shared key -> the name each consumer already uses (their code is unchanged)
ENGINE_RISK = {"max_positions": "max_concurrent_positions", "max_position_pct": "max_position_pct",
               "max_gross_exposure_pct": "max_total_exposure_pct", "max_open_risk_pct": "max_total_risk_pct",
               "max_strategy_exposure_pct": "max_strategy_exposure_pct", "max_strategy_risk_pct": "max_strategy_risk_pct",
               "max_order_value": "max_order_value"}
ENGINE_EXECUTION = {"sizing_risk_pct": "sizing_risk_pct"}
BROKER = {"max_positions": "max_open_positions", "max_gross_exposure_pct": "max_gross_exposure_pct",
          "max_open_risk_pct": "max_open_risk_pct", "max_risk_per_trade_pct": "max_risk_per_trade_pct",
          "min_cash_buffer_pct": "min_cash_buffer_pct"}


def load(base=config.CONFIG_DIR):
    doc = config.load(PATH, base)
    config.require(doc, KEYS, "config/" + PATH)
    for k in KEYS:
        v = doc[k]
        if not isinstance(v, (int, float)) or isinstance(v, bool) or v <= 0:
            raise config.ConfigError("config/%s: %s must be a positive number, not %r" % (PATH, k, v))
    if doc["sizing_risk_pct"] > doc["max_risk_per_trade_pct"]:
        raise config.ConfigError("config/%s: sizing_risk_pct %s is above max_risk_per_trade_pct %s"
                                 % (PATH, doc["sizing_risk_pct"], doc["max_risk_per_trade_pct"]))
    if not float(doc["max_positions"]).is_integer():
        raise config.ConfigError("config/%s: max_positions must be a whole number" % PATH)
    return {k: doc[k] for k in KEYS}


def _fill(section, mapping, shared, where):
    clash = sorted(name for name in mapping.values() if name in section)
    if clash:
        raise config.ConfigError("%s repeats %s: these are set only in config/%s" % (where, ", ".join(clash), PATH))
    out = dict(section)
    out.update({name: shared[key] for key, name in mapping.items()})
    return out


def engine_config(cfg, shared=None):
    shared = shared or load()
    cfg = dict(cfg)
    cfg["risk"] = _fill(cfg.get("risk", {}), ENGINE_RISK, shared, "config/engine/engine.json risk")
    cfg["execution"] = _fill(cfg.get("execution", {}), ENGINE_EXECUTION, shared, "config/engine/engine.json execution")
    return cfg


def risk_limits(doc, shared=None):
    return _fill(doc, BROKER, shared or load(), "config/risk/limits.json")


def position_size(capital, entry, stop, shared, max_order_qty=None):
    """Whole shares: sizing_risk_pct of capital lost at the stop, capped by the largest order, the position cap and the
    largest quantity. 0 when nothing fits or the stop is not below the entry."""
    from .risk import engine as RE
    if not capital or capital <= 0 or stop is None or not entry or entry <= stop:
        return 0
    room = min(shared["max_order_value"], capital * shared["max_position_pct"] / 100.0)
    units = RE.size_by_risk(capital, shared["sizing_risk_pct"], entry, stop, max_notional=room)
    return min(units, max_order_qty) if max_order_qty else units
