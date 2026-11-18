"""The strategy runtime: which strategies run, and what each says about an incoming market event.

Two kinds, both producing models.Signal and nothing else (a strategy never places an order, sizes past the engine's
limits or touches the broker):

  test_threshold   the engine's own TEST strategy (models.Signal.test = True). A fixed, deterministic rule on configured
                   test instruments, for exercising the engine. It has no research record, is never profitable or
                   approved by definition, and its records, signal ids (TEST-...) and orders are all marked test.
  registry         a research strategy from india_quant.strategy.registry, loaded only when its status is in
                   "registry_statuses" (PAPER_APPROVED / PAPER_ACTIVE). None has that status today, so none loads.
                   Per-stock daily strategies are evaluated on CLOSE events (a completed bar) from the bar history the
                   engine is given; the research engine's own prepare / signal_at / exit_plan decide, unchanged.

Each evaluation returns (signals, notes): notes say why a strategy declined to signal (already holding, order working,
...); the engine records them, so every decision has a reason on the ledger.
"""

import logging

from ..strategy import registry
from . import warmup as W
from .models import Signal

log = logging.getLogger("india_quant.engine")


class Context:
    """What a strategy may know: its own holdings and working orders, per instrument."""

    def __init__(self, engine):
        self.e = engine

    def held(self, strategy, instrument_id):
        pos = self.e.broker.state.positions.get(instrument_id)
        if not pos or not pos["qty"] or pos.get("strategy") != strategy:
            return 0
        return pos["qty"]

    def working(self, strategy, instrument_id):
        """Its entry orders still working (exits belong to the exit manager and never block a strategy decision)."""
        return [o for o in self.e.state.open_orders() if o.strategy == strategy and o.instrument_id == instrument_id and o.role == "entry"]


class ThresholdTestStrategy:
    """TEST ONLY: buy `qty` when flat and the price is at or above `buy_at_or_above`; sell everything held when it is at or
    below `sell_at_or_below`. Stop `stop_pct` below the entry price. Optional LIMIT entries at the event price."""

    test = True

    def __init__(self, cfg):
        self.id = cfg["id"]
        self.cfg = cfg
        self.p = cfg["params"]

    def evaluate(self, ev, ctx):
        if ev.instrument_id not in self.cfg["instruments"]:
            return [], []
        held, working = ctx.held(self.id, ev.instrument_id), ctx.working(self.id, ev.instrument_id)
        p = self.p
        if working:
            return [], ["%s: order %s still %s" % (ev.instrument_id, working[0].order_id, working[0].state)]
        if held <= 0 and ev.price >= p["buy_at_or_above"]:
            otype = p.get("order_type", "MARKET")
            return [Signal(self.id, ev.instrument_id, "BUY", ev.event_id, ev.ts,
                           "price %.2f at or above %.2f while flat" % (ev.price, p["buy_at_or_above"]),
                           stop_loss=round(ev.price * (1 - p["stop_pct"] / 100.0), 2), qty=p["qty"], order_type=otype,
                           limit_price=round(ev.price, 2) if otype == "LIMIT" else None, product=p.get("product", "CNC"),
                           test=True, sector=self.cfg.get("sector"), exit_spec=self.cfg.get("exits"))], []
        if held > 0 and ev.price <= p["sell_at_or_below"]:
            return [Signal(self.id, ev.instrument_id, "SELL", ev.event_id, ev.ts,
                           "price %.2f at or below %.2f while holding %d" % (ev.price, p["sell_at_or_below"], held),
                           qty=held, product=p.get("product", "CNC"), test=True, sector=self.cfg.get("sector"))], []
        if held > 0 and ev.price >= p["buy_at_or_above"]:
            return [], ["%s: already holding %d" % (ev.instrument_id, held)]
        return [], []


