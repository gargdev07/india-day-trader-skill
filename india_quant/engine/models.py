"""Typed records of the engine: market events, signals and the order state machine."""

import datetime as _dt
import hashlib
from dataclasses import asdict, dataclass, field
from typing import Optional

EVENT_KINDS = ("QUOTE", "OPEN", "CLOSE", "BAR")   # a print; the opening print; the completed bar as a print; the completed
                                                 # daily bar executed with the daily-bar model (ohlc.py, bars.py)
SOURCES = ("controlled", "replay", "spool", "live")


@dataclass(frozen=True)
class MarketEvent:
    """One observation of one instrument. ts is when the market printed it (aware). volume is the session's traded
    units up to ts when known (a CLOSE carries the whole session's); None means unknown, and an unknown volume never fills."""
    event_id: str
    source: str
    instrument_id: str
    kind: str
    ts: _dt.datetime
    price: float
    volume: Optional[int] = None
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    sector: Optional[str] = None

    def problem(self):
        """Why this event cannot be used, or None."""
        if not self.event_id:
            return "no event id"
        if self.source not in SOURCES:
            return "unknown source %r" % (self.source,)
        if not self.instrument_id:
            return "no instrument"
        if self.kind not in EVENT_KINDS:
            return "unknown event kind %r" % (self.kind,)
        if not isinstance(self.ts, _dt.datetime) or self.ts.tzinfo is None:
            return "no aware timestamp"
        if not isinstance(self.price, (int, float)) or not self.price > 0 or self.price != self.price:
            return "price %r" % (self.price,)
        if self.volume is not None and (not isinstance(self.volume, int) or self.volume < 0):
            return "volume %r" % (self.volume,)
        for name in ("open", "high", "low"):
            v = getattr(self, name)
            if v is not None and not v > 0:
                return "%s %r" % (name, v)
        if self.high is not None and self.low is not None and not (self.low <= self.price <= self.high):
            return "price outside the bar's range"
        if self.kind == "BAR":
            from .ohlc import bar_problem
            return bar_problem(self.open, self.high, self.low, self.price)
        return None

    def to_dict(self):
        d = asdict(self)
        d["ts"] = self.ts.isoformat()
        return d

    @staticmethod
    def from_dict(d):
        d = dict(d)
        d["ts"] = _dt.datetime.fromisoformat(d["ts"])
        return MarketEvent(**d)


@dataclass(frozen=True)
class Signal:
    """A strategy's wish to trade. qty None: the engine sizes it. test: from the engine test strategy, never a research result."""
    strategy: str
    instrument_id: str
    side: str
    event_id: str
    ts: _dt.datetime
    reason: str
    stop_loss: Optional[float] = None
    qty: Optional[int] = None
    order_type: str = "MARKET"
    limit_price: Optional[float] = None
    product: str = "CNC"
    test: bool = False
    sector: Optional[str] = None
    trigger: Optional[float] = None       # STOP orders: the protective level
    role: str = "entry"                   # entry, or exit (from the exit manager: never counted as new risk)
    exit_spec: Optional[dict] = None      # how the position this entry opens is managed (exits.py)

    @property
    def signal_id(self):
        """Deterministic: the same strategy, instrument, side and triggering event is the same signal, however often replayed."""
        key = "|".join((self.strategy, self.instrument_id, self.side, self.event_id))
        return ("TEST-" if self.test else "SIG-") + hashlib.sha256(key.encode()).hexdigest()[:16]

    def to_dict(self):
        d = asdict(self)
        d["ts"] = self.ts.isoformat()
        d["signal_id"] = self.signal_id
        return d


# ---------------------------------------------------------------- orders

CREATED, RISK_APPROVED, REJECTED, SUBMITTED = "CREATED", "RISK_APPROVED", "REJECTED", "SUBMITTED"
PARTIALLY_FILLED, FILLED, CANCEL_PENDING, CANCELLED, FAILED = "PARTIALLY_FILLED", "FILLED", "CANCEL_PENDING", "CANCELLED", "FAILED"
STATES = (CREATED, RISK_APPROVED, REJECTED, SUBMITTED, PARTIALLY_FILLED, FILLED, CANCEL_PENDING, CANCELLED, FAILED)
TERMINAL = (FILLED, REJECTED, CANCELLED, FAILED)
WORKING = (SUBMITTED, PARTIALLY_FILLED, CANCEL_PENDING)

TRANSITIONS = {
    CREATED: (RISK_APPROVED, REJECTED, CANCELLED, FAILED),
    RISK_APPROVED: (SUBMITTED, REJECTED, CANCELLED, FAILED),
    SUBMITTED: (PARTIALLY_FILLED, FILLED, CANCEL_PENDING, CANCELLED, REJECTED, FAILED),
    PARTIALLY_FILLED: (PARTIALLY_FILLED, FILLED, CANCEL_PENDING, CANCELLED, REJECTED),
    CANCEL_PENDING: (CANCELLED, PARTIALLY_FILLED, FILLED),
    FILLED: (), REJECTED: (), CANCELLED: (), FAILED: (),
}


class InvalidTransition(RuntimeError):
    pass


def check_transition(old, new):
    if new not in TRANSITIONS.get(old, ()):
        raise InvalidTransition("an order cannot go from %s to %s" % (old, new))


def order_id_for(signal_id):
    """One order per signal: replaying a signal can never make a second order."""
    return "ORD-" + signal_id


@dataclass
class Order:
    order_id: str
    signal_id: str
    strategy: str
    instrument_id: str
    side: str
    qty: int
    order_type: str
    product: str
    created_at: str
    limit_price: Optional[float] = None
    stop_loss: Optional[float] = None
    test: bool = False
    role: str = "entry"
    ref_price: Optional[float] = None     # the price the order was decided at: what a reservation is valued at
    trigger: Optional[float] = None
    position_id: Optional[str] = None     # exit orders: the managed position
    condition: Optional[str] = None       # exit orders: stop, target, partial-1, time, strategy, ...
    state: str = CREATED
    filled: int = 0
    avg_price: Optional[float] = None
    reasons: list = field(default_factory=list)
    history: list = field(default_factory=list)
