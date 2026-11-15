"""Normalized ticks: what one decoded packet says about one instrument, and whether it may be used.

  ExchangeClock     the broker's raw exchange-time integers -> aware IST datetimes, from the configured unit and offset
                    (assumed until a recording's report measures them; the assumption is carried on every tick)
  NormalizedTick    broker-neutral: NSE symbol, exchange time, receive time, price, cumulative volume, touch line, the
                    raw values it came from and where (journal file, line, packet): every decision can be reproduced
  TickValidator     per instrument, in receive order. Each tick is ACCEPTED or REJECTED with one reason, never dropped
                    silently. An accepted tick is a TRADE (a new print: last-trade time or cumulative volume moved) or a
                    BOOK update (bid / ask only), and FRESH or not (its last update within max_lag_seconds of receipt).

Rejections, in the order they are checked:
  unknown instrument, malformed (no price, non-positive price, crossed book, price outside the exchange bands), no
  exchange time, from the future (exchange time after receipt by more than the tolerance), duplicate (the same content
  as the previous tick), out of order (last-trade time or cumulative volume going backwards).
"""

import datetime as _dt
from dataclasses import asdict, dataclass, field
from typing import Optional

from .. import calendar as cal

ACCEPTED, REJECTED = "accepted", "rejected"


class ExchangeClock:
    """raw -> datetime: (raw / per_second + offset_seconds) as Unix seconds. 0 or less is "never" (None)."""

    UNITS = {"seconds": 1, "milliseconds": 1_000, "microseconds": 1_000_000, "nanoseconds": 1_000_000_000}

    def __init__(self, unit="seconds", offset_seconds=0.0, status="assumed"):
        if unit not in self.UNITS:
            raise ValueError("exchange time unit %r (one of %s)" % (unit, ", ".join(self.UNITS)))
        self.unit, self.per_second, self.offset, self.status = unit, self.UNITS[unit], float(offset_seconds), status

    @classmethod
    def from_config(cls, cfg):
        c = cfg.get("exchange_time") or {}
        return cls(c.get("unit", "seconds"), c.get("offset_seconds", 0.0), c.get("status", "assumed"))

    def to_datetime(self, raw):
        if raw is None or raw <= 0:
            return None
        return _dt.datetime.fromtimestamp(raw / self.per_second + self.offset, cal.ist())


@dataclass
class NormalizedTick:
    instrument: Optional[str]
    segment: str
    token: str
    recv: _dt.datetime
    exchange_time: Optional[_dt.datetime]
    update_time: Optional[_dt.datetime]
    ltp: Optional[float]
    volume: Optional[int] = None                 # cumulative for the session, when the packet carries it
    last_qty: Optional[int] = None
    bid: Optional[float] = None
    ask: Optional[float] = None
    bid_qty: Optional[int] = None
    ask_qty: Optional[int] = None
    upper_band: Optional[float] = None
    lower_band: Optional[float] = None
    kind: str = "quote"                          # quote or index
    raw_exchange_time: Optional[int] = None
    raw_update_time: Optional[int] = None
    source: dict = field(default_factory=dict)    # {"file", "line", "packet"}: where in the raw journal it came from
    status: str = ACCEPTED
    reason: Optional[str] = None
    trade: bool = False
    fresh: bool = False
    lag_seconds: Optional[float] = None

    @property
    def usable(self):
        return self.status == ACCEPTED

    def to_dict(self):
        d = asdict(self)
        for k in ("recv", "exchange_time", "update_time"):
            d[k] = d[k].isoformat() if d[k] is not None else None
        return {k: v for k, v in d.items() if v is not None}


