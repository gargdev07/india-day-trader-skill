"""News intelligence (india_quant.news): adapters and timestamps, classification, entity resolution, deduplication,
corrections, stale news, source outages and rate limits, the append-only store, the news gate (each rule and mode,
no look-ahead), the engine's entry path (exits never asked; a failing gate refuses new entries), telemetry health and
mutation checks that each safeguard is actually tested. Every fixture is SYNTHETIC."""

import datetime as dt
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from india_quant.news import classify as CL
from india_quant.news import demo as D
from india_quant.news import sources as SRC
from india_quant.news.entities import EntityResolver, norm_name
from india_quant.news.risk import NewsGate
from india_quant.news.schema import NewsEvent, RawItem, event_id
from india_quant.news.service import NewsService
from india_quant.news.store import Ingestor, NewsStore

IST = D.IST
at = D.at
CFG = D.CFG


class O:
    def __init__(self, sym, strategy="intraday_orb", role="entry"):
        self.instrument_id, self.strategy, self.role = sym, strategy, role


def tmp():
    return Path(tempfile.mkdtemp(prefix="news_test_"))


def store_with_health(t=None, state="ok"):
    st = NewsStore(tmp())
    D.health(st, t or at(9, 0), state=state)
    return st


def nse_item(company, subject, pub, ref, desc=None):
    return (company, ref, desc or "%s has informed the Exchange |SUBJECT: %s" % (company, subject), pub)


def ingest_nse(ing, items, received):
    return ing.ingest(SRC.NSEAnnouncements().parse(D.nse_rss(items), received.isoformat()))


class Parsing(unittest.TestCase):
    def test_nse_time_is_ist(self):
        self.assertEqual(SRC.parse_nse_time("16-Nov-2026 00:38:35"), "2026-11-16T00:38:35+05:30")
        self.assertIsNone(SRC.parse_nse_time("not a time"))

    def test_rfc822_converts_to_ist_and_assumes_ist_without_zone(self):
        self.assertEqual(SRC.parse_rfc822("Mon, 16 Nov 2026 04:00:00 +0000"), "2026-11-16T09:30:00+05:30")
        self.assertEqual(SRC.parse_rfc822("Mon, 16 Nov 2026 09:30:00"), "2026-11-16T09:30:00+05:30")
        self.assertIsNone(SRC.parse_rfc822("garbage"))

    def test_sebi_time_formats(self):
        self.assertEqual(SRC.parse_sebi_time("15 Nov 2026 22:00:06"), "2026-11-15T22:00:06+05:30")
        self.assertEqual(SRC.parse_sebi_time("15 Nov, 2026"), "2026-11-15T00:00:00+05:30")

    def test_nse_announcement_company_and_subject(self):
        items = SRC.NSEAnnouncements().parse(D.nse_rss([nse_item("Testco Industries Limited", "Forensic Audit",
                                                                 "16-Nov-2026 09:19:30", "u1")]), at(9, 20).isoformat())
        self.assertEqual(len(items), 1)
        i = items[0]
        self.assertEqual((i.company, i.subject, i.published_at), ("Testco Industries Limited", "Forensic Audit",
                                                                   at(9, 19, 30).isoformat()))
        self.assertEqual(i.received_at, at(9, 20).isoformat())

    def test_board_meeting_date(self):
        items = SRC.NSEBoardMeetings().parse(D.nse_rss([("Testthin Limited", "b1", "Financial Results on 17-Nov-2026",
                                                         "10-Nov-2026 18:00:00")]), at(9, 0).isoformat())
        self.assertEqual(items[0].raw["meeting_date"], "2026-11-17T00:00:00+05:30")

    def test_cp1252_and_replacement_characters(self):
        data = b'<rss><channel><item><title>RBI\x92s policy</title><pubDate>Mon, 16 Nov 2026 09:00:00 +0530</pubDate>' \
               b'</item></channel></rss>'
        self.assertEqual(SRC.RBIPress().parse(data, at(9, 1).isoformat())[0].headline, "RBI’s policy")
        self.assertEqual(SRC._clean("RBI�s policy"), "RBI's policy")

    def test_invalid_xml_is_a_source_error(self):
        with self.assertRaises(SRC.SourceError):
            SRC.RBIPress().parse(b"<rss><channel><item>", at(9, 0).isoformat())

    def test_publisher_keeps_headlines_only(self):
        items = SRC.PublisherRSS("p", "https://example.invalid").parse(
            D.rbi_rss([("Headline", "l", "article text", "Mon, 16 Nov 2026 09:00:00 +0530")]), at(9, 1).isoformat())
        self.assertEqual(items[0].body, "")

    def test_event_id_is_stable(self):
        a = event_id("s", None, "Hello,  World", "t")
        self.assertEqual(a, event_id("s", None, "hello world", "t"))
        self.assertNotEqual(a, event_id("s2", None, "hello world", "t"))


