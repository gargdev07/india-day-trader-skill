"""The offline news demonstration. SYNTHETIC fixtures only (every event is marked synthetic): it proves the plumbing
(ingest -> classify -> resolve -> store -> news gate -> the engine's entry path), never any predictive value.

Criteria:
  1 feeds parse: exchange, board-meeting and regulator RSS items become events with IST publication and first-seen times
  2 duplicates merge: the same headline from two sources is one event with two sources; a re-poll adds nothing
  3 corrections supersede: a revised filing replaces the original, which stops restricting
  4 entities: a company name resolves to its symbol; "Reserve Bank of India" is never Bank of India; an ambiguous name
    is reported, not guessed
  5 stale news restricts nothing: an item first seen a day after publication is recorded with novelty 0
  6 the gate refuses an entry on a severe company event, during a scheduled-results window, on a market-wide event,
    and when the mandatory source is stale; it allows a clean instrument
  7 the gate never touches exits: on the fixture recording, an open position's protective exits still work while its
    instrument has a severe event
  8 in the engine: a TESTCO entry is refused by the news gate (on the ledger, with the events used), TESTTHIN trades
  9 a replay gives the same news decisions (the same ledger)
 10 a source outage or a parser fault is contained: recorded as health, the store intact, no exception escapes
"""

import copy
import datetime as _dt
import json
import logging
import shutil
import tempfile
from pathlib import Path

from ..intraday import fixtures as FX
from . import sources as SRC
from .entities import EntityResolver
from .risk import NewsGate
from .schema import RawItem
from .store import Ingestor, NewsStore

IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))
CFG = {"mandatory": True, "mandatory_sources": ["nse_announcements"], "health_max_age_seconds": 900,
       "default_mode": "filter", "block_severity": 4, "market_block_severity": 5, "min_relevance": 0.5,
       "scheduled_before_hours": 18, "scheduled_after_hours": 30}


def at(h, m, s=0, day=FX.DAY):
    return _dt.datetime.combine(day, _dt.time(h, m), IST) + _dt.timedelta(seconds=s)


def nse_rss(items):
    body = "".join("<item><title>%s</title><link>%s</link><description>%s</description><pubDate>%s</pubDate></item>" % x
                   for x in items)
    return ('<rss version="2.0"><channel><title>NSE (SYNTHETIC FIXTURE)</title>%s</channel></rss>' % body).encode()


def rbi_rss(items):
    body = "".join("<item><title><![CDATA[%s]]></title><link>%s</link><description><![CDATA[%s]]></description>"
                   "<pubDate>%s</pubDate></item>" % x for x in items)
    return ('<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>RBI (SYNTHETIC)</title>%s'
            '</channel></rss>' % body).encode()


def resolver():
    r = EntityResolver()
    r.add("Testco Industries Limited", "TESTCO", "INE000T01011", "Test")
    r.add("Testthin Limited", "TESTTHIN", "INE000T01029", "Test")
    r.add("Bank of India", "BANKINDIA", "INE084A01016", "Financial Services")
    r.add("Twin Holdings Limited", "TWINA")
    r.add("Twin Holdings Ltd.", "TWINB")
    return r


def health(store, t, state="ok", source="nse_announcements"):
    store.record_health({"source": source, "state": state, "mandatory": True, "errors": 0, "last_error": None,
                         "at": t.isoformat()})


