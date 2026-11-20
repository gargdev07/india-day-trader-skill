"""The intraday paper runtime: live (or recorded) market data in, simulated orders and fills out. Paper only.

One entry point, feed(), takes every raw journal entry exactly as the recorder wrote it, in order: a binary frame, a text
frame (auth dividers, subscription acknowledgements), a sent control message, or a feed status. The same entries give
the same result whether they arrive live from the socket or are replayed from the journal, so:

  * a replay is deterministic (event ids come from the journal file, line and packet; time is the recorded receive time)
  * a restart replays the day's earlier journals first: the engine refuses every event it already processed (by id),
    resumes an event it received but did not finish, and the candle store refuses a second copy of a candle and reports
    one that came out different. Orders and fills are therefore never duplicated.

Per binary frame:
  decode (broker.kotak.protocol)  -> normalize (exchange time, NSE symbol)  -> validate (accepted / rejected, trade / book,
  fresh / stale)  -> normalized log line (every decision, with where it came from)  -> candle engine (trades only)  ->
  each completed candle: candle store, then a CANDLE event to the engine (strategies evaluate it; nothing executes on it)
  -> a QUOTE event to the engine for a fresh tick of an instrument held or with a working order, or at most once per
  heartbeat for any other (the paper broker matches working orders, runs stops and square-off, and sees a live feed)

The engine is the daily engine's own Engine class in its own home, with its own ledger: the same OMS, two risk layers,
activation gate, unprotected-position gate, kill switch, exit manager and reconciliation. Its risk limits are the daily
engine's configuration, unchanged.
"""

import copy
import datetime as _dt
import json
import logging
from pathlib import Path

from .. import calendar as cal
from .. import config
from ..broker import journal as J
from ..broker.kotak import protocol as P
from ..data.atomic import publish_text
from ..engine.engine import Engine, SimClock, load_config
from ..engine.models import MarketEvent
from . import strategies as S
from .candles import CandleBuilder, CandleStore
from .ticks import ExchangeClock, TickValidator, normalize

log = logging.getLogger("india_quant.intraday")


def load_intraday_config():
    return config.load("intraday/intraday.json")


class InstrumentMaster:
    """Broker token -> NSE symbol (and sector). From the recorder's .meta.json (what was subscribed, with the symbol it
    was resolved from) and the subscription acknowledgements; a token in neither is unknown and its ticks are rejected."""

    def __init__(self, symbols=None, sectors=None, classes=None):
        self.symbols = dict(symbols or {})          # "segment|token" -> NSE symbol
        self.sectors = dict(sectors or {})          # NSE symbol -> sector
        self.index_names = {}                       # upper-cased index name -> its symbol
        # NSE symbol -> its broker.universe class. A symbol with none is UNKNOWN: recorded, candles built, never traded
        self.classes = dict(classes or {})
        self.reasons = {}                           # NSE symbol -> why it has that class

    @staticmethod
    def _clean(sym):
        return sym[:-3] if sym and sym.upper().endswith("-EQ") else sym

    def add_universe(self, instruments):
        """broker.universe entries ({key: {symbol, class, reason, ...}}): a later classification of a symbol replaces an
        earlier one only if it is the same class; a symbol classified two different ways is UNKNOWN."""
        for e in (instruments or {}).values():
            sym = (e.get("symbol") or "").upper()
            if not sym:
                continue
            prev = self.classes.get(sym)
            if prev is not None and prev != e.get("class"):
                self.classes[sym], self.reasons[sym] = "UNKNOWN", "classified both %s and %s" % (prev, e.get("class"))
            else:
                self.classes[sym], self.reasons[sym] = e.get("class") or "UNKNOWN", e.get("reason")

    def add_meta(self, meta):
        for i in meta.get("instruments") or []:
            if i.get("symbol"):
                self.symbols.setdefault(i["key"], i["symbol"].upper())
        for i in meta.get("indices") or []:
            name = i["key"].split("|", 1)[1]
            self.index_names[name.upper()] = (i.get("symbol") or name).upper()
            self.classes[self.index_names[name.upper()]] = "INDEX"
        self.add_universe(meta.get("universe"))

    def instrument_class(self, symbol):
        return self.classes.get(symbol, "UNKNOWN")

    def add_ack(self, symbols):
        for k, v in (symbols or {}).items():
            if k not in self.symbols and v:
                self.symbols[k] = self._clean(v).upper()

    def symbol(self, tick):
        if tick.kind == "index":
            name = (tick.extra.get("name") or "").upper()
            return self.index_names.get(name) or self.symbols.get("%s|%s" % (tick.segment, tick.token))
        return self.symbols.get("%s|%s" % (tick.segment, tick.token))

    @classmethod
    def from_journal_home(cls, feed_home, day, sectors=None):
        m = cls(sectors=sectors)
        d = Path(feed_home) / day.isoformat()
        for p in sorted(d.glob("frames-*.meta.json")) if d.exists() else []:
            m.add_meta(json.loads(p.read_text(encoding="utf-8")))
        return m