class Classification(unittest.TestCase):
    def test_headline_decides(self):
        c = CL.classify("Testco: Forensic Audit", "nse_announcements")
        self.assertEqual((c["category"], c["severity"]), ("fraud_investigation", 5))

    def test_body_only_match_is_low_confidence_and_capped(self):
        c = CL.classify("Testco: Something", "nse_announcements", body="the lenders started a forensic audit")
        self.assertLessEqual(c["severity"], 3)
        self.assertLessEqual(c["confidence"], 0.4)
        self.assertTrue(c["rule"].endswith("b"))

    def test_rbi_penalty_on_a_company_is_regulatory_action(self):
        c = CL.classify("Reserve Bank of India imposes monetary penalty on Testthin Limited", "rbi_press")
        self.assertEqual(c["category"], "regulatory_action")

    def test_deterministic_and_versioned(self):
        a = CL.classify("Market-wide circuit breaker triggered", "rbi_press")
        self.assertEqual(a, CL.classify("Market-wide circuit breaker triggered", "rbi_press"))
        self.assertEqual(a["category"], "market_wide_risk")


class Entities(unittest.TestCase):
    def setUp(self):
        self.r = D.resolver()
        self.r.add("Infosys Limited", "INFY")

    def test_norm_name(self):
        self.assertEqual(norm_name("The Testco Industries Ltd."), "testco industries")

    def test_resolve_and_ambiguous_and_unresolved(self):
        self.assertEqual(self.r.resolve_company("TESTCO INDUSTRIES LTD."), ("resolved", ["TESTCO"]))
        self.assertEqual(self.r.resolve_company("Twin Holdings Limited"), ("ambiguous", ["TWINA", "TWINB"]))
        self.assertEqual(self.r.resolve_company("Testco Global Limited"), ("unresolved", []))

    def test_reserve_bank_is_never_bank_of_india(self):
        self.assertEqual(self.r.mentions("Reserve Bank of India imposes monetary penalty on Testthin Limited"),
                         ["TESTTHIN"])
        self.assertEqual(self.r.mentions("Bank of India raises funds"), ["BANKINDIA"])

    def test_one_word_names_need_capitals_and_word_boundaries(self):
        self.assertEqual(self.r.mentions("Infosys wins large deal"), ["INFY"])
        self.assertEqual(self.r.mentions("infosys wins large deal"), [])
        self.assertEqual(self.r.mentions("Infosyst unrelated"), [])

    def test_ambiguous_names_are_not_guessed_in_text(self):
        self.assertEqual(self.r.mentions("Twin Holdings announces results"), [])