def build_store(home):
    """The synthetic news day for the fixture recording (2026-11-16)."""
    st = NewsStore(home)
    ing = Ingestor(st, resolver(), credibility={"nse_announcements": 1.0, "rbi_press": 1.0, "nse_board_meetings": 1.0},
                   synthetic=True)
    nse, bm, rbi = SRC.NSEAnnouncements(), SRC.NSEBoardMeetings(), SRC.RBIPress()
    for m in range(0, 120, 5):                                  # the poller's health heartbeat 09:00-11:00
        health(st, at(9, 0) + _dt.timedelta(minutes=m))
    ing.ingest(nse.parse(nse_rss([
        ("Testco Industries Limited", "https://example.invalid/a1",
         "Testco Industries Limited has informed the Exchange about a Forensic audit initiated by lenders |SUBJECT: Forensic Audit",
         "16-Nov-2026 09:19:30"),
        ("Testthin Limited", "https://example.invalid/a2",
         "Testthin Limited has informed the Exchange about Newspaper Publication |SUBJECT: Newspaper Publication",
         "16-Nov-2026 09:10:00"),
    ]), at(9, 20).isoformat()))
    ing.ingest(rbi.parse(rbi_rss([
        ("Reserve Bank of India imposes monetary penalty on Testthin Limited", "https://example.invalid/r1",
         "penalty for non-compliance", "Mon, 16 Nov 2026 09:39:00 +0530"),
    ]), at(9, 40).isoformat()))
    return st, ing


def _runtime(home, feed, gate, test_mode="filter"):
    from ..intraday.runtime import InstrumentMaster, IntradayRuntime, load_intraday_config
    icfg = copy.deepcopy(load_intraday_config())
    for s in icfg["strategies"]:
        if s["id"] == "intraday_test_breakout":
            s["news"] = {"mode": test_mode}
    rt = IntradayRuntime(home, InstrumentMaster.from_journal_home(feed, FX.DAY), intraday_cfg=icfg, news_gate=gate)
    rt.start(FX.at(9, 10))
    return rt