def nse_sectors(data_root=None):
    """NSE symbol -> industry, from the latest Nifty 500 list in the raw store: the daily engine's own source
    (live.bridge). The broker's sector limits need it; a stock without one is refused there (fail closed).
    -> {} with a warning when the list is not available."""
    from ..data.store import RawStore
    from ..research.data import read_industry
    root = Path(data_root) if data_root else Path(__file__).resolve().parents[3] / "qdata"
    try:
        return read_industry(RawStore(root))[0]
    except Exception as err:
        log.warning("no NSE industry list in %s (%s): every stock entry will be refused for a missing sector", root, err)
        return {}


class IntradayRuntime:
    def __init__(self, home, master, intraday_cfg=None, engine_cfg=None, source="replay", news_gate=None):
        self.home = Path(home)
        self.icfg = copy.deepcopy(intraday_cfg or load_intraday_config())
        self.cfg = copy.deepcopy(engine_cfg or load_config())
        self.master = master
        self.source = source
        load, self.excluded = S.loader(self.icfg, self.icfg["timeframes"])
        # news_gate (india_quant.news.risk.NewsGate): refuses NEW entries on news; never asked about exits
        self.news_gate = news_gate
        self.engine = Engine(self.home, self.cfg, SimClock(), strategy_loader=load,
                             entry_gates=[news_gate] if news_gate is not None else None)
        if news_gate is not None:
            news_gate.strategy_cfg = lambda sid: (self.engine.strategies[sid].cfg if sid in self.engine.strategies else None)
        for sid, s in self.engine.strategies.items():
            if s.cfg.get("sector"):
                for iid in s.cfg.get("instruments") or []:
                    self.master.sectors.setdefault(iid, s.cfg["sector"])
        self.last_quote = {}                         # instrument -> ts of its last QUOTE event (strategies read it)
        for s in self.engine.strategies.values():
            if hasattr(s, "last_quote"):
                s.last_quote = self.last_quote
            if hasattr(s, "classes_of"):
                s.classes_of = self.master.instrument_class
        self.clock = ExchangeClock.from_config(self.icfg)
        self.validator = TickValidator(self.icfg["ticks"]["max_lag_seconds"], self.icfg["ticks"]["future_tolerance_seconds"])
        self.builder = CandleBuilder(self.icfg["timeframes"], self.icfg["candles"]["grace_seconds"])
        self.store = CandleStore(self.home / "candles")
        self.dividers, self.ack_symbols = {}, {}
        self.seq_ts = {}                             # instrument -> last event ts given to the engine (strictly increasing)
        self.heartbeat = _dt.timedelta(seconds=self.icfg["quotes"]["heartbeat_seconds"])
        self.normalized = None
        self.file = None
        self.now = None
        self._eval_fh, self._eval_day, self._eval_n = None, None, 0
        for st in self.engine.strategies.values():            # every candle strategy reports each evaluation
            if hasattr(st, "_audit"):
                st.eval_sink = self._eval_record
        self.days_closed = set()
        # "segment|token" (an index: "nse_cm|<name>") -> {sent, acknowledged, last_tick}: every subscribed instrument has
        # an explicit status in the telemetry, whether or not it ever ticked
        self.subs = {}
        self.t = {"feed": {"state": "not started", "connections": 0, "disconnects": 0, "outages": [], "silent": 0,
                           "market_status": None, "last_frame": None, "frames": 0, "decode_problems": {}},
                  "ticks": {"per_instrument": {}}, "candles": {"built": {}, "late": 0, "last": {}, "store_mismatches": 0},
                  "events": {"candle": 0, "quote": 0, "refused": {}}, "strategy": {"evaluations": 0, "signals": [], "notes": 0},
                  "errors": [], "files": []}

    # ---------------------------------------------------------------- lifecycle

    def start(self, at):
        """Open the paper account on first use, then start (and recover) the engine. -> the recovery report."""
        if self.engine.broker.state.capital is None:
            self.engine.init_capital(self.icfg["capital"], at)
        rec = self.engine.start("intraday", now=at)
        self.t["recovery"] = rec
        return rec

    def begin_file(self, name, day):
        """A raw journal file starts: its normalized log is (re)written from scratch, so a replay regenerates it exactly."""
        self.end_file()
        self.file = name
        d = self.home / "normalized" / str(day)
        d.mkdir(parents=True, exist_ok=True)
        self.normalized = open(d / name, "w", encoding="utf-8", newline="\n")
        self.t["files"].append(name)

    def end_file(self):
        if self.normalized is not None:
            self.normalized.close()
            self.normalized = None

    def replay(self, files):
        """Feed every entry of these raw journal files, in order. -> number of entries."""
        n = 0
        for f in files:
            self.begin_file(Path(f).name, Path(f).parent.name)
            problems = []
            for e in J.scan(f, problems):
                self.feed(e["k"], e["t"], e["d"], {"file": Path(f).name, "line": e["n"]})
                n += 1
            for p in problems:
                self.t["errors"].append({"at": self._iso(self.now), "where": "journal", "error": p})
        self.end_file()
        return n

    # ---------------------------------------------------------------- the entry point

    def feed(self, kind, recv_ns, data, source):
        now = _dt.datetime.fromtimestamp(recv_ns / 1e9, cal.ist())
        self.now = now if self.now is None or now > self.now else self.now
        if kind == J.STATUS:
            return self._status(now, data)
        if kind == J.SENT:
            self._sent(now, data)
            return None
        if kind == J.TEXT:
            if data.get("type") in ("auth_ok", "auth_connect") and data.get("dividers"):
                self.dividers = {int(k): v for k, v in data["dividers"].items()}
            elif data.get("type") == "ack":
                self.ack_symbols.update(data.get("symbols") or {})
                self.master.add_ack(data.get("symbols"))
                for k in data.get("keys") or []:
                    s = self.subs.setdefault(k, {"sent": None})
                    s["acknowledged"] = now.isoformat()
            return None
        if kind != J.BINARY:
            return None
        self.t["feed"]["frames"] += 1
        self.t["feed"]["last_frame"] = now.isoformat()
        ticks, problems = P.decode_frame(data, self.dividers, recv_ns, self.ack_symbols)
        for p in problems:
            self.t["feed"]["decode_problems"][p] = self.t["feed"]["decode_problems"].get(p, 0) + 1
            self._log({"source": dict(source), "status": "rejected", "reason": "decode: %s" % p})
        for i, raw in enumerate(ticks):
            if raw.kind == "market_status":
                self.t["feed"]["market_status"] = {"at": now.isoformat(), "code": raw.status_code, "status": raw.status}
                continue
            if raw.kind not in ("quote", "index"):
                continue
            n = normalize(raw, recv_ns, self.master.symbol(raw), self.clock, dict(source, packet=i))
            self.validator.check(n)
            late, forwarded, candles = [], False, []
            if n.usable:
                latest = max(x for x in (n.exchange_time, n.update_time) if x is not None)
                if n.trade:
                    candles, late = self.builder.add(n)
                candles += self.builder.advance(latest)
                # the print first (it marks, fills working orders, runs stops), then the candles it completed: a candle
                # holds only trades before this print's bucket, and an order it leads to fills on a later print
                if n.kind == "quote" and n.fresh and self._wants_quote(n.instrument, now):
                    forwarded = self._quote(n, now, source, i)
                for c in candles:
                    self._candle(c, now)
            self._tick_telemetry(n, late, forwarded)
            self._log(dict(n.to_dict(), late=late, forwarded=forwarded))     # late: the timeframes it missed
        self._session_close(now)
        return None

    # ---------------------------------------------------------------- feed status

    def _sent(self, now, data):
        """A control message the recorder sent: a subscription names the keys it asked for (a reconnect sends them
        again, and every key then needs a new acknowledgement)."""
        try:
            msg = json.loads(data) if isinstance(data, str) else dict(data)
        except (ValueError, TypeError):
            return
        if not str(msg.get("event", "")).startswith("subscribe"):
            return
        for k in str(msg.get("inputtoken") or "").split(","):
            k = k.strip()
            if k:
                s = self.subs.setdefault(k, {})
                s["sent"] = now.isoformat()
                s.pop("acknowledged", None)

    def _status(self, now, d):
        st = d.get("state")
        f = self.t["feed"]
        if st == "connected":
            f["connections"] += 1
        if st in ("connected", "subscribed", "disconnected", "auth_failed", "closed", "recording_end", "silent", "runtime_failed"):
            f["state"] = st
        if st == "subscribed":
            self.builder.outage(now, now)                 # closes an open outage (no-op when the feed was up)
            if f["outages"] and f["outages"][-1]["to"] is None:
                f["outages"][-1]["to"] = now.isoformat()
        elif st in ("disconnected", "auth_failed", "closed", "recording_end"):
            if st == "disconnected":
                f["disconnects"] += 1
            if not (f["outages"] and f["outages"][-1]["to"] is None):
                self.builder.outage(now)
                f["outages"].append({"from": now.isoformat(), "to": None, "cause": st})
        elif st == "silent":
            f["silent"] += 1
        if st == "recording_end":                          # the recorder stopped: after the close, the day is settled
            sess = cal.session(now.date())
            if sess is not None and sess.close is not None and now >= sess.close:
                self.finish(now)
        elif st == "session_close":                        # journaled by the live runtime at the close: replays the same
            self.finish(now)
        return None

    # ---------------------------------------------------------------- events to the engine

    def _ts(self, instrument, desired):
        last = self.seq_ts.get(instrument)
        ts = desired if last is None or desired > last else last + _dt.timedelta(microseconds=1)
        self.seq_ts[instrument] = ts
        return ts

    def _process(self, ev):
        r = self.engine.process(ev)
        if not r.get("accepted"):
            why = (r.get("reason") or "").split(":")[0]
            self.t["events"]["refused"][why] = self.t["events"]["refused"].get(why, 0) + 1
        for sid in r.get("signals", []):
            sg = self.engine.state.signals.get(sid) or {}
            self.t["strategy"]["signals"] = (self.t["strategy"]["signals"] + [{
                "signal_id": sid, "strategy": sg.get("strategy"), "instrument": sg.get("instrument_id"), "at": sg.get("ts"),
                "price": sg.get("price"), "data_quality": sg.get("data_quality"), "reason": sg.get("reason"),
                "order": r.get("orders", {})}])[-50:]
        self.t["strategy"]["notes"] += len([n for n in r.get("notes", [])])
        return r

    def _candle(self, c, now):
        stored = self.store.add(c)
        index = c.instrument in self.master.index_names.values()
        if not stored and self.store.mismatches:
            self.t["candles"]["store_mismatches"] = len(self.store.mismatches)
        tf = self.t["candles"]["built"]
        tf[c.timeframe] = tf.get(c.timeframe, 0) + 1
        self.t["candles"]["last"].setdefault(c.timeframe, {})[c.instrument] = {
            "start": c.start.isoformat(), "end": c.end.isoformat(), "close": c.close, "volume": c.volume, "quality": c.quality}
        if index:                                        # an index is context, not a tradable instrument: stored only
            return None
        ev = MarketEvent(c.key, self.source, c.instrument, "CANDLE", self._ts(c.instrument, now), c.close, c.volume,
                         open=c.open, high=c.high, low=c.low, sector=self.master.sectors.get(c.instrument),
                         timeframe=c.timeframe, quality=",".join(c.quality) or None)
        self.t["events"]["candle"] += 1
        by = self.t["strategy"].setdefault("evaluations_by", {})    # per strategy: completed candles handed to it
        for sid, st in self.engine.strategies.items():
            if getattr(st, "timeframe", None) == c.timeframe and (not hasattr(st, "_mine") or st._mine(ev)):
                by[sid] = by.get(sid, 0) + 1
                self.t["strategy"]["evaluations"] += 1     # only the strategies that trade this instrument
        r = self._process(ev)
        if self._already(r):                             # processed before a restart: rebuild what the strategies saw
            for s in self.engine.strategies.values():
                if hasattr(s, "observe"):
                    s.observe(ev)
        return r

    @staticmethod
    def _already(r):
        return not r.get("accepted") and (r.get("reason") or "").startswith("duplicate")

    def _wants_quote(self, iid, now):
        held = iid in self.engine.broker.state.open_positions()
        working = any(o.instrument_id == iid for o in self.engine.state.open_orders())
        last = self.last_quote.get(iid)
        return held or working or last is None or now - last >= self.heartbeat

    def _quote(self, n, now, source, i):
        book = n.bid is not None and n.ask is not None and n.bid > 0 and n.ask > 0
        ev = MarketEvent("Q|%s|%s|%d" % (source.get("file"), source.get("line"), i), self.source, n.instrument, "QUOTE",
                         self._ts(n.instrument, now), n.ltp, n.volume, sector=self.master.sectors.get(n.instrument),
                         bid=n.bid if book else None, ask=n.ask if book else None,
                         bid_size=n.bid_qty if book else None, ask_size=n.ask_qty if book else None)
        r = self._process(ev)
        if self._already(r):                             # processed before a restart: the broker's quote view is rebuilt
            self.engine.broker.restore_quote(self.engine._quote(ev), ev.ts)
        if r.get("accepted") or self._already(r):        # a quote processed before a restart still counts as seen
            self.last_quote[n.instrument] = ev.ts
            self.t["events"]["quote"] += 1
        return bool(r.get("accepted") or self._already(r))

    # ---------------------------------------------------------------- the end of a session

    def _session_close(self, now):
        mt = self.builder.market_time
        if mt is None:
            return
        sess = cal.session(mt.date())
        if sess is None or sess.close is None or mt < sess.close + self.builder.grace or mt.date() in self.days_closed:
            return
        self.finish(now)

    def finish(self, now, upto=None):
        """Close every candle that ended by `upto` (default: the session's close), and when the session is over, its
        books (the equity peak), once per day. The end of a replayed recording calls it with upto = market time."""
        mt = self.builder.market_time or now
        sess = cal.session(mt.date())
        close = sess.close if sess and sess.close else mt
        upto = upto or close
        for c in self.builder.finish(upto):
            self._candle(c, now)
        d = mt.date()
        if d in self.days_closed or upto < close:
            return
        self.days_closed.add(d)
        if str(d) not in self.engine.state.sessions:
            when = self._ts("__session__", now)
            self.engine.close_session(when)
            self.engine.record(when, "engine_session_done", date=str(d), runtime="intraday",
                               reconcile_problems=self.engine.reconcile())

    # ---------------------------------------------------------------- telemetry

    def _log(self, line):
        if self.normalized is not None:
            self.normalized.write(json.dumps(line, separators=(",", ":"), default=str) + "\n")

    @staticmethod
    def _iso(t):
        return t.isoformat() if t is not None else None

    def _tick_telemetry(self, n, late, forwarded):
        if not n.instrument:
            return
        if late:
            self.t["candles"]["late"] += 1
        p = self.t["ticks"]["per_instrument"].setdefault(n.instrument, {"accepted": 0, "rejected": 0, "stale": 0})
        p["accepted" if n.usable else "rejected"] += 1
        if n.usable and not n.fresh:
            p["stale"] += 1
        if n.usable:
            p.update(ltp=n.ltp, exchange_time=self._iso(n.exchange_time), recv=self._iso(n.recv), lag_seconds=n.lag_seconds,
                     fresh=n.fresh, bid=n.bid, ask=n.ask)
        else:
            p["last_rejection"] = n.reason

    def telemetry(self):
        """Structured state for monitoring (and the future control centre): feed, ticks, candles, strategies, orders,
        fills, positions, P&L, risk use, reconciliation, errors and recovery."""
        from ..engine.sessions import monitor
        e = self.engine
        doc = copy.deepcopy(self.t)
        mt = self.builder.market_time
        doc["at"] = self._iso(self.now)
        doc["market_time"] = self._iso(mt)
        doc["exchange_time"] = {"unit": self.clock.unit, "offset_seconds": self.clock.offset, "status": self.clock.status}
        doc["ticks"]["validator"] = dict(self.validator.counts)
        for tf, per in doc["candles"]["last"].items():
            for iid, c in per.items():
                c["age_seconds"] = round((mt - _dt.datetime.fromisoformat(c["end"])).total_seconds(), 1) if mt else None
        doc["candles"]["ignored_trades"] = dict(self.builder.ignored)
        doc["strategy"]["loaded"] = {k: {"timeframe": getattr(s, "timeframe", None), "test": s.test}
                                     for k, s in e.strategies.items()}
        doc["strategy"]["excluded"] = dict(self.excluded)
        by_class = {}
        for sym, c in self.master.classes.items():
            by_class.setdefault(c, []).append(sym)
        doc["universe"] = {"by_class": {c: sorted(v) for c, v in sorted(by_class.items())},
                           "not_tradable": {s: "%s: %s" % (c, self.master.reasons.get(s) or "")
                                            for s, c in sorted(self.master.classes.items()) if c != "EQUITY"},
                           "unclassified": sorted(set(self.master.symbols.values()) - set(self.master.classes))}
        m = monitor(e)
        snap = e.snapshot(self.now)
        fills = list(e.broker.ledger.events("fill"))
        doc["paper"] = {"health": m["health"], "health_reasons": m.get("health_reasons"), "kill_switch": snap["kill_switch"],
                        "positions": snap["positions"], "open_orders": snap["open_orders"],
                        "managed_positions": snap["managed_positions"], "orders_total": snap["orders_total"],
                      "orders_by_day": snap.get("orders_by_day", {}),
                        "fills": len(fills), "last_fills": [f["payload"] for f in fills[-10:]],
                        "pnl": {k: snap[k] for k in ("capital", "cash", "equity", "realized", "unrealized", "costs")},
                        "risk_utilization": m.get("risk_utilization"),
                        "reconciliation": {"clean": not e.reconcile(), "problems": e.reconcile()},
                        "ledger_events": snap["ledger_events"], "ledger_problems": e.broker.ledger.verify()}
        doc["errors"] = doc["errors"][-20:] + [x for x in list(e.state.errors)[-20:]]
        # an open position whose quotes stopped is not healthy, whatever else is: its stop cannot act until prints resume
        limit = _dt.timedelta(seconds=self.icfg["ticks"]["max_lag_seconds"])
        blind = sorted(iid for iid in snap["positions"] if self.last_quote.get(iid) is None
                       or (self.now is not None and self.now - self.last_quote[iid] > limit))
        doc["paper"]["positions_without_fresh_quote"] = blind
        unprotected = sorted(pid for pid, mp in snap["managed_positions"].items() if not mp.get("protected"))
        doc["paper"]["unprotected_positions"] = unprotected
        rejected = [o for o in e.state.orders.values() if o.state == "REJECTED"]
        doc["paper"]["rejected_orders"] = len(rejected)
        doc["paper"]["activation_rejections"] = sum(
            1 for o in rejected if any("not active for paper trading" in str(x) for x in (o.reasons or [])))
        doc["paper"]["label"] = "SIMULATED orders and fills (the paper broker); nothing here is an exchange fill"
        subs, feed_reasons = self._subscriptions()
        doc["subscriptions"] = subs
        reasons = list(feed_reasons)
        if m["health"] != "ok":
            reasons.append("engine %s: %s" % (m["health"], "; ".join(m.get("health_reasons") or [])))
        if blind:
            reasons.append("open position(s) with no quote for over %ss: %s (protective stops act only on prints)" % (
                self.icfg["ticks"]["max_lag_seconds"], ", ".join(blind)))
        if doc["feed"]["state"] in ("disconnected", "auth_failed", "runtime_failed"):
            reasons.append("feed %s" % doc["feed"]["state"])
        if self.news_gate is not None and self.now is not None:
            # read what the news service appended since: the gate refreshes only when an entry asks, so a quiet book's
            # health read 10:06 data at 10:35 (seen live 16 Nov) and showed degraded while the service was fine
            self.news_gate.store.refresh()
            probs =self.news_gate.source_problems(self.now) if self.news_gate.cfg.get("mandatory") else []
            refusals = [ev for ev in e.broker.ledger.events("engine_risk_decision")
                        if ev["payload"].get("layer") == "news" and not ev["payload"].get("approved")][-20:]
            doc["news"] = {"mandatory_source_problems": probs, "events_known": len(self.news_gate.store.events),
                           "entries_refused": len(refusals), "last_refusals": [r["payload"].get("reasons") for r in refusals[-5:]]}
            if probs:
                reasons.append("news: %s (new entries refused)" % "; ".join(probs))
        if doc["candles"]["store_mismatches"]:
            reasons.append("%d candle(s) rebuilt differently from the stored copy" % doc["candles"]["store_mismatches"])
        doc["health"] = {"status": "degraded" if reasons else "ok", "reasons": reasons}
        return doc

    SILENT_AFTER = 60.0          # seconds without an accepted tick, in market hours, before an instrument is "silent"
    ACK_WITHIN = 30.0            # seconds a subscription may wait for its acknowledgement

    def _sub_symbol(self, key):
        seg, _, tok = key.partition("|")
        # an index first, by name, exactly as its ticks are filed (_symbol_of): the scrip master's trading symbol for an
        # index ("NIFTY 50-IN") is not the name its ticks carry ("NIFTY 50"), so it would read as "no tick" (16 Nov live)
        return self.master.index_names.get(tok.upper()) or self.master.symbols.get(key)

    def _subscriptions(self):
        """Every subscribed instrument's explicit status, and the feed-integrity reasons that make health not ok. A
        connected socket is not a healthy feed: in market hours, a feed whose subscribed instruments all went silent,
        or a subscription never acknowledged, is a problem."""
        now = self.now
        sess = cal.session(now.date()) if now is not None else None
        in_hours = bool(sess and sess.open and sess.close and sess.open <= now <= sess.close)
        per, reasons, live = {}, [], 0
        for key, s in sorted(self.subs.items()):
            sym = self._sub_symbol(key)
            p = self.t["ticks"]["per_instrument"].get(sym) if sym else None
            entry = {"symbol": sym, "class": self.master.instrument_class(sym) if sym else "UNKNOWN",
                     "sent": s.get("sent"), "acknowledged": s.get("acknowledged")}
            last = _dt.datetime.fromisoformat(p["recv"]) if p and p.get("recv") else None
            age = round((now - last).total_seconds(), 1) if last and now else None
            entry.update(last_tick=p.get("recv") if p else None, last_exchange_time=p.get("exchange_time") if p else None,
                         tick_age_seconds=age, accepted=p.get("accepted", 0) if p else 0,
                         rejected=p.get("rejected", 0) if p else 0, last_rejection=p.get("last_rejection") if p else None)
            sent = _dt.datetime.fromisoformat(s["sent"]) if s.get("sent") else None
            if not s.get("acknowledged"):
                waited = (now - sent).total_seconds() if sent and now else 0
                entry["status"] = "not acknowledged"
                if waited > self.ACK_WITHIN:
                    reasons.append("subscription %s not acknowledged after %.0f s" % (key, waited))
            elif last is None:
                entry["status"] = "acknowledged, rejected ticks only" if entry["rejected"] else "acknowledged, no tick"
            elif in_hours and age is not None and age > self.SILENT_AFTER:
                entry["status"] = "silent %.0f s" % age
            else:
                entry["status"] = "live"
                live += 1
            per[key] = entry
        state = self.t["feed"]["state"]
        if in_hours and per and state in ("connected", "subscribed") and live == 0 and self.t["feed"]["frames"] > 0:
            reasons.append("feed %s but no subscribed instrument has an accepted tick in the last %.0f s" % (
                state, self.SILENT_AFTER))
        elif in_hours and per and state in ("connected", "subscribed") and self.t["feed"]["frames"] == 0 and sess and \
                now - sess.open > _dt.timedelta(seconds=self.SILENT_AFTER):
            reasons.append("feed %s but no market data frame received in market hours" % state)
        missing = sorted(e["symbol"] or k for k, e in per.items() if e["status"] != "live")
        return {"instruments": per, "live": live, "total": len(per), "missing_or_silent": missing,
                "in_market_hours": in_hours}, reasons

    def _eval_record(self, rec):
        """One line per evaluated candle in <home>/evaluations/<date>.jsonl (the candle's own date)."""
        day = rec["candle"][:10]
        if self._eval_day != day:
            if self._eval_fh:
                self._eval_fh.close()
            d = self.home / "evaluations"
            d.mkdir(parents=True, exist_ok=True)
            self._eval_fh = open(d / ("%s.jsonl" % day), "a", encoding="utf-8")
            self._eval_day = day
        self._eval_fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
        self._eval_n += 1
        if self._eval_n % 50 == 0:
            self._eval_fh.flush()

    def apply_controls(self):
        """Operator commands dropped in <home>/inbox/control (kill, resume, disable, enable: the daily engine's own
        commands, engine.service.apply_control), applied between events. A kill blocks new risk and cancels working
        entries; exits and protective stops keep working. -> [(file, result)]."""
        from ..engine import service as SV
        d = SV.control_dir(self.home)
        out = []
        for p in sorted(d.glob("*.json")):
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
                if doc.get("cmd") == "stop":
                    result = "not applied: the intraday runtime stops with its recorder (Ctrl+C) or at --until"
                else:
                    result, _ = SV.apply_control(self.engine, doc, self.now or _dt.datetime.now(_dt.timezone.utc))
            except Exception as err:                         # a bad command is reported, never fatal
                result = "failed: %s: %s" % (type(err).__name__, err)
            log.info("control %s: %s", p.name, result)
            publish_text(d / "done" / p.name, json.dumps({"command": p.name, "result": result,
                                                          "at": _dt.datetime.now(_dt.timezone.utc).isoformat()}))
            p.unlink()
            out.append((p.name, result))
        return out

    def write_telemetry(self):
        self.apply_controls()
        if self._eval_fh:
            self._eval_fh.flush()
        # telemetry is a status file, rewritten every few seconds: a write that still fails after the retries is skipped
        # and counted (the next one replaces it). The ledger and the journals are never written this way.
        try:
            doc = self.telemetry()
            # "at" is the newest journal frame (the data's clock, so a replay is reproducible); "written" is the wall
            # clock of this write: the supervisor's liveness check uses it, so a quiet feed is not a stopped book
            # (20 Nov 2026: both books "47-54 s old" at 09:10 and 09:18 while the feed was silent)
            doc["written"] = _dt.datetime.now(cal.ist()).isoformat()
            publish_text(self.home / "telemetry.json", json.dumps(doc, indent=1, default=str))
        except OSError as err:
            self.telemetry_write_failures = getattr(self, "telemetry_write_failures", 0) + 1
            log.warning("telemetry.json not written (%s); the book continues (%d skipped)", err, self.telemetry_write_failures)

    def close(self):
        if self._eval_fh:
            self._eval_fh.close()
            self._eval_fh = None
        self.end_file()
        self.engine.broker.ledger.close()