def normalize(tick, recv_ns, symbol, clock, source):
    """A decoded broker.feed.Tick -> NormalizedTick (not yet validated)."""
    return NormalizedTick(
        instrument=symbol, segment=tick.segment, token=tick.token,
        recv=_dt.datetime.fromtimestamp(recv_ns / 1e9, cal.ist()),
        exchange_time=clock.to_datetime(tick.exchange_time_raw), update_time=clock.to_datetime(tick.update_time_raw),
        ltp=tick.ltp, volume=tick.volume, last_qty=tick.last_qty, bid=tick.bid, ask=tick.ask, bid_qty=tick.bid_qty,
        ask_qty=tick.ask_qty, upper_band=tick.upper_band, lower_band=tick.lower_band, kind=tick.kind,
        raw_exchange_time=tick.exchange_time_raw, raw_update_time=tick.update_time_raw, source=dict(source))


class TickValidator:
    def __init__(self, max_lag_seconds=10.0, future_tolerance_seconds=2.0):
        self.max_lag = max_lag_seconds
        self.future = future_tolerance_seconds
        self.last = {}                # instrument -> {"sig", "ltt", "volume"}
        self.counts = {}

    def _reject(self, t, reason):
        t.status, t.reason = REJECTED, reason
        key = reason.split(":")[0]
        self.counts[key] = self.counts.get(key, 0) + 1
        return t

    def check(self, t):
        """Classify t in place. -> t."""
        if not t.instrument:
            return self._reject(t, "unknown instrument: %s|%s is not in the instrument master" % (t.segment, t.token))
        if t.ltp is None or not t.ltp > 0:
            return self._reject(t, "malformed: price %r" % (t.ltp,))
        if t.bid is not None and t.ask is not None and t.bid > t.ask:
            return self._reject(t, "malformed: crossed book, bid %s above ask %s" % (t.bid, t.ask))
        if t.upper_band and t.lower_band and not (t.lower_band <= t.ltp <= t.upper_band):
            return self._reject(t, "malformed: price %s outside the bands %s-%s" % (t.ltp, t.lower_band, t.upper_band))
        if t.exchange_time is None:
            return self._reject(t, "no exchange time: raw %r" % (t.raw_exchange_time,))
        latest = max(x for x in (t.exchange_time, t.update_time) if x is not None)
        if (latest - t.recv).total_seconds() > self.future:
            return self._reject(t, "from the future: exchange time %s, received %s" % (latest.isoformat(), t.recv.isoformat()))
        sig = (t.raw_exchange_time, t.raw_update_time, t.ltp, t.volume, t.last_qty, t.bid, t.ask, t.bid_qty, t.ask_qty)
        prev = self.last.get(t.instrument)
        if prev is not None and t.exchange_time.date() > prev["ltt"].date():
            prev = None                          # a new trading day: its cumulative volume starts again from zero
        if prev is not None:
            if sig == prev["sig"]:
                return self._reject(t, "duplicate: the same content as the previous tick")
            if t.exchange_time < prev["ltt"]:
                return self._reject(t, "out of order: last-trade time %s before %s" % (t.exchange_time.isoformat(),
                                                                                       prev["ltt"].isoformat()))
            if t.volume is not None and prev["volume"] is not None and t.volume < prev["volume"]:
                return self._reject(t, "out of order: cumulative volume %d below %d" % (t.volume, prev["volume"]))
        t.trade = prev is None or t.exchange_time > prev["ltt"] or (
            t.volume is not None and prev["volume"] is not None and t.volume > prev["volume"]) or (
            t.volume is None and (t.ltp, t.last_qty) != prev.get("trade_sig"))
        t.lag_seconds = round((t.recv - latest).total_seconds(), 3)
        t.fresh = t.lag_seconds <= self.max_lag
        self.last[t.instrument] = {"sig": sig, "ltt": t.exchange_time,
                                   "volume": t.volume if t.volume is not None else (prev or {}).get("volume"),
                                   "trade_sig": (t.ltp, t.last_qty)}
        self.counts["accepted"] = self.counts.get("accepted", 0) + 1
        if not t.fresh:
            self.counts["stale"] = self.counts.get("stale", 0) + 1
        return t
