"""Instruments, quotes and order requests of the paper broker."""

import datetime as _dt
from dataclasses import asdict, dataclass
from typing import Optional

KINDS = ("cash", "futures", "options")
SIDES = ("BUY", "SELL")
ORDER_TYPES = ("MARKET", "LIMIT", "STOP")
PRODUCTS = ("MIS", "CNC", "NRML")


class InvalidContract(ValueError):
    pass


@dataclass(frozen=True)
class Instrument:
    symbol: str
    kind: str                         # cash, futures or options
    lot: int = 1
    expiry: Optional[_dt.date] = None
    strike: Optional[float] = None
    option_type: Optional[str] = None  # CE or PE
    sector: Optional[str] = None       # the correlation group is the sector (indices: "INDEX")

    @property
    def id(self):
        if self.kind == "cash":
            return self.symbol
        if self.kind == "futures":
            return "%s-FUT-%s" % (self.symbol, self.expiry)
        return "%s-%g-%s-%s" % (self.symbol, self.strike, self.option_type, self.expiry)

    def validate(self, today=None):
        """Raises InvalidContract: an instrument with a wrong or missing specification is never traded."""
        if self.kind not in KINDS:
            raise InvalidContract("unknown instrument kind %r" % (self.kind,))
        if not self.symbol or not isinstance(self.symbol, str):
            raise InvalidContract("no symbol")
        if not isinstance(self.lot, int) or self.lot < 1:
            raise InvalidContract("%s: lot size %r" % (self.symbol, self.lot))
        if self.kind == "cash" and (self.expiry or self.strike or self.option_type or self.lot != 1):
            raise InvalidContract("%s: a cash instrument has no expiry, strike, type or lot" % self.symbol)
        if self.kind in ("futures", "options") and not isinstance(self.expiry, _dt.date):
            raise InvalidContract("%s: a derivative needs an expiry date" % self.symbol)
        if self.kind == "futures" and (self.strike or self.option_type):
            raise InvalidContract("%s: a future has no strike or type" % self.symbol)
        if self.kind == "options":
            if not self.strike or self.strike <= 0:
                raise InvalidContract("%s: an option needs a positive strike" % self.symbol)
            if self.option_type not in ("CE", "PE"):
                raise InvalidContract("%s: option type %r" % (self.symbol, self.option_type))
        if today and self.expiry and self.expiry < today:
            raise InvalidContract("%s: expired on %s" % (self.id, self.expiry))

    def to_dict(self):
        d = asdict(self)
        d["expiry"] = self.expiry.isoformat() if self.expiry else None
        return d

    @staticmethod
    def from_dict(d):
        d = dict(d)
        d["expiry"] = _dt.date.fromisoformat(d["expiry"]) if d.get("expiry") else None
        return Instrument(**d)


@dataclass(frozen=True)
class Quote:
    instrument_id: str
    ts: _dt.datetime                  # aware; when the exchange printed it
    last: float
    bid: Optional[float] = None
    ask: Optional[float] = None
    bid_size: Optional[int] = None
    ask_size: Optional[int] = None
    volume: Optional[int] = None      # units traded in the session so far, when no book sizes exist
    upper_band: Optional[float] = None
    lower_band: Optional[float] = None
    underlying: Optional[float] = None  # the forward or spot, needed for option Greeks

    def problem(self):
        """Why this quote cannot be used, or None."""
        if self.ts is None or self.ts.tzinfo is None:
            return "no aware timestamp"
        if not self.last or self.last <= 0:
            return "non-positive last price"
        if (self.bid is None) != (self.ask is None):
            return "one-sided book"
        if self.bid is not None:
            if self.bid <= 0 or self.ask <= 0:
                return "non-positive bid or ask"
            if self.bid > self.ask:
                return "crossed book"
        return None


@dataclass(frozen=True)
class OrderRequest:
    client_order_id: str              # unique: a repeat is refused, never filled twice
    instrument: Instrument
    side: str
    qty: int                          # units (shares, or lots x lot size)
    order_type: str = "MARKET"
    product: str = "MIS"
    price: Optional[float] = None     # LIMIT
    trigger: Optional[float] = None   # STOP: becomes a market order when the last price reaches it
    stop_loss: Optional[float] = None  # the protective level this entry's risk is measured to
    strategy: str = "manual"
    reason: str = ""