class Ingestion(unittest.TestCase):
    def setUp(self):
        self.st, self.ing = D.build_store(tmp())

    def test_events_and_scopes(self):
        evs = list(self.st.events.values())
        self.assertEqual(len(evs), 3)
        rbi = [e for e in evs if e.source == "rbi_press"][0]
        self.assertEqual((rbi.scope, rbi.symbols, rbi.relevance), ("company", ["TESTTHIN"], 0.8))
        self.assertTrue(all(e.synthetic for e in evs))

    def test_repoll_adds_nothing(self):
        out = ingest_nse(self.ing, [("Testco Industries Limited", "https://example.invalid/a1", "x |SUBJECT: Forensic Audit",
                                     "16-Nov-2026 09:19:30")], at(9, 25))
        self.assertEqual(out, [])
        self.assertEqual(len(self.st.events), 3)

    def test_cross_source_duplicate_merges(self):
        pub = SRC.PublisherRSS("publisher_x", "https://example.invalid/feed")
        out = self.ing.ingest(pub.parse(D.rbi_rss([("Reserve Bank of India imposes monetary penalty on Testthin Limited",
                                                    "p1", "", "Mon, 16 Nov 2026 09:45:00 +0530")]), at(9, 46).isoformat()))
        self.assertEqual(out[0][0], "update")
        self.assertEqual(out[0][1].sources, ["publisher_x", "rbi_press"])
        self.assertEqual(len(self.st.events), 3)

    def test_correction_supersedes_and_stops_restricting(self):
        ingest_nse(self.ing, [nse_item("Testthin Limited", "Acquisition", "16-Nov-2026 10:00:00", "c1")], at(10, 0, 5))
        ingest_nse(self.ing, [nse_item("Testthin Limited", "Acquisition - Revised", "16-Nov-2026 10:30:00", "c2",
                                       "Revised disclosure (corrigendum) |SUBJECT: Acquisition - Revised")], at(10, 30, 5))
        orig = [e for e in self.st.events.values() if e.ref == "c1"][0]
        rev = [e for e in self.st.events.values() if e.ref == "c2"][0]
        self.assertEqual((orig.superseded_by, rev.supersedes), (rev.event_id, orig.event_id))
        g = NewsGate(self.st, CFG)
        self.assertTrue(g._active(orig, at(10, 1)))          # before the revision was seen
        self.assertFalse(g._active(orig, at(10, 31)))

    def test_stale_on_arrival_restricts_nothing(self):
        out = ingest_nse(self.ing, [nse_item("Testco Industries Limited", "SEBI Order", "14-Nov-2026 18:00:00", "old",
                                             "SEBI order: penalty |SUBJECT: SEBI Order")], at(11, 0))
        e = out[0][1]
        self.assertEqual(e.novelty, 0.0)
        self.assertFalse(NewsGate(self.st, CFG)._active(e, at(11, 1)))

    def test_unattributed_regulator_item_restricts_nothing(self):
        st = store_with_health()
        out = Ingestor(st, D.resolver(), synthetic=True).ingest(SRC.RBIPress().parse(D.rbi_rss([(
            "RBI imposes penalty on an unnamed co-operative bank", "u", "", "Mon, 16 Nov 2026 09:00:00 +0530")]),
            at(9, 1).isoformat()))
        e = out[0][1]
        self.assertEqual((e.scope, e.relevance), ("company", 0.0))
        self.assertTrue(NewsGate(st, CFG).check(O("TESTCO"), at(9, 5))[0])

    def test_unresolved_company_restricts_no_symbol(self):
        st = store_with_health()
        out = ingest_nse(Ingestor(st, D.resolver(), synthetic=True),
                         [nse_item("Unknown Co Limited", "Forensic Audit", "16-Nov-2026 09:00:00", "u2")], at(9, 1))
        self.assertEqual((out[0][1].entity_status, out[0][1].symbols), ("unresolved", []))

    def test_replay_determinism(self):
        st2, _ = D.build_store(tmp())
        self.assertEqual([e.to_dict() for e in self.st.events.values()], [e.to_dict() for e in st2.events.values()])

    def test_roundtrip(self):
        e = next(iter(self.st.events.values()))
        self.assertEqual(NewsEvent.from_dict(json.loads(json.dumps(e.to_dict()))).to_dict(), e.to_dict())