class RegistryDailyStrategy:
    """A research per-stock daily strategy on completed bars (CLOSE or BAR). bars: {symbol: [bar dicts as the research
    engine uses]}; the forward runtime sets them, and the context, before each session to exactly what shadow evaluation
    reads (warmup.py: development warm-up + forward bars adjusted as of the session, the Nifty market filter, industry
    labels), and both paths evaluate with warmup.evaluate_per_stock. A session whose bar is not in the history yet is
    appended from the event. A look-back that is not fully available, or that crosses the holdout gap, is NOT evaluated:
    the decision is deferred and said, never a signal on a misleading history. Entries carry the strategy's own exit plan
    (stop distance, target in R, holding period) as their exit_spec, and exit_due() applies its exit rule on each
    completed bar: the exit manager (exits.py) acts on both."""
    OWN_EXITS = True          # every entry carries the research exit_plan as its exit_spec

    test = False

    def __init__(self, cfg, impl, bars=None, context=None, forward_from=None):
        self.id = cfg["id"]
        self.cfg = cfg
        self.impl = impl
        self.bars = {k: list(v) for k, v in (bars or {}).items()}
        self.context = context or {}
        self.forward_from = forward_from or W.periods()["forward_from"]
        self.seen = {}                 # instrument -> (session, event id) last evaluated
        self.noted = {}                # (session, reason) -> True: a deferral is said once per session, not per instrument

    COMPLETED = ("CLOSE", "BAR")       # a completed session: the CLOSE print (phase 1) or the daily BAR (the forward runtime)

    def _observe(self, ev):
        """This session's completed bar joins the history, once (whichever of exit_due and evaluate comes first)."""
        hist = self.bars.setdefault(ev.instrument_id, [])
        d = ev.ts.date()
        if not hist or hist[-1]["d"] < d:
            hist.append({"d": d, "o": ev.open or ev.price, "h": ev.high or ev.price, "l": ev.low or ev.price, "c": ev.price,
                         "v": ev.volume or 0, "u": True, "rank": None})
        return hist

    def evaluate(self, ev, ctx):
        if ev.kind not in self.COMPLETED:
            return [], []
        d = ev.ts.date()
        seen = self.seen.get(ev.instrument_id)
        if seen is not None and seen[0] == d and seen[1] != ev.event_id:
            return [], []              # the same session in its other representation (CLOSE and BAR): evaluated once
        self.seen[ev.instrument_id] = (d, ev.event_id)
        hist = self._observe(ev)
        if ctx.held(self.id, ev.instrument_id) or ctx.working(self.id, ev.instrument_id):
            return [], ["%s: already holding or ordering" % ev.instrument_id]
        x = W.evaluate_per_stock(self.impl, hist, d, self.context, self.forward_from, evaluate_gap=False)
        if x["status"] in ("insufficient", "deferred_gap"):
            why = ("look-back of %d sessions not available (%d bars)" % (x["req"], x["have"]) if x["status"] == "insufficient"
                   else "%s of %d sessions crosses the holdout gap (%d of %d forward sessions)" % (
                       x.get("what", "look-back"), x["req"], x["forward_bars"], x["forward_bars_needed"]))
            key = (d, x["status"])
            if key in self.noted:
                return [], []
            self.noted = {key: True}
            return [], ["%s and later instruments this session: %s: evaluation deferred" % (ev.instrument_id, why)]
        if x["status"] != "evaluated" or x["signal"] is None:
            return [], []
        sig, plan = x["signal"], x["plan"]
        stop = round(ev.price - plan.stop_distance, 2)
        target_r, max_bars = getattr(plan, "target_r", None), getattr(plan, "max_bars", None)
        spec = {"stop_distance": plan.stop_distance, "target_distance": target_r * plan.stop_distance if target_r else None,
                "max_hold_sessions": max_bars, "signal_date": d.isoformat(), "rule": "research exit_plan"}
        return [Signal(self.id, ev.instrument_id, "BUY", ev.event_id, ev.ts, "registry: %s" % sig.reason, stop_loss=stop,
                       product="CNC", sector=self.cfg.get("sector") or ev.sector, exit_spec=spec)], []

    def exit_due(self, m, ev):
        """The research strategy's own exit rule (exit_fn) at a completed bar, judged on the plan made at the signal bar."""
        if ev.kind not in self.COMPLETED or not m.get("signal_date"):
            return False
        hist = self._observe(ev)       # the exit manager runs before the strategies: the bar may not be in the history yet
        if hist[-1]["d"] != ev.ts.date():
            return False
        return W.exit_rule_due(self.impl, hist, m["signal_date"], self.context)      # shared with shadow evaluation


def load(cfg, status_fn=None, histories=None, disabled=None):
    """-> {strategy id: strategy}. Test strategies only when the configuration allows them; registry strategies only with
    an allowed status (so a rejected strategy can never trade here)."""
    out = {}
    status_fn = status_fn or registry.status
    for s in cfg["strategies"]:
        if not s.get("enabled", True):
            continue
        if s["type"] == "test_threshold":
            if not cfg["risk"]["allow_test_strategy"]:
                log.info("test strategy %s not loaded: allow_test_strategy is false", s["id"])
                continue
            out[s["id"]] = ThresholdTestStrategy(s)
    from . import activation
    table = activation.evaluate(cfg, disabled, status_fn)
    for key in registry.keys():
        impl = registry.REGISTRY[key]()
        d = impl.definition
        if not table.get(d.id, {}).get("active"):            # the activation gate: approved AND paper-enabled AND tradable
            continue
        out[d.id] = RegistryDailyStrategy({"id": d.id, "instruments": None}, impl, (histories or {}).get(d.id))
    return out


def status_of(strategies, registry_status=None):
    """The broker's strategy_status function: the engine's test strategies report ENGINE_TEST, everything else its registry status."""
    registry_status = registry_status or registry.status

    def fn(sid):
        s = strategies.get(sid)
        if s is not None and s.test:
            return "ENGINE_TEST"
        return registry_status(sid)
    return fn
