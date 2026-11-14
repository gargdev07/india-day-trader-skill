"""The order management system: one order per signal, an enforced state machine, and the paper broker as the venue.

    CREATED -> RISK_APPROVED -> SUBMITTED -> PARTIALLY_FILLED -> FILLED
       |            |              |-> CANCEL_PENDING -> CANCELLED
       '-> REJECTED '-> REJECTED   '-> REJECTED (after acceptance) / CANCELLED (expired, unfilled)
    and FAILED when the ledger cannot be written.

Every transition is a ledger record (engine_order_state) checked against models.TRANSITIONS before it is written: an
order never jumps a state. Fills come only from the broker (its "fill" events are the single source of filled quantity,
price, cash and positions); sync() turns what the broker did into transitions, so a fill updates a position exactly once.
"""

import logging

from ..paper.broker import LedgerUnavailable
from ..paper.models import Instrument, OrderRequest
from . import models as MD

log = logging.getLogger("india_quant.engine")


class OMS:
    def __init__(self, broker, state, record):
        """record(now, kind, **payload) writes an engine record and applies it to state."""
        self.broker, self.state, self.record = broker, state, record

    # ---------------------------------------------------------------- transitions

    def _to(self, now, order, new, reason="", **extra):
        old = order.state
        MD.check_transition(old, new)
        self.record(now, "engine_order_state", order_id=order.order_id, frm=old, to=new, reason=reason, **extra)
        log.info("order %s %s -> %s: %s", order.order_id, old, new, reason)

    def create(self, now, signal, qty, ref_price=None, position_id=None, condition=None):
        """-> the order for this signal (an existing one when the signal was already turned into an order)."""
        oid = MD.order_id_for(signal.signal_id)
        if oid in self.state.orders:
            return self.state.orders[oid], False
        self.record(now, "engine_order_created", order_id=oid, signal_id=signal.signal_id, strategy=signal.strategy,
                    instrument_id=signal.instrument_id, side=signal.side, qty=qty, order_type=signal.order_type,
                    product=signal.product, limit_price=signal.limit_price, stop_loss=signal.stop_loss, test=signal.test,
                    role=signal.role, ref_price=ref_price, trigger=signal.trigger, position_id=position_id, condition=condition)
        return self.state.orders[oid], True

    def approve(self, now, order, layer_reasons):
        self._to(now, order, MD.RISK_APPROVED, "passed the engine risk gate", checks=layer_reasons)

    def reject(self, now, order, reasons, stage):
        self._to(now, order, MD.REJECTED, "%s: %s" % (stage, "; ".join(reasons)), reasons=reasons)

    def fail(self, now, order, why):
        try:
            self._to(now, order, MD.FAILED, why)
        except LedgerUnavailable:
            log.error("order %s failed and could not be recorded: %s", order.order_id, why)

    # ---------------------------------------------------------------- the venue

    def request(self, order, instrument):
        return OrderRequest(client_order_id=order.order_id, instrument=instrument, side=order.side, qty=order.qty,
                            order_type=order.order_type, product=order.product, price=order.limit_price, trigger=order.trigger,
                            stop_loss=order.stop_loss, strategy=order.strategy,
                            reason=("exit %s of %s" % (order.condition, order.position_id)) if order.role == "exit"
                            else "signal %s" % order.signal_id)

    def submit(self, now, order, instrument):
        """RISK_APPROVED -> SUBMITTED (the broker accepted it, after its own portfolio risk checks) or REJECTED. Idempotent:
        the broker refuses a client order id it has seen, and an order it already accepted is only reconciled."""
        if order.state != MD.RISK_APPROVED:
            return order.state
        if order.order_id in self.broker.state.orders:            # accepted before a crash: reconcile, do not resend
            self._to(now, order, MD.SUBMITTED, "already accepted by the broker (recovered)")
            return self.sync_one(now, order)
        res = self.broker.submit(self.request(order, instrument), now)
        if res.status == "ACCEPTED":
            self.record(now, "engine_risk_decision", order_id=order.order_id, layer="broker", approved=True, reasons=[],
                        strategy=order.strategy, test=order.test)
            self._to(now, order, MD.SUBMITTED, "accepted by the paper broker")
        elif res.status == "REJECTED":
            if any("ledger cannot be written" in r for r in res.reasons):
                self.fail(now, order, "; ".join(res.reasons))
            else:
                self.record(now, "engine_risk_decision", order_id=order.order_id, layer="broker", approved=False,
                            reasons=res.reasons, strategy=order.strategy, test=order.test)
                self.reject(now, order, res.reasons, "broker risk")
        else:                                                      # DUPLICATE: the broker already decided this id
            self.sync_one(now, order)
        return order.state

    def cancel(self, now, order, reason):
        """Working -> CANCEL_PENDING -> CANCELLED (what filled before the cancel stays filled). Not yet sent -> CANCELLED."""
        if order.state in (MD.CREATED, MD.RISK_APPROVED):
            self._to(now, order, MD.CANCELLED, reason)
            return True
        if order.state not in (MD.SUBMITTED, MD.PARTIALLY_FILLED):
            return False
        self._to(now, order, MD.CANCEL_PENDING, reason)
        self.broker.cancel(order.order_id, now, reason)
        self.sync_one(now, order)
        return True

    def modify(self, now, order, qty=None, price=None, trigger=None):
        """Change a working order at the broker (it loses its queue place). -> reasons, empty when done."""
        if order.state not in (MD.SUBMITTED, MD.PARTIALLY_FILLED):
            return ["order %s is %s: only a working order can be modified" % (order.order_id, order.state)]
        reasons = self.broker.modify(order.order_id, now, qty=qty, price=price, trigger=trigger)
        if not reasons:
            self.record(now, "engine_order_modified", order_id=order.order_id, qty=qty, price=price, trigger=trigger)
        return reasons

    # ---------------------------------------------------------------- broker -> transitions

    def sync_one(self, now, order):
        b = self.broker.state.orders.get(order.order_id)
        if b is None:
            rejected = self.broker.state.rejected.get(order.order_id)
            if rejected and order.state not in MD.TERMINAL:
                self.reject(now, order, rejected, "broker")
            return order.state
        filled, status = b["filled"], b["status"]
        avg = round(b["value"] / filled, 4) if filled else None
        if filled > order.filled and order.state not in MD.TERMINAL:
            new = MD.FILLED if filled >= order.qty else MD.PARTIALLY_FILLED
            if order.state in (MD.CREATED, MD.RISK_APPROVED):
                self._to(now, order, MD.SUBMITTED, "accepted by the paper broker (recovered)")
            self._to(now, order, new, "%d of %d filled at an average %s" % (filled, order.qty, avg), filled=filled, avg_price=avg)
        if order.state in MD.TERMINAL:
            return order.state
        if status == "CANCELLED":
            self._to(now, order, MD.CANCELLED, "cancelled at the broker (%d of %d filled)" % (filled, order.qty))
        elif status == "EXPIRED":
            if order.state != MD.CANCEL_PENDING:
                self._to(now, order, MD.CANCEL_PENDING, "the broker expired it")
            self._to(now, order, MD.CANCELLED, "expired unfilled (%d of %d filled)" % (filled, order.qty))
        elif status == "REJECTED":
            self.reject(now, order, self.broker.state.rejected.get(order.order_id, ["rejected after acceptance"]), "venue")
        return order.state

    def sync(self, now):
        for o in list(self.state.orders.values()):
            if o.state not in MD.TERMINAL:
                self.sync_one(now, o)


def instrument_for(instrument_id, sector):
    """Cash instruments only in this phase (the engine's eligibility gate refuses other kinds)."""
    return Instrument(instrument_id, "cash", sector=sector)