class Store(unittest.TestCase):
    def test_restart_reloads_everything(self):
        home = tmp()
        st, _ = D.build_store(home)
        again = NewsStore(home)
        self.assertEqual(sorted(again.events), sorted(st.events))
        self.assertEqual(len(again.health_log), len(st.health_log))
        self.assertEqual(again.last, st.last)

    def test_chain_detects_tampering(self):
        home = tmp()
        D.build_store(home)
        st = NewsStore(home)
        self.assertEqual(st.verify(), [])
        p = home / "events.jsonl"
        text = p.read_text(encoding="utf-8").replace("Forensic", "Friendly", 1)
        p.write_text(text, encoding="utf-8")
        self.assertTrue(st.verify())

    def test_refresh_reads_another_writer(self):
        home = tmp()
        reader = NewsStore(home)
        writer = NewsStore(home)
        D.health(writer, at(9, 0))
        self.assertEqual(reader.refresh(), 1)
        self.assertEqual(reader.refresh(), 0)

    def test_partial_line_is_read_later(self):
        home = tmp()
        w = NewsStore(home)
        D.health(w, at(9, 0))
        r = NewsStore(home)
        with open(home / "events.jsonl", "a", encoding="utf-8") as f:
            f.write('{"seq": 2, "op": "hea')
        self.assertEqual(r.refresh(), 0)

    def test_queries_never_look_ahead(self):
        st, _ = D.build_store(tmp())
        self.assertEqual(st.for_symbol("TESTCO", at(9, 19, 59)), [])
        self.assertEqual(len(st.for_symbol("TESTCO", at(9, 20))), 1)


