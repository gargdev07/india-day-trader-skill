"""Intraday OHLCV candles from validated trades, decided by exchange time.

Boundaries: buckets of 1, 5 or 15 minutes counted from the session's open (09:15 IST on a regular NSE day), the last one
cut at the close: [09:15, 09:16), ..., [15:29, 15:30). A trade belongs to the bucket of its exchange (last-trade) time.
Trades before the open or at/after the close make no candle; a pre-open trade's cumulative volume is the baseline, so the
first candle's volume is continuous-session volume only. A special session whose hours are not verified, or a day NSE is
closed, makes no candle at all (calendar.session).

Closing: a candle closes when market time (the latest exchange time seen on any instrument, so it moves even while this
instrument is quiet) is at least its end plus grace_seconds, or when the same instrument trades in a later bucket, or at
finish(). Closed candles never change. A trade for a bucket already closed is LATE: counted, returned to the caller to
log, never applied. An interval with no trade has no candle (no price is invented); the next candle says how many
intervals were missing before it ("gap_before").

Volume: cumulative session volume differences (cum at the candle's last trade minus cum at the previous candle's last
trade, or the pre-open baseline): a duplicate or repeated tick can never add volume twice. With no cumulative volume in
the feed (mini touch line), volume is None and the candle says "volume_unknown".

Quality flags on a candle: gap_before, volume_unknown, feed_outage (the feed was down during its interval: trades may be
missing), stale_ticks (some of its trades arrived later than the freshness limit). A strategy decides what it accepts.

Persistence: CandleStore appends each completed candle once (one JSON line, fsynced) to <home>/candles/<date>.jsonl. A
restart rebuilds the same candles from the raw journal; the store refuses a second copy and reports a candle that came
out different (a determinism failure, never silently overwritten).
"""

import datetime as _dt
import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import List, Optional

from .. import calendar as cal

TIMEFRAMES = {"1m": 1, "5m": 5, "15m": 15}


@dataclass
class Candle:
    instrument: str
    timeframe: str
    start: _dt.datetime
    end: _dt.datetime
    open: float
    high: float
    low: float
    close: float
    volume: Optional[int]
    trades: int
    first_trade: _dt.datetime
    last_trade: _dt.datetime
    quality: List[str] = field(default_factory=list)
    missing_before: int = 0
    cum_volume: Optional[int] = None

    @property
    def key(self):
        return "C|%s|%s|%s" % (self.timeframe, self.instrument, self.start.isoformat())

    def to_dict(self):
        d = asdict(self)
        for k in ("start", "end", "first_trade", "last_trade"):
            d[k] = d[k].isoformat()
        d["key"] = self.key
        return d

    @staticmethod
    def from_dict(d):
        d = {k: v for k, v in d.items() if k != "key"}
        for k in ("start", "end", "first_trade", "last_trade"):
            d[k] = _dt.datetime.fromisoformat(d[k])
        return Candle(**d)


