"""Market event sources. Each yields models.MarketEvent in the order it observed them; the engine validates them again.

  ControlledSource  events given in code or a JSON file (tests, demonstrations).
  ReplaySource      NSE end-of-day bars replayed as two events per session, never as a live feed:
                      OPEN   09:15:00 IST, the session's opening print, volume unknown (so nothing can fill on it);
                      CLOSE  15:29:00 IST, the completed bar (open, high, low, close, the session's volume).
                    No intraday path is invented: an order decided on one event fills, at the earliest, on the next one,
                    and only on a print whose volume is known. Prices are the traded (unadjusted) prices. Only sessions
                    in the forward period (protocol periods.forward_paper_from onward) are read: the holdout is never.
  SpoolSource       JSON event files dropped into <home>/inbox/events/, read in name order: what a running engine
                    consumes, and where a future live adapter would write.
  LiveFeed          the interface a broker or vendor market-data adapter implements. None exists in this phase.
"""

import datetime as _dt
import json
from pathlib import Path

from .. import calendar as cal
from .models import MarketEvent

OPEN_TIME, CLOSE_TIME = _dt.time(9, 15), _dt.time(15, 29)


class ControlledSource:
    def __init__(self, events):
        self._events = list(events)

    def __iter__(self):
        return iter(self._events)

    @staticmethod
    def from_file(path):
        return ControlledSource(MarketEvent.from_dict(d) for d in json.loads(Path(path).read_text(encoding="utf-8")))


class ReplayError(RuntimeError):
    pass


class ReplaySource:
    def __init__(self, data_root, symbols, first, last, protocol=None, sectors=None, mode="prints"):
        """mode "prints": OPEN and CLOSE prints (phase 1); mode "bar": one BAR event per session and instrument, executed with
        the daily-bar model (ohlc.py): what the forward runtime uses."""
        self.mode = mode
        from ..research import data as RD
        from ..research import runner as R
        protocol = protocol or R.load_protocol()[0]
        forward_from = RD.periods(protocol)["forward"][0]
        if first < forward_from:
            raise ReplayError("replay starts %s, before the forward period (%s): earlier sessions are research data "
                              "(development / holdout) and are not replayed into paper trading" % (first, forward_from))
        self.root, self.symbols, self.first, self.last = Path(data_root), list(symbols), first, last
        self.sectors = sectors or {}

    def bars(self):
        import pyarrow.parquet as pq
        if not self.symbols:               # nothing to trade this session (no position, no loaded strategy's list): no events
            return []
        path = self.root / "processed" / "cash_eq_adjusted.parquet"
        t = pq.read_table(path, columns=["date", "symbol", "open", "high", "low", "close", "close_raw", "volume", "adj_factor"],
                          filters=[("date", ">=", self.first), ("date", "<=", self.last), ("symbol", "in", self.symbols)])
        rows = sorted(t.to_pylist(), key=lambda r: (r["date"], r["symbol"]))
        return rows

    def __iter__(self):
        """In time order: every symbol's OPEN of a session, then every symbol's CLOSE of it, then the next session."""
        by_day = {}
        for r in self.bars():
            by_day.setdefault(r["date"], []).append(r)
        for d in sorted(by_day):
            rows = sorted(by_day[d], key=lambda r: r["symbol"])
            if self.mode == "bar":
                for r in rows:
                    k = r["adj_factor"] or 1.0
                    raw = [None if r[f] is None else round(r[f] / k, 2) for f in ("open", "high", "low")]
                    yield MarketEvent("replay:%s:%s:BAR" % (r["symbol"], d.isoformat()), "replay", r["symbol"], "BAR",
                                      _dt.datetime.combine(d, CLOSE_TIME, cal.ist()),
                                      round(r["close_raw"], 2) if r["close_raw"] is not None else None, int(r["volume"] or 0),
                                      open=raw[0], high=raw[1], low=raw[2], sector=self.sectors.get(r["symbol"]))
                continue
            for r in rows:
                k = r["adj_factor"] or 1.0
                yield MarketEvent("replay:%s:%s:OPEN" % (r["symbol"], d.isoformat()), "replay", r["symbol"], "OPEN",
                                  _dt.datetime.combine(d, OPEN_TIME, cal.ist()), round(r["open"] / k, 2), None,
                                  sector=self.sectors.get(r["symbol"]))
            for r in rows:
                k = r["adj_factor"] or 1.0
                yield MarketEvent("replay:%s:%s:CLOSE" % (r["symbol"], d.isoformat()), "replay", r["symbol"], "CLOSE",
                                  _dt.datetime.combine(d, CLOSE_TIME, cal.ist()), round(r["close_raw"], 2), int(r["volume"] or 0),
                                  open=round(r["open"] / k, 2), high=round(r["high"] / k, 2), low=round(r["low"] / k, 2),
                                  sector=self.sectors.get(r["symbol"]))


class SpoolSource:
    """Reads <home>/inbox/events/*.json (one event, or a list, per file) in name order; a read file moves to done/,
    an unreadable one to bad/ (never silently dropped)."""

    def __init__(self, home):
        self.dir = Path(home) / "inbox" / "events"
        for sub in ("", "done", "bad"):
            (self.dir / sub).mkdir(parents=True, exist_ok=True)

    def poll(self):
        out = []
        for p in sorted(self.dir.glob("*.json")):
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
                evs = [MarketEvent.from_dict(d) for d in (doc if isinstance(doc, list) else [doc])]
            except (ValueError, TypeError, KeyError) as err:
                p.replace(self.dir / "bad" / p.name)
                out.append(("bad", p.name, str(err)))
                continue
            p.replace(self.dir / "done" / p.name)
            out += [("event", p.name, e) for e in evs]
        return out


class LiveFeed:
    """A market-data adapter for a running session (a broker's or a vendor's feed). Phase 1 has none: the engine runs on
    replayed or controlled events. An adapter subclasses this and yields MarketEvent with source "live", the exchange's
    timestamps and the instrument ids the engine trades; the engine's own validation, freshness and duplicate checks
    apply to it unchanged."""

    def subscribe(self, instrument_ids):
        raise NotImplementedError("no live market-data adapter in phase 1 (paper trading on replayed events)")

    def __iter__(self):
        raise NotImplementedError("no live market-data adapter in phase 1 (paper trading on replayed events)")
