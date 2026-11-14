"""The engine's state, rebuilt from the paper broker's ledger.

The engine writes its own records as ledger events whose kind starts with "engine_" (the broker's State ignores them).
Market events, signals, risk decisions, orders and every order transition, strategy switches, runtime errors and starts
and stops all sit in the same append-only, hash-chained ledger as the broker's orders, fills, cash and kill switch. A
restart replays one ledger, so engine and broker can never be restored to different moments.
"""

from . import models as MD

PREFIX = "engine_"


class EngineState:
    def __init__(self):
        self.events = {}            # event_id -> {instrument_id, ts, kind, price}
        self.last_ts = {}           # instrument_id -> last accepted event ts (iso)
        self.rejected_events = 0
        self.signals = {}           # signal_id -> signal dict
        self.suppressed = []        # [{strategy, instrument_id, reason, event_id}] (most recent last)
        self.orders = {}            # order_id -> MD.Order
        self.decisions = []         # risk decisions
        self.disabled = {}          # strategy -> reason
        self.errors = []
        self.runs = []
        self.managed = {}           # position_id -> exit management record (exits.py)
        self.sessions = {}          # forward session date -> report summary (sessions.py)
        self.recoveries = []
        self.activation = {}        # strategy -> last recorded activation answer
        self.session_failures = {}  # session -> failures
        self.incomplete = {}        # event_id -> stages done, for a received event whose processing has not completed

    def apply(self, e):
        k = e["kind"]
        if not k.startswith(PREFIX):
            return
        fn = getattr(self, "_on_" + k[len(PREFIX):], None)
        if fn:
            fn(e["payload"], e["at"])

    def _on_market_event(self, p, at):
        self.events[p["event_id"]] = p
        self.last_ts[p["instrument_id"]] = p["ts"]
        if p.get("tracked"):          # received; complete only at its engine_market_event_done (older records: complete)
            self.incomplete[p["event_id"]] = set()

    def _on_event_stage(self, p, at):
        if p["event_id"] in self.incomplete:
            self.incomplete[p["event_id"]].add(p["stage"])

    def _on_market_event_done(self, p, at):
        self.incomplete.pop(p["event_id"], None)

    def _on_event_rejected(self, p, at):
        self.rejected_events += 1

    def _on_signal(self, p, at):
        self.signals[p["signal_id"]] = dict(p, recorded_at=at)

    def _on_signal_suppressed(self, p, at):
        self.suppressed.append(dict(p, at=at))
        del self.suppressed[:-500]

    def _on_order_created(self, p, at):
        o = MD.Order(order_id=p["order_id"], signal_id=p["signal_id"], strategy=p["strategy"], instrument_id=p["instrument_id"],
                     side=p["side"], qty=p["qty"], order_type=p["order_type"], product=p["product"], created_at=at,
                     limit_price=p.get("limit_price"), stop_loss=p.get("stop_loss"), test=p.get("test", False),
                     role=p.get("role", "entry"), ref_price=p.get("ref_price"), trigger=p.get("trigger"),
                     position_id=p.get("position_id"), condition=p.get("condition"))
        o.history.append({"at": at, "state": MD.CREATED, "reason": "from signal %s" % p["signal_id"]})
        self.orders[o.order_id] = o

    def _on_order_state(self, p, at):
        o = self.orders[p["order_id"]]
        o.state = p["to"]
        if p.get("filled") is not None:
            o.filled = p["filled"]
        if p.get("avg_price") is not None:
            o.avg_price = p["avg_price"]
        if p.get("reasons"):
            o.reasons = list(p["reasons"])
        o.history.append({"at": at, "state": p["to"], "reason": p.get("reason", "")})

    def _on_risk_decision(self, p, at):
        self.decisions.append(dict(p, at=at))

    def _on_strategy_disabled(self, p, at):
        self.disabled[p["strategy"]] = p["reason"]

    def _on_strategy_enabled(self, p, at):
        self.disabled.pop(p["strategy"], None)

    def _on_error(self, p, at):
        self.errors.append(dict(p, at=at))

    def _on_order_modified(self, p, at):
        o = self.orders.get(p["order_id"])
        if o is not None:
            for k in ("qty", "trigger", "stop_loss"):
                if p.get(k) is not None:
                    setattr(o, k, p[k])
            if p.get("price") is not None:
                o.limit_price = p["price"]

    def _on_exit_policy(self, p, at):
        self.managed[p["position_id"]] = dict(p, opened_at=p.get("opened_at", at), status="active", actions=[], alerts=[])

    def _on_exit_update(self, p, at):
        m = self.managed[p["position_id"]]
        for k, v in p.items():
            if k != "position_id":
                m[k] = v

    def _on_exit_order(self, p, at):
        self.managed[p["position_id"]]["actions"].append(dict(p, at=at))

    def _on_exit_alert(self, p, at):
        self.managed[p["position_id"]]["alerts"].append(dict(p, at=at))

    def _on_exit_closed(self, p, at):
        m = self.managed[p["position_id"]]
        m.update(status="closed", closed_at=at, close_reason=p["reason"])

    def _on_strategy_activation(self, p, at):
        self.activation[p["strategy"]] = dict(p, at=at)

    def _on_recovery(self, p, at):
        self.recoveries.append(dict(p, at=at))

    def _on_session_failed(self, p, at):
        self.session_failures[p["date"]] = self.session_failures.get(p["date"], 0) + 1

    def _on_session_done(self, p, at):
        self.sessions[p["date"]] = dict(p, at=at)

    def _on_started(self, p, at):
        self.runs.append(dict(p, at=at, stopped=None))

    def _on_stopped(self, p, at):
        if self.runs:
            self.runs[-1]["stopped"] = dict(p, at=at)

    # ---------------------------------------------------------------- views

    def active_managed(self, instrument_id=None):
        return [m for m in self.managed.values() if m["status"] == "active" and (instrument_id is None or m["instrument_id"] == instrument_id)]

    def open_orders(self):
        return [o for o in self.orders.values() if o.state not in MD.TERMINAL]

    def strategy_orders(self, strategy, instrument_id=None):
        return [o for o in self.orders.values() if o.strategy == strategy and (instrument_id is None or o.instrument_id == instrument_id)]