class Gate(unittest.TestCase):
    def setUp(self):
        self.st, _ = D.build_store(tmp())

    def test_severe_company_event_refuses_with_its_evidence(self):
        ok, reasons, detail = NewsGate(self.st, CFG).check(O("TESTCO"), at(9, 22))
        self.assertFalse(ok)
        self.assertIn("fraud_investigation", reasons[0])
        self.assertEqual(detail["events"][0]["category"], "fraud_investigation")
        self.assertTrue(detail["events"][0]["synthetic"])

    def test_before_first_seen_is_allowed(self):
        self.assertTrue(NewsGate(self.st, CFG).check(O("TESTCO"), at(9, 19, 59))[0])     # published 09:19:30, seen 09:20

    def test_expired_event_no_longer_restricts(self):
        later = at(9, 22) + dt.timedelta(hours=73)                 # fraud_investigation decays after 72 h
        D.health(self.st, later - dt.timedelta(minutes=1))
        self.assertTrue(NewsGate(self.st, CFG).check(O("TESTCO"), later)[0])

    def test_clean_instrument_allowed(self):
        self.assertEqual(NewsGate(self.st, CFG).check(O("TESTTHIN"), at(9, 22))[:2], (True, []))

    def test_mandatory_source_stale_failing_missing_or_old(self):
        for st, when in ((store_with_health(state="stale"), at(9, 5)), (store_with_health(state="failing"), at(9, 5)),
                         (NewsStore(tmp()), at(9, 5)), (store_with_health(at(9, 0)), at(9, 30))):
            ok, reasons, _ = NewsGate(st, CFG).check(O("TESTTHIN"), when)
            self.assertFalse(ok, reasons)

    def test_health_from_the_future_is_not_used(self):
        st = NewsStore(tmp())
        D.health(st, at(10, 0))
        self.assertTrue(NewsGate(st, CFG).source_problems(at(9, 59)))

    def test_recovery_after_outage(self):
        st = store_with_health(at(9, 0), state="failing")
        D.health(st, at(9, 10))
        self.assertTrue(NewsGate(st, CFG).check(O("TESTTHIN"), at(9, 11))[0])

    def test_market_wide_event_refuses_everything(self):
        st = store_with_health()
        Ingestor(st, D.resolver(), synthetic=True).ingest(SRC.RBIPress().parse(D.rbi_rss([(
            "Market-wide circuit breaker triggered: trading halt", "m", "", "Mon, 16 Nov 2026 09:02:00 +0530")]),
            at(9, 3).isoformat()))
        self.assertFalse(NewsGate(st, CFG).check(O("ANYTHING"), at(9, 5))[0])
        self.assertTrue(NewsGate(st, CFG).check(O("ANYTHING"), at(9, 2, 30))[0])

    def test_scheduled_window(self):
        st = store_with_health(at(9, 0, 0, dt.date(2026, 11, 16)))
        Ingestor(st, D.resolver(), synthetic=True).ingest(SRC.NSEBoardMeetings().parse(D.nse_rss([(
            "Testthin Limited", "b1", "Financial Results on 17-Nov-2026", "10-Nov-2026 18:00:00")]), at(9, 0).isoformat()))
        self.assertFalse(NewsGate(st, CFG).check(O("TESTTHIN"), at(9, 5))[0])           # 16 Nov 09:05 is in the window
        D.health(st, at(9, 0) - dt.timedelta(days=2))
        early = at(9, 5) - dt.timedelta(days=1)
        self.assertTrue(all("scheduled" not in r for r in NewsGate(st, CFG).check(O("TESTTHIN"), early)[1]))

    def test_modes(self):
        cfgs = {"ignore": {"news": {"mode": "ignore"}}, "event_restrict": {"news": {"mode": "event_restrict"}},
                "confirm": {"news": {"mode": "confirm"}}}
        g = NewsGate(self.st, CFG, strategy_cfg=lambda sid: cfgs.get(sid))
        self.assertTrue(g.check(O("TESTCO", "ignore"), at(9, 22))[0])                   # company events ignored
        self.assertTrue(g.check(O("TESTCO", "event_restrict"), at(9, 22))[0])           # only scheduled windows
        self.assertFalse(g.check(O("TESTCO", "filter_default"), at(9, 22))[0])
        ok, reasons, _ = g.check(O("TESTTHIN", "confirm"), at(9, 22))
        self.assertFalse(ok)
        self.assertIn("no confirming news", reasons[0])

    def test_ignore_mode_still_fails_closed_on_sources(self):
        st = store_with_health(state="stale")
        g = NewsGate(st, CFG, strategy_cfg=lambda sid: {"news": {"mode": "ignore"}})
        self.assertFalse(g.check(O("TESTTHIN"), at(9, 5))[0])

    def test_the_gate_never_changes_the_store(self):
        before = (self.st.path.read_bytes(), self.st.seq)
        NewsGate(self.st, CFG).check(O("TESTCO"), at(9, 22))
        self.assertEqual(before, (self.st.path.read_bytes(), self.st.seq))


