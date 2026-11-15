"""python -m india_quant.news COMMAND      (news intelligence; docs/NEWS_INTELLIGENCE_ARCHITECTURE.md)

  poll [--home H]                 one pass over every source: ingest, classify, record health
  run [--home H] [--until 15:40] [--interval 15]
                                  keep polling (each source at its own rate limit) until the stop time
  status [--home H]               source health, event counts, the active high-severity events
  verify [--home H]               the store's hash chain
  demo [--out DIR]                the offline demonstration on SYNTHETIC news fixtures (labelled; never evidence)

--home defaults to $INDIA_QUANT_NEWS_HOME, else <repository>/../news_store (outside the repository and every engine
home). Only openly published RSS feeds are read (docs/NEWS_SOURCE_AUDIT.md); nothing logs in or sends cookies.
"""

import argparse
import datetime as _dt
import json
import logging
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))


def default_home():
    return Path(os.environ.get("INDIA_QUANT_NEWS_HOME") or REPO.parent / "news_store")


def resolver():
    from .entities import EntityResolver
    return EntityResolver.from_local(qdata=REPO.parent / "qdata", feed_home=REPO.parent / "market_feed" / "kotak",
                                     news_home=default_home())


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.news")
    ap.add_argument("cmd", choices=["poll", "run", "status", "verify", "demo"])
    ap.add_argument("--home")
    ap.add_argument("--until")
    ap.add_argument("--interval", type=float, default=15.0)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    home = Path(a.home) if a.home else default_home()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    if a.cmd == "demo":
        from . import demo
        rep = demo.demonstrate(a.out)
        print(demo.text(rep))
        return 0 if rep["passed"] else 1

    from .service import NewsService
    from .store import NewsStore
    if a.cmd == "verify":
        p = NewsStore(home).verify()
        print("news store %s: %s" % (home, "chain intact" if not p else "; ".join(p[:5])))
        return 0 if not p else 1

    if a.cmd == "status":
        from .risk import NewsGate
        from .service import load_config
        s = NewsStore(home)
        now = _dt.datetime.now(IST)
        latest = {}
        for h in s.health_log:
            latest[h["source"]] = h
        gate = NewsGate(s, load_config())
        active = [e for e in s.known_at(now) if gate._active(e, now) and e.severity >= 4]
        print(json.dumps({"events": len(s.events), "sources": latest, "mandatory_problems": gate.source_problems(now),
                          "active_high_severity": [{"id": e.event_id, "category": e.category, "severity": e.severity,
                                                    "symbols": e.symbols, "headline": e.headline[:100]}
                                                   for e in active][-30:]}, indent=1, default=str))
        return 0

    svc = NewsService(home, resolver=resolver())
    if a.cmd == "poll":
        for name, h in svc.poll(force=True).items():
            print("%-20s %s" % (name, json.dumps({k: h[k] for k in ("state", "items", "new", "updated", "error", "seconds")
                                                  if k in h})))
        return 0
    until = None
    if a.until:
        hh, mm = map(int, a.until.split(":"))
        until = _dt.datetime.combine(_dt.date.today(), _dt.time(hh, mm), IST)
    print("news service: polling into %s%s; Ctrl+C stops" % (home, " until %s" % a.until if a.until else ""))
    try:
        svc.run(until=until, interval=a.interval)
    except KeyboardInterrupt:
        print("stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
