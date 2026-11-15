"""Broker-neutral market-data types and interfaces.

A provider (one per broker) turns its wire format into these types; nothing downstream (the journal report, later the
candle builder and the engine) knows which broker sent them. Prices are already scaled to rupees. Exchange timestamps
are kept as the broker's raw integers next to the receive time: their unit is a fact to be measured (calibrate), not
assumed, before anything judges staleness on them.
"""

import datetime as _dt
from dataclasses import asdict, dataclass, field
from typing import AsyncIterator, Dict, List, Optional, Tuple

# what a tick describes
QUOTE, INDEX, MARKET_STATUS, AUCTION = "quote", "index", "market_status", "auction"
# feed lifecycle
CONNECTING, CONNECTED, SUBSCRIBED, DISCONNECTED, RECONNECTING, AUTH_FAILED, GAVE_UP, CLOSED, SILENT = (
    "connecting", "connected", "subscribed", "disconnected", "reconnecting", "auth_failed", "gave_up", "closed", "silent")


@dataclass(frozen=True)
class InstrumentRef:
    """One subscribable instrument: the broker's segment and token, and the NSE symbol it stands for (None if unknown)."""
    segment: str
    token: str
    symbol: Optional[str] = None

    @property
    def key(self):
        return "%s|%s" % (self.segment, self.token)


@dataclass
class Tick:
    """One decoded observation. recv_ns: when this process received the frame (time.time_ns()). exchange_time_raw and
    update_time_raw: the broker's integers, unconverted (None when the packet has no such field; 0 = never traded)."""
    kind: str
    recv_ns: int
    segment: Optional[str] = None
    token: Optional[str] = None
    symbol: Optional[str] = None
    ltp: Optional[float] = None
    last_qty: Optional[int] = None
    volume: Optional[int] = None
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    close: Optional[float] = None               # the previous session's close, as the broker reports it
    avg_price: Optional[float] = None
    bid: Optional[float] = None
    ask: Optional[float] = None
    bid_qty: Optional[int] = None
    ask_qty: Optional[int] = None
    total_buy_qty: Optional[int] = None
    total_sell_qty: Optional[int] = None
    depth: Optional[Dict[str, List[Tuple[float, int, int]]]] = None   # {"buy": [(price, qty, orders)], "sell": [...]}
    upper_band: Optional[float] = None
    lower_band: Optional[float] = None
    open_interest: Optional[int] = None
    exchange_time_raw: Optional[int] = None
    update_time_raw: Optional[int] = None
    status_code: Optional[int] = None
    status: Optional[str] = None
    level: Optional[int] = None
    extra: Dict = field(default_factory=dict)

    def to_dict(self):
        return {k: v for k, v in asdict(self).items() if v is not None and v != {}}


@dataclass(frozen=True)
class FeedStatus:
    """A lifecycle event of the feed: never silently dropped, always journaled."""
    state: str
    recv_ns: int
    detail: str = ""
    attempt: int = 0

    def to_dict(self):
        return asdict(self)


def recv_time(recv_ns):
    return _dt.datetime.fromtimestamp(recv_ns / 1e9, _dt.timezone.utc)


class MarketDataProvider:
    """One broker's live market data. An implementation connects, authenticates, keeps its subscriptions across
    reconnects, and yields Tick and FeedStatus objects in receive order. It never places orders."""

    async def connect(self):
        raise NotImplementedError

    async def subscribe(self, instruments: List[InstrumentRef], mode: str):
        raise NotImplementedError

    async def unsubscribe(self, instruments: List[InstrumentRef], mode: str):
        raise NotImplementedError

    async def snapshot(self, instruments: List[InstrumentRef], mode: str):
        raise NotImplementedError

    def __aiter__(self) -> AsyncIterator:
        raise NotImplementedError

    async def close(self):
        raise NotImplementedError


class BrokerSession:
    """A broker login. Secrets live only in memory, for the life of the process; nothing writes them anywhere."""

    def login(self, **credentials):
        raise NotImplementedError

    def is_valid(self) -> bool:
        raise NotImplementedError