class Service(unittest.TestCase):
    CFG = {"sources": [{"name": "nse_announcements", "type": "nse_announcements", "mandatory": True}]}

    def opener_for(self, results):
        calls = iter(results)

        def opener(req):
            r = next(calls)
            if isinstance(r, Exception):
                raise r
            return _Resp(r[0], r[1])
        return opener

    def test_outage_is_recorded_and_recovers(self):
        clock = [at(9, 0).timestamp()]
        body = D.nse_rss([nse_item("Testco Industries Limited", "Forensic Audit", "16-Nov-2026 09:00:00", "s1")])
        svc = NewsService(tmp(), cfg=self.CFG, resolver=D.resolver(), clock=lambda: clock[0], synthetic=True,
                          opener=self.opener_for([OSError("network unreachable"), (200, body)]))
        h = svc.poll(force=True)["nse_announcements"]
        self.assertEqual(h["state"], "failing")
        self.assertIn("network unreachable", h["error"])
        self.assertEqual(len(svc.store.events), 0)
        clock[0] += 120
        h = svc.poll(force=True)["nse_announcements"]
        self.assertEqual((h["state"], h["new"]), ("ok", 1))
        self.assertEqual(svc.store.verify(), [])

    def test_429_backs_off(self):
        svc = NewsService(tmp(), cfg=self.CFG, resolver=D.resolver(), clock=lambda: at(9, 0).timestamp(),
                          opener=self.opener_for([(429, b"")]))
        before = svc.sources[0].min_interval
        h = svc.poll(force=True)["nse_announcements"]
        self.assertIn("429", h["error"])
        self.assertEqual(svc.sources[0].min_interval, before * 2)

    def test_parser_fault_is_contained(self):
        svc = NewsService(tmp(), cfg=self.CFG, resolver=D.resolver(), clock=lambda: at(9, 0).timestamp(),
                          opener=self.opener_for([(200, b"<not xml")]))
        h = svc.poll(force=True)["nse_announcements"]
        self.assertIn("error", h)
        self.assertEqual(len(svc.store.health_log), 1)

    def test_rate_limit_respected(self):
        clock = [at(9, 0).timestamp()]
        body = D.nse_rss([])
        svc = NewsService(tmp(), cfg=self.CFG, resolver=D.resolver(), clock=lambda: clock[0],
                          opener=self.opener_for([(200, body), (200, body)]))
        self.assertEqual(len(svc.poll()), 1)
        clock[0] += 10
        self.assertEqual(svc.poll(), {})                 # not due yet: nothing is fetched

    def test_no_credentials_or_cookies_are_sent(self):
        seen = []

        def opener(req):
            seen.append(dict(req.header_items()))
            return _Resp(200, D.nse_rss([]))
        NewsService(tmp(), cfg=self.CFG, resolver=D.resolver(), opener=opener).poll(force=True)
        keys = {k.lower() for k in seen[0]}
        self.assertFalse(keys & {"cookie", "authorization"})


class _Resp(io.BytesIO):
    def __init__(self, status, data):
        super().__init__(data)
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class EngineIntegration(unittest.TestCase):
    def test_demo_criteria(self):
        rep = D.demonstrate(tmp() / "demo")
        failed = [k for k, v in rep["criteria"].items() if not v["ok"]] if "criteria" in rep else []
        self.assertTrue(rep["passed"], failed)

    def test_failing_gate_refuses_new_entries_and_is_never_asked_about_exits(self):
        from india_quant.intraday import fixtures as FX
        asked = []

        class Broken:
            name = "news"
            cfg = {}

            def check(self, order, now):
                asked.append(order.role)
                raise RuntimeError("store unreadable")

            def source_problems(self, now):
                return []

            store = mock.Mock(events={})
        out = tmp()
        files = FX.write_recording(out / "feed")
        rt = D._runtime(out / "rt", out / "feed", Broken())
        rt.replay(files)
        rt.finish(rt.now, upto=rt.builder.market_time)
        led = list(rt.engine.broker.ledger.events())
        dec = [e["payload"] for e in led if e["kind"] == "engine_risk_decision" and e["payload"].get("layer") == "news"]
        fills = [e["payload"] for e in led if e["kind"] == "fill"]
        rt.close()
        self.assertTrue(dec)
        self.assertTrue(all(not d["approved"] and "failed" in d["reasons"][0] for d in dec))
        self.assertEqual(set(asked), {"entry"})
        self.assertEqual(fills, [])                      # nothing entered, so nothing to exit

    def test_daily_engine_has_no_gate_by_default(self):
        import inspect
        from india_quant.engine import engine as E
        self.assertIn("entry_gates=None", inspect.signature(E.Engine.__init__).__str__().replace(" ", ""))


class Telemetry(unittest.TestCase):
    def test_stale_mandatory_source_degrades_health(self):
        from india_quant.intraday import fixtures as FX
        out = tmp()
        files = FX.write_recording(out / "feed")
        rt = D._runtime(out / "rt", out / "feed", NewsGate(store_with_health(at(8, 0)), CFG))
        rt.replay(files[:1])
        t = rt.telemetry()
        rt.close()
        self.assertTrue(t["news"]["mandatory_source_problems"])
        self.assertEqual(t["health"]["status"], "degraded")
        self.assertTrue(any(r.startswith("news:") for r in t["health"]["reasons"]))