def bucket(ts, session, minutes):
    """-> (start, end) of the bucket holding ts, or None outside [open, close)."""
    if session is None or session.open is None or not (session.open <= ts < session.close):
        return None
    k = int((ts - session.open).total_seconds() // (minutes * 60))
    start = session.open + _dt.timedelta(minutes=minutes * k)
    return start, min(start + _dt.timedelta(minutes=minutes), session.close)


class CandleBuilder:
    def __init__(self, timeframes=("1m", "5m", "15m"), grace_seconds=2.0, session_fn=None):
        for tf in timeframes:
            if tf not in TIMEFRAMES:
                raise ValueError("timeframe %r (one of %s)" % (tf, ", ".join(TIMEFRAMES)))
        self.timeframes = tuple(timeframes)
        self.grace = _dt.timedelta(seconds=grace_seconds)
        self.session_fn = session_fn or cal.session
        self._sessions = {}
        self.open = {}                 # (instrument, tf) -> Candle being built
        self.last_end = {}             # (instrument, tf) -> end of the last closed candle
        self.cum_base = {}             # (instrument, tf) -> cumulative volume at the last closed candle's last trade
        self.preopen_cum = {}          # (instrument, date) -> cumulative volume of that day's last pre-open trade
        self.market_time = None
        self.outages = []              # [(from, to or None)]: the feed was down
        self.late = 0
        self.ignored = {}

    def session(self, d):
        if d not in self._sessions:
            self._sessions[d] = self.session_fn(d)
        return self._sessions[d]

    # ---------------------------------------------------------------- restart

    def restore(self, candles):
        """Completed candles from the store: they will not be built (or emitted) again."""
        for c in candles:
            k = (c.instrument, c.timeframe)
            if k not in self.last_end or c.end > self.last_end[k]:
                self.last_end[k] = c.end
                self.cum_base[k] = c.cum_volume

    # ---------------------------------------------------------------- feed state

    def outage(self, start, end=None):
        """The feed was down from `start` (to `end`, or still down): candles overlapping it are marked feed_outage."""
        if self.outages and self.outages[-1][1] is None:
            if end is not None:
                self.outages[-1] = (self.outages[-1][0], end)
            return
        self.outages.append((start, end))

    def _outage_overlaps(self, start, end):
        return any(a < end and (b is None or b > start) for a, b in self.outages)

    # ---------------------------------------------------------------- trades

    def add(self, tick):
        """A validated TRADE tick (NormalizedTick, usable and trade). -> (completed candles, the timeframes for which it
        came too late: its candle there is closed, while a longer timeframe's may still be open and take it)."""
        ts = tick.exchange_time
        sess = self.session(ts.date())
        done, late = [], []
        if sess is None or sess.open is None:
            self.ignored["no verified session"] = self.ignored.get("no verified session", 0) + 1
            return self.advance(ts), []
        if ts < sess.open:
            if tick.volume is not None:
                self.preopen_cum[(tick.instrument, ts.date())] = tick.volume
            self.ignored["before the open"] = self.ignored.get("before the open", 0) + 1
            return self.advance(ts), []
        if ts >= sess.close:
            self.ignored["after the close"] = self.ignored.get("after the close", 0) + 1
            return self.advance(ts), []
        for tf in self.timeframes:
            k = (tick.instrument, tf)
            start, end = bucket(ts, sess, TIMEFRAMES[tf])
            if k in self.last_end and start < self.last_end[k]:
                late.append(tf)                                # its candle is closed: never changed
                continue
            cur = self.open.get(k)
            if cur is not None and start > cur.start:          # this instrument moved on: its candle is complete
                done.append(self._close(k))
                cur = None
            if cur is None:
                prev_end = self.last_end.get(k)
                missing = 0
                if prev_end is not None and prev_end.date() == start.date():
                    missing = int((start - prev_end).total_seconds() // (TIMEFRAMES[tf] * 60))
                elif prev_end is None or prev_end.date() != start.date():
                    missing = int((start - sess.open).total_seconds() // (TIMEFRAMES[tf] * 60))
                    self.cum_base[k] = self.preopen_cum.get((tick.instrument, start.date()), 0) if tick.volume is not None else None
                cur = Candle(tick.instrument, tf, start, end, tick.ltp, tick.ltp, tick.ltp, tick.ltp, None, 0, ts, ts,
                             missing_before=missing)
                if missing:
                    cur.quality.append("gap_before")
                self.open[k] = cur
            cur.high, cur.low, cur.close = max(cur.high, tick.ltp), min(cur.low, tick.ltp), tick.ltp
            cur.trades += 1
            cur.last_trade = ts
            if tick.volume is not None:
                cur.cum_volume = tick.volume if cur.cum_volume is None else max(cur.cum_volume, tick.volume)
            if not tick.fresh and "stale_ticks" not in cur.quality:
                cur.quality.append("stale_ticks")
        if late:
            self.late += 1
        return done + self.advance(ts), late

    def _close(self, k):
        c = self.open.pop(k)
        base = self.cum_base.get(k)
        if c.cum_volume is None or base is None:
            c.volume = None
            if "volume_unknown" not in c.quality:
                c.quality.append("volume_unknown")
        else:
            c.volume = max(0, c.cum_volume - base)
        if self._outage_overlaps(c.start, c.end):
            c.quality.append("feed_outage")
        self.last_end[k] = c.end
        self.cum_base[k] = c.cum_volume if c.cum_volume is not None else base
        return c

    def advance(self, t):
        """Market time moves to t (if later). -> candles whose end + grace has passed, in (end, instrument, timeframe)
        order: the same order on every replay."""
        if self.market_time is None or t > self.market_time:
            self.market_time = t
        due = sorted((k for k, c in self.open.items() if c.end + self.grace <= self.market_time),
                     key=lambda k: (self.open[k].end, k[0], TIMEFRAMES[k[1]]))
        return [self._close(k) for k in due]

    def finish(self, t):
        """End of session (or of the data): every candle that ended by t closes."""
        due = sorted((k for k, c in self.open.items() if c.end <= t), key=lambda k: (self.open[k].end, k[0], TIMEFRAMES[k[1]]))
        return [self._close(k) for k in due]


class CandleStore:
    """Completed candles, append-only, one file a day: <root>/<date>.jsonl."""

    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.known = {}
        self.mismatches = []
        self._loaded = set()           # days whose file was read: a restart never appends a candle already stored

    def path(self, d):
        return self.root / ("%s.jsonl" % d.isoformat())

    def load(self, d):
        self._loaded.add(d)
        p = self.path(d)
        out = []
        if p.exists():
            with open(p, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        c = Candle.from_dict(json.loads(line))
                    except (ValueError, TypeError, KeyError):
                        continue                        # a partial last line from a crash: the candle is rebuilt
                    self.known[c.key] = c.to_dict()
                    out.append(c)
        return out

    def add(self, c):
        """-> True when written, False when this candle was already stored (a mismatch is recorded)."""
        if c.start.date() not in self._loaded:
            self.load(c.start.date())
        d = c.to_dict()
        if c.key in self.known:
            if self.known[c.key] != d:
                self.mismatches.append({"key": c.key, "stored": self.known[c.key], "rebuilt": d})
            return False
        with open(self.path(c.start.date()), "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(d, separators=(",", ":")) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        self.known[c.key] = d
        return True
