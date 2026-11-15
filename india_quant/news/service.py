"""The news service: polls every due source, ingests what it returns, and records each source's health. It runs as its
own process (python -m india_quant.news run), so a provider outage or a parser fault can never stop the market-data
recorder or touch a ledger; the engine reads the store file read-only.
"""

import datetime as _dt
import logging
import time

from .. import config
from . import sources as SRC
from .entities import EntityResolver
from .store import Ingestor, NewsStore

log = logging.getLogger("india_quant.news")
IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))


def load_config():
    return config.load("news/news.json")


class NewsService:
    def __init__(self, home, cfg=None, resolver=None, opener=None, clock=time.time, synthetic=False):
        self.cfg = cfg or load_config()
        self.store = NewsStore(home)
        self.sources = SRC.build(self.cfg, opener=opener, clock=clock)
        self.clock = clock
        cred = {s.name: s.credibility for s in self.sources}
        self.ingestor = Ingestor(self.store, resolver or EntityResolver(), credibility=cred, synthetic=synthetic)

    def now(self):
        return _dt.datetime.fromtimestamp(self.clock(), IST)

    def poll(self, force=False):
        """One pass over the due sources. -> {source: summary}. A failing source is recorded and skipped."""
        out = {}
        for src in self.sources:
            if not (force or src.due()):
                continue
            received = self.now().isoformat()
            started = time.perf_counter()
            try:
                items = src.parse(src.fetch(), received)
                changed = self.ingestor.ingest(items)
                src.ok()
                summary = {"items": len(items), "new": sum(1 for op, _ in changed if op == "event"),
                           "updated": sum(1 for op, _ in changed if op == "update")}
            except SRC.SourceError as e:
                if "429" in str(e):
                    src.min_interval = min(3600.0, src.min_interval * 2)      # back off on our side
                summary = {"error": str(e)}
            except Exception as e:                                            # a parser fault: recorded, contained
                src.errors += 1
                src.last_error = "%s: %s" % (type(e).__name__, e)
                summary = {"error": src.last_error}
            h = dict(src.health(), at=self.now().isoformat(), seconds=round(time.perf_counter() - started, 3), **summary)
            self.store.record_health(h)
            out[src.name] = h
        return out

    def run(self, until=None, interval=15.0, sleep=time.sleep):
        while until is None or self.now() < until:
            for name, h in self.poll().items():
                log.info("%s: %s", name, {k: h[k] for k in ("state", "items", "new", "error") if k in h})
            sleep(interval)