class Mutations(unittest.TestCase):
    """Each safeguard removed in turn: the property that guards it must then fail (the tests are not vacuous)."""

    def setUp(self):
        self.st, _ = D.build_store(tmp())

    def test_without_first_seen_filter_there_is_look_ahead(self):
        g = NewsGate(self.st, CFG)
        with mock.patch.object(NewsStore, "for_symbol", lambda s, sym, now: [s.events[i] for i in s.by_symbol.get(sym, [])]), \
                mock.patch.object(NewsGate, "_active", lambda self, e, now: True):
            self.assertFalse(g.check(O("TESTCO"), at(9, 19))[0])          # mutated: refused on news not yet seen
        self.assertTrue(g.check(O("TESTCO"), at(9, 19))[0])

    def test_without_fail_closed_a_stale_source_would_pass(self):
        st = store_with_health(state="stale")
        with mock.patch.object(NewsGate, "source_problems", lambda self, now: []):
            self.assertTrue(NewsGate(st, CFG).check(O("TESTTHIN"), at(9, 5))[0])
        self.assertFalse(NewsGate(st, CFG).check(O("TESTTHIN"), at(9, 5))[0])

    def test_without_institution_stoplist_reserve_bank_matches_bank_of_india(self):
        import india_quant.news.entities as EN
        r = D.resolver()
        with mock.patch.object(EN, "INSTITUTIONS", ()):
            self.assertIn("BANKINDIA", r.mentions("Reserve Bank of India imposes penalty on Testthin Limited"))
        self.assertNotIn("BANKINDIA", r.mentions("Reserve Bank of India imposes penalty on Testthin Limited"))

    def test_without_supersede_check_a_corrected_filing_still_restricts(self):
        tco = [x for x in self.st.events.values() if x.symbols == ["TESTCO"]][0]
        e = NewsEvent.from_dict(tco.to_dict())
        self.st.events["Nfix"] = NewsEvent.from_dict(dict(e.to_dict(), event_id="Nfix", superseded_by=None))
        e.superseded_by = "Nfix"
        g = NewsGate(self.st, CFG)
        self.assertFalse(g._active(e, at(12, 0)))                  # the safeguard
        e.superseded_by = None                                     # mutated: the link removed
        self.assertTrue(g._active(e, at(12, 0)))

    def test_without_the_role_check_the_gate_would_be_asked_about_exits(self):
        import inspect
        from india_quant.engine import engine as E
        src = inspect.getsource(E.Engine._route)
        self.assertIn('order.role == "entry" and not self._reducing(order)', src)

    def test_without_exception_handling_a_gate_error_would_escape(self):
        import inspect
        from india_quant.engine import engine as E
        src = inspect.getsource(E.Engine._entry_gates)
        self.assertIn("except Exception", src)
        self.assertIn("ok, reasons, detail = False", src)


if __name__ == "__main__":
    unittest.main()


class TelemetryReadsFreshHealth(unittest.TestCase):
    """16 Nov live: with no entries asked, the runtime's telemetry read the news store as of its start and reported
    the mandatory source stale while the news service was polling every minute."""

    def test_telemetry_refreshes_the_store(self):
        from india_quant.intraday import fixtures as FX
        out = tmp()
        files = FX.write_recording(out / "feed")
        news_home = out / "news"
        st = NewsStore(news_home)
        D.health(st, at(8, 0))                                     # stale by the session's first ticks
        rt = D._runtime(out / "rt", out / "feed", NewsGate(NewsStore(news_home), CFG))
        rt.replay(files[:1])
        self.assertTrue(rt.telemetry()["news"]["mandatory_source_problems"])
        writer = NewsStore(news_home)                              # the news service, another process, reports later
        D.health(writer, rt.now)
        t = rt.telemetry()
        rt.close()
        self.assertEqual(t["news"]["mandatory_source_problems"], [])
