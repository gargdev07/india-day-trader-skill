"""The permanent, auditable news record, and the ingestion pipeline that writes it.

<home>/events.jsonl is append-only and hash-chained: every new event, every update (another source, a correction) and
every source-health observation is one line. Nothing is rewritten or deleted; verify() checks the chain. A restart
reloads the file and is exactly where it was.

Ingestion: raw item -> canonical event (id, IST times, entities, category, severity, credibility, relevance, novelty,
expiry) -> deduplicated (the same id; the same headline from another source within 6 hours) -> corrections linked (a
revised / corrigendum filing by the same company and category within 48 hours supersedes the earlier one).
"""

import datetime as _dt
import hashlib
import json
import re
from pathlib import Path

from . import PROCESSING_VERSION
from .classify import MARKET_CATEGORIES, SOURCE_SCOPE, classify
from .schema import NewsEvent, event_id, norm_text

IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))
GENESIS = "0" * 64
CORRECTION = re.compile(r"\b(revised|corrigendum|correction|rectif|erratum|modified|supersed|in continuation)", re.I)
DUP_WINDOW = _dt.timedelta(hours=6)
CORRECTION_WINDOW = _dt.timedelta(hours=48)
STALE_ON_ARRIVAL = _dt.timedelta(hours=24)       # first seen this long after publication: recorded, restricts nothing


def _t(s):
    return _dt.datetime.fromisoformat(s) if s else None