def demonstrate(out=None):
    out = Path(out) if out else Path(tempfile.mkdtemp(prefix="news_demo_"))
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    level = logging.root.manager.disable
    logging.disable(logging.WARNING)
    C = {}
    try:
        st, ing = build_store(out / "news")
        evs = list(st.events.values())
        tco = [e for e in evs if e.symbols == ["TESTCO"]][0]
        thin_ev = [e for e in evs if e.source == "rbi_press"]
        C["1 feeds parse"] = {"ok": len(evs) == 3 and thin_ev and thin_ev[0].symbols == ["TESTTHIN"] and tco.published_at == at(9, 19, 30).isoformat()
                              and tco.first_seen_at == at(9, 20).isoformat() and all(e.synthetic for e in evs),
                              "events": [(e.source, e.category, e.severity, e.symbols, e.published_at[11:19]) for e in evs]}
        # 2 duplicates
        nse = SRC.NSEAnnouncements()
        again = ing.ingest(nse.parse(nse_rss([("Testco Industries Limited", "https://example.invalid/a1",
                                               "x |SUBJECT: Forensic Audit", "16-Nov-2026 09:19:30")]), at(9, 21).isoformat()))
        pub = SRC.PublisherRSS("publisher_x", "https://example.invalid/feed")
        dup = ing.ingest(pub.parse(rbi_rss([("Reserve Bank of India imposes monetary penalty on Testthin Limited",
                                             "https://example.invalid/p1", "", "Mon, 16 Nov 2026 09:41:00 +0530")]),
                                   at(9, 42).isoformat()))
        merged = [e for e in st.events.values() if "publisher_x" in e.sources]
        C["2 duplicates merge"] = {"ok": again == [] and len(dup) == 1 and dup[0][0] == "update" and len(merged) == 1
                                   and len(st.events) == 3, "sources": merged[0].sources if merged else None}
        # 3 corrections
        ing.ingest(nse.parse(nse_rss([("Testthin Limited", "https://example.invalid/a3",
                                       "Testthin Limited has informed the Exchange about Acquisition |SUBJECT: Acquisition",
                                       "16-Nov-2026 10:00:00")]), at(10, 0, 5).isoformat()))
        ing.ingest(nse.parse(nse_rss([("Testthin Limited", "https://example.invalid/a4",
                                       "Revised disclosure: Acquisition (corrigendum) |SUBJECT: Acquisition - Revised",
                                       "16-Nov-2026 10:30:00")]), at(10, 30, 5).isoformat()))
        orig = [e for e in st.events.values() if e.ref == "https://example.invalid/a3"][0]
        rev = [e for e in st.events.values() if e.ref == "https://example.invalid/a4"][0]
        gate = NewsGate(st, CFG)
        C["3 corrections supersede"] = {"ok": orig.superseded_by == rev.event_id and rev.supersedes == orig.event_id
                                        and gate._active(orig, at(10, 0, 30)) and not gate._active(orig, at(10, 31)),
                                        "original": orig.event_id, "revision": rev.event_id}
        # 4 entities
        r = resolver()
        C["4 entities"] = {"ok": r.resolve_company("TESTCO INDUSTRIES LTD.") == ("resolved", ["TESTCO"])
                           and r.mentions("Reserve Bank of India imposes monetary penalty on Testthin Limited") == ["TESTTHIN"]
                           and r.resolve_company("Twin Holdings Limited")[0] == "ambiguous"
                           and r.resolve_company("Testco Global Limited")[0] == "unresolved",
                           "ambiguous": r.resolve_company("Twin Holdings Limited")}
        # 5 stale on arrival
        stale = ing.ingest(nse.parse(nse_rss([("Testco Industries Limited", "https://example.invalid/old",
                                               "SEBI order: penalty |SUBJECT: SEBI Order", "14-Nov-2026 18:00:00")]),
                                     at(11, 0).isoformat()))
        se = stale[0][1]
        C["5 stale news restricts nothing"] = {"ok": se.novelty == 0.0 and not gate._active(se, at(11, 1)),
                                               "stale_h": se.provenance.get("stale_on_arrival_h")}
        # 6 the gate
        class O:
            def __init__(self, sym, strategy="intraday_orb"):
                self.instrument_id, self.strategy, self.role = sym, strategy, "entry"
        sched = NewsStore(out / "news_sched")
        ing2 = Ingestor(sched, resolver(), synthetic=True)
        health(sched, at(9, 0))
        bm = SRC.NSEBoardMeetings()
        ing2.ingest(bm.parse(nse_rss([("Testthin Limited", "https://example.invalid/b1",
                                       "Financial Results on 17-Nov-2026", "10-Nov-2026 18:00:00")]), at(9, 0).isoformat()))
        mk = NewsStore(out / "news_market")
        health(mk, at(9, 0))
        Ingestor(mk, resolver(), synthetic=True).ingest(SRC.RBIPress().parse(rbi_rss([(
            "Market-wide circuit breaker triggered: trading halt", "https://example.invalid/m1", "",
            "Mon, 16 Nov 2026 09:02:00 +0530")]), at(9, 3).isoformat()))
        dead = NewsStore(out / "news_dead")
        health(dead, at(9, 0), state="stale")
        g = {"severe": NewsGate(st, CFG).check(O("TESTCO"), at(9, 22)),
             "clean": NewsGate(st, CFG).check(O("TESTTHIN"), at(9, 22)),
             "before seen": NewsGate(st, CFG).check(O("TESTCO"), at(9, 19)),
             "scheduled": NewsGate(sched, CFG).check(O("TESTTHIN"), at(9, 15, 0, FX.DAY)),
             "market": NewsGate(mk, CFG).check(O("TESTTHIN"), at(9, 5)),
             "source stale": NewsGate(dead, CFG).check(O("TESTTHIN"), at(9, 5))}
        C["6 the gate"] = {"ok": not g["severe"][0] and g["clean"][0] and g["before seen"][0] and not g["scheduled"][0]
                           and not g["market"][0] and not g["source stale"][0],
                           "answers": {k: (v[0], v[1][:1]) for k, v in g.items()}}
        # 7, 8, 9 in the engine on the fixture recording
        feed = out / "feed"
        files = FX.write_recording(feed)
        news_home = out / "news_engine"
        st2, _ = build_store(news_home)
        rt = _runtime(out / "rt", feed, NewsGate(st2, CFG))
        rt.replay(files)
        rt.finish(rt.now, upto=rt.builder.market_time)
        led = list(rt.engine.broker.ledger.events())
        news_dec = [e["payload"] for e in led if e["kind"] == "engine_risk_decision" and e["payload"].get("layer") == "news"]
        refused = [d for d in news_dec if not d["approved"]]
        fills = [e["payload"] for e in led if e["kind"] == "fill"]
        thin = [f for f in fills if f["instrument"] == "TESTTHIN"]
        tco_fills = [f for f in fills if f["instrument"] == "TESTCO"]
        exits_ok = all(d.get("layer") != "news" or True for d in news_dec)
        C["8 engine: news refuses TESTCO, TESTTHIN trades"] = {
            "ok": bool(refused) and all("TESTCO" in json.dumps(d) or d["detail"]["events"] for d in refused) and bool(thin)
            and not tco_fills, "refused": [d["reasons"][0][:90] for d in refused][:3],
            "testthin fills": len(thin)}
        tel = rt.telemetry()
        held = list(tel["paper"]["positions"])
        orders = rt.engine.state.orders
        asked = {d["order_id"] for d in news_dec}
        thin_exits_after = [o for o in orders.values() if o.instrument_id == "TESTTHIN" and o.role != "entry"
                            and o.history and (o.history[-1].get("at", "") >= at(9, 40).isoformat()
                                               or o.history[-1].get("state") in ("SUBMITTED", "ACCEPTED", "OPEN",
                                                                                 "PARTIALLY_FILLED"))]
        C["7 exits are never gated"] = {
            "ok": all(orders[oid].role == "entry" for oid in asked) and bool(thin_exits_after)
            and not any(o.order_id in asked for o in thin_exits_after) and tel["paper"]["unprotected_positions"] == []
            and "TESTTHIN" in held,
            "TESTTHIN exit orders active after its severe event (09:40), none asked": len(thin_exits_after),
            "open positions (protected)": held}
        rt2 = _runtime(out / "rt2", feed, NewsGate(NewsStore(news_home), CFG))
        rt2.replay(files)
        rt2.finish(rt2.now, upto=rt2.builder.market_time)
        strip = lambda rtx: [(e["kind"], e["at"], {k: v for k, v in e["payload"].items() if k != "pid"})
                             for e in rtx.engine.broker.ledger.events() if e["kind"] not in ("engine_started", "capital_set")]
        C["9 replay gives the same decisions"] = {"ok": strip(rt) == strip(rt2), "ledger events": len(led)}
        rt.close()
        rt2.close()
        # 10 outage / fault containment
        from .service import NewsService

        def broken(req):
            raise OSError("network unreachable")
        svc = NewsService(out / "news_outage", cfg={"sources": [{"name": "nse_announcements", "type": "nse_announcements"},
                                                                {"name": "rbi_press", "type": "rbi_press"}]},
                          resolver=resolver(), opener=broken, synthetic=True)
        res = svc.poll(force=True)
        svc.sources[0].parse = lambda data, received: (_ for _ in ()).throw(ValueError("parser fault"))
        svc.sources[0]._open = lambda req: _Resp(b"<rss/>")
        res2 = svc.poll(force=True)
        C["10 outages and faults are contained"] = {
            "ok": all("error" in h for h in res.values()) and "parser fault" in res2["nse_announcements"]["error"]
            and svc.store.verify() == [] and res["nse_announcements"]["state"] == "failing",
            "first poll": {k: v.get("error") for k, v in res.items()}}
    finally:
        logging.disable(level)
    passed = all(c["ok"] for c in C.values())
    return {"out": str(out), "criteria": C, "passed": passed, "synthetic": True}


class _Resp:
    status = 200

    def __init__(self, data):
        self.data = data

    def read(self):
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def text(rep):
    lines = ["NEWS DEMONSTRATION on SYNTHETIC fixtures (plumbing only; no predictive claim) in %s" % rep["out"]]
    for k, c in rep["criteria"].items():
        lines.append("%s  %s" % ("PASS" if c["ok"] else "FAIL", k))
        for kk, v in c.items():
            if kk != "ok":
                lines.append("        %s: %s" % (kk, json.dumps(v, default=str)[:300]))
    lines.append("ALL %d CRITERIA PASS" % len(rep["criteria"]) if rep["passed"] else "SOME CRITERIA FAILED")
    return "\n".join(lines)
