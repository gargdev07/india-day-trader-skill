"""Broker-neutral order interfaces (design for broker-connected execution; nothing here sends anything).

The rules every adapter follows:
  * An accepted request is NOT a fill. submit() returns an Ack (accepted / rejected / unknown / dry_run); the position
    changes only from a fill: an order-stream update with a larger filled quantity, or a trade-book row.
  * A timeout, a 5xx or a dropped connection on submit is UNKNOWN, never "not placed": the order is looked up by its
    client tag in the broker's order book before anything is sent again (resolve_unknown), and an unknown order blocks
    new risk on its instrument until resolved.
  * Every request carries a deterministic client tag derived from the engine's order id: the same order is the same tag,
    however often a restart replays it.
  * Broker positions are the truth: reconcile() compares them with the paper ledger's, and any difference halts new risk.
  * live trading stays locked (india_quant.safety.LIVE_TRADING_ENABLED = False): no router in this repository transmits.
"""

import hashlib
from dataclasses import asdict, dataclass, field, replace
from typing import Dict, List, Optional

ACCEPTED, REJECTED, UNKNOWN, DRY_RUN = "accepted", "rejected", "unknown", "dry_run"
WORKING, FILLED, PARTIALLY_FILLED, CANCELLED = "working", "filled", "partially_filled", "cancelled"


def client_tag(order_id):
    """A short deterministic tag for the broker (its length and characters are kept conservative: 16 hex characters
    after "IQ"): the same engine order is the same tag on every replay or restart."""
    return "IQ" + hashlib.sha256(order_id.encode()).hexdigest()[:16]


@dataclass(frozen=True)
class OrderRequest:
    order_id: str                   # the engine's order id (the tag is derived from it)
    symbol: str                     # the broker's trading symbol, e.g. RELIANCE-EQ
    segment: str                    # nse_cm, nse_fo, ...
    side: str                       # BUY / SELL
    qty: int
    order_type: str                 # MARKET, LIMIT, STOP (stop-market), STOP_LIMIT
    product: str                    # CNC, MIS, NRML
    price: Optional[float] = None
    trigger: Optional[float] = None
    validity: str = "DAY"
    ltp: Optional[float] = None     # the last price, for a marketable limit with protection
    token: Optional[str] = None     # the broker's instrument token (Kotak: pSymbol); modify needs it
    lot_size: Optional[int] = None  # the instrument's lot (cash equity: 1); the quantity must be a whole number of lots
    freeze_qty: Optional[int] = None  # the exchange's per-order freeze quantity, when known: a larger order is refused
    tick: Optional[float] = None    # the instrument's own tick (scrip master), when known; else NSE's price-band tick

    @property
    def tag(self):
        return client_tag(self.order_id)


@dataclass
class Ack:
    status: str                     # accepted / rejected / unknown / dry_run: never "filled"
    tag: str
    broker_order_id: Optional[str] = None
    code: Optional[str] = None
    message: str = ""
    request: Optional[dict] = None


@dataclass
class BrokerOrderEvent:
    broker_order_id: str
    status: str                     # working / partially_filled / filled / rejected / cancelled / unknown
    filled_qty: int
    qty: Optional[int] = None
    avg_price: Optional[float] = None
    tag: Optional[str] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    raw_status: Optional[str] = None
    reason: Optional[str] = None
    update_key: Optional[str] = None
    raw: dict = field(default_factory=dict)


class OrderRouter:
    def submit(self, req: OrderRequest) -> Ack:
        raise NotImplementedError

    def modify(self, broker_order_id, req: OrderRequest) -> Ack:
        raise NotImplementedError

    def cancel(self, broker_order_id, req: Optional[OrderRequest] = None) -> Ack:
        raise NotImplementedError


class PortfolioProvider:
    def orders(self) -> List[BrokerOrderEvent]:
        raise NotImplementedError

    def positions(self) -> Dict[str, int]:
        raise NotImplementedError


def resolve_unknown(tag, order_book):
    """Return an unambiguous tagged match. Use lookup_unknown for resend decisions."""
    hits = [o for o in order_book if o.tag == tag]
    return hits[-1] if hits and len({o.broker_order_id for o in hits}) == 1 else None


FOUND, ABSENT, AMBIGUOUS = "found", "absent", "ambiguous"


def lookup_unknown(req, order_book, tag_verified=False):
    """The decision after a timeout / 5xx / dropped connection on submit, from an order book fetched AFTER it.

    -> (FOUND, event) when a single broker order carries the tag
       (AMBIGUOUS, candidates) when the order is missing or has conflicting matches

    An empty snapshot cannot prove a timed-out request failed. It may be stale or predate the broker's acceptance.
    An unverified tag also requires surfacing orders that match the symbol, side and quantity."""
    if order_book is None:
        return AMBIGUOUS, []                                            # no book: nothing is known
    tagged = [o for o in order_book if o.tag == req.tag]
    if len({o.broker_order_id for o in tagged}) > 1:
        return AMBIGUOUS, tagged
    if tagged:
        if any(not o.broker_order_id or o.broker_order_id == "None"
               or o.symbol not in (None, req.symbol) or o.side not in (None, req.side)
               or o.qty not in (None, req.qty) for o in tagged):
            return AMBIGUOUS, tagged
        known = {}
        for event in tagged:
            _, latest = apply_update(known, event)
        return FOUND, latest
    if tag_verified:
        return AMBIGUOUS, []
    cands = [o for o in order_book if o.tag != req.tag and (o.symbol in (None, req.symbol))
             and (o.side in (None, req.side)) and (o.qty in (None, req.qty))]
    return AMBIGUOUS, cands


def apply_update(known, ev):
    """Order-stream updates are idempotent: -> (fill quantity this update adds, the order's new state). A repeated or
    older update adds nothing; a late fill after a cancel request still counts (the exchange filled it)."""
    prev = known.get(ev.broker_order_id)
    if prev is not None and ev.update_key is not None and ev.update_key == prev.update_key:
        return 0, prev
    add = max(0, ev.filled_qty - (prev.filled_qty if prev else 0))
    if prev is not None and ev.filled_qty < prev.filled_qty:            # an older update arriving late
        return 0, prev
    if prev is not None and prev.status in (FILLED, CANCELLED, REJECTED):
        if ev.status in (WORKING, PARTIALLY_FILLED, UNKNOWN):
            if not add:
                return 0, prev
            qty = ev.qty if ev.qty is not None else prev.qty
            terminal = FILLED if qty is not None and ev.filled_qty == qty else prev.status
            ev = replace(ev, status=terminal)
        elif not add and prev.status == FILLED and ev.status != FILLED:
            return 0, prev
    known[ev.broker_order_id] = ev
    return add, ev


def reconcile(paper_positions, broker_positions):
    """{symbol: qty} vs {symbol: qty} -> differences (empty when they agree). Any difference halts new risk."""
    out = []
    for s in sorted(set(paper_positions) | set(broker_positions)):
        a, b = paper_positions.get(s, 0), broker_positions.get(s, 0)
        if a != b:
            out.append({"symbol": s, "paper": a, "broker": b})
    return out


def as_dict(x):
    return asdict(x)