class NewsStore:
    def __init__(self, home):
        self.home = Path(home)
        self.home.mkdir(parents=True, exist_ok=True)
        self.path = self.home / "events.jsonl"
        self.events = {}
        self.by_symbol = {}
        self.order = []
        self.seq, self.last = 0, GENESIS
        self.health_log = []
        self._load()

    # ---------------------------------------------------------------- the file

    def _append(self, op, data):
        self.seq += 1
        body = json.dumps(data, sort_keys=True, separators=(",", ":"), default=str)
        h = hashlib.sha256(("%d|%s|%s|%s" % (self.seq, op, body, self.last)).encode()).hexdigest()
        with open(self.path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"seq": self.seq, "op": op, "data": data, "prev": self.last, "hash": h},
                               separators=(",", ":"), default=str) + "\n")
            f.flush()
        self.last = h

    def refresh(self):
        """Read what another process (the poller) appended since the last read. -> number of new records."""
        before = self.seq
        self._load()
        return self.seq - before

    def _load(self):
        if not self.path.exists():
            return
        with open(self.path, "rb") as f:
            f.seek(getattr(self, "_offset", 0))
            chunk = f.read()
        end = chunk.rfind(b"\n") + 1                       # a line still being written is read next time
        self._offset = getattr(self, "_offset", 0) + end
        for line in chunk[:end].decode("utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            self.seq, self.last = rec["seq"], rec["hash"]
            if rec["op"] in ("event", "update"):
                self._put(NewsEvent.from_dict(rec["data"]))
            elif rec["op"] == "health":
                self.health_log.append(rec["data"])

    def verify(self):
        """-> problems (empty when the chain is intact)."""
        if not self.path.exists():
            return []
        prev, out = GENESIS, []
        for n, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
            try:
                rec = json.loads(line)
            except ValueError:
                out.append("line %d unreadable" % n)
                continue
            body = json.dumps(rec["data"], sort_keys=True, separators=(",", ":"), default=str)
            h = hashlib.sha256(("%d|%s|%s|%s" % (rec["seq"], rec["op"], body, prev)).encode()).hexdigest()
            if rec["prev"] != prev or rec["hash"] != h:
                out.append("line %d breaks the chain" % n)
            prev = rec["hash"]
        return out

    def _put(self, ev):
        new = ev.event_id not in self.events
        self.events[ev.event_id] = ev
        if new:
            self.order.append(ev.event_id)
        for s in ev.symbols:
            lst = self.by_symbol.setdefault(s, [])
            if ev.event_id not in lst:
                lst.append(ev.event_id)

    def record_health(self, health):
        self._append("health", health)
        self.health_log.append(health)

    # ---------------------------------------------------------------- queries (as of a time: no look-ahead)

    def known_at(self, now):
        """Events first seen at or before `now`."""
        return [self.events[i] for i in self.order if _t(self.events[i].first_seen_at) <= now]

    def for_symbol(self, symbol, now):
        return [self.events[i] for i in self.by_symbol.get(symbol, []) if _t(self.events[i].first_seen_at) <= now]

    def market_events(self, now):
        return [e for e in self.known_at(now) if e.scope == "market"]


class Ingestor:
    """Raw items -> events in the store. Deterministic: the same items give the same events."""

    def __init__(self, store, resolver, credibility=None, synthetic=False):
        self.store, self.resolver = store, resolver
        self.credibility = credibility or {}
        self.synthetic = synthetic

    def ingest(self, items):
        """-> [(op, event)] for what changed ("event" new, "update" merged or superseded)."""
        out = []
        for it in items:
            out += self._one(it)
        return out

    def _one(self, it):
        eid = event_id(it.source, it.ref, it.headline, it.published_at)
        s = self.store
        if eid in s.events:
            return []                                              # the same item polled again: nothing new
        received = _t(it.received_at)
        published = _t(it.published_at)
        text = " ".join(x for x in (it.subject, it.headline) if x)
        c = classify(text, it.source, body=it.body)
        scope = SOURCE_SCOPE.get(it.source, "company")
        symbols, status, cands, relevance = [], "not_applicable", [], 0.0
        if it.company:
            status, cands = self.resolver.resolve_company(it.company)
            symbols = cands if status == "resolved" else []
            relevance = 1.0 if symbols else 0.0
        else:
            named = self.resolver.mentions(it.headline)
            if named:                                  # a regulator's action on a named company is about that company
                scope, symbols, status, relevance = "company", named, "resolved", 0.8
            elif scope == "company":
                status = "unresolved"
            else:
                relevance = 1.0
        if scope == "market" and c["category"] not in MARKET_CATEGORIES:
            scope = "company"                          # unattributed and not market-wide: restricts nothing
            status = "unresolved"
            relevance = 0.0
        info = [self.resolver.info.get(x, {}) for x in symbols]
        start = published or received
        ev = NewsEvent(
            event_id=eid, source=it.source, headline=it.headline[:300], ref=it.ref, published_at=it.published_at,
            first_seen_at=it.received_at, updated_at=it.received_at, category=c["category"], scope=scope,
            symbols=symbols, isins=sorted({i.get("isin") for i in info if i.get("isin")}),
            sectors=sorted({i.get("sector") for i in info if i.get("sector")}),
            indices=sorted({x for i in info for x in i.get("indices", [])}), entity_status=status,
            entity_candidates=cands if status == "ambiguous" else [], sentiment=c["sentiment"], severity=c["severity"],
            credibility=self.credibility.get(it.source, 0.5), relevance=relevance, confidence=c["confidence"],
            expires_at=(start + _dt.timedelta(hours=c["decay_hours"])).isoformat() if c["decay_hours"] else None,
            scheduled_for=(it.raw or {}).get("meeting_date"), sources=[it.source], synthetic=self.synthetic,
            rule=c["rule"], processing_version=PROCESSING_VERSION,
            provenance={"source": it.source, "ref": it.ref, "raw_published": (it.raw or {}).get("pubDate"),
                        "company_named": it.company, "time_verified": published is not None})
        if published is not None and received - published > STALE_ON_ARRIVAL:
            ev.novelty = 0.0
            ev.provenance["stale_on_arrival_h"] = round((received - published).total_seconds() / 3600, 1)
        # the same headline from another source shortly before: one event, two sources
        key = norm_text(ev.headline)
        for prev in reversed([s.events[i] for i in s.order[-500:]]):
            pt = _t(prev.published_at or prev.first_seen_at)
            if prev.source != ev.source and norm_text(prev.headline) == key and abs((start - pt)) <= DUP_WINDOW:
                prev.sources = sorted(set(prev.sources) | {ev.source})
                prev.updated_at = it.received_at
                s._append("update", prev.to_dict())
                s._put(prev)
                return [("update", prev)]
        # a correction supersedes the earlier event of the same company and category
        if symbols and CORRECTION.search(text):
            for prev in reversed([s.events[i] for i in s.order[-2000:]]):
                if prev.superseded_by is None and set(prev.symbols) & set(symbols) and prev.category == ev.category \
                        and timedelta_ok(start, prev):
                    ev.supersedes = prev.event_id
                    prev.superseded_by = ev.event_id
                    prev.updated_at = it.received_at
                    s._append("update", prev.to_dict())
                    s._put(prev)
                    break
        s._append("event", ev.to_dict())
        s._put(ev)
        return [("event", ev)]


def timedelta_ok(start, prev):
    pt = _t(prev.published_at or prev.first_seen_at)
    return _dt.timedelta(0) <= start - pt <= CORRECTION_WINDOW
