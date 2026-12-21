"""Operations layer (india_quant.ops): the strategy execution registry, the supervisor's measured health, the kill
switch through the control inbox, the dashboard's API and its refusals, and the complete simulated session."""

import datetime as dt
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from india_quant.engine import shadow as ESH
from india_quant.intraday import fixtures as FX
from india_quant.ops import dashboard as D
from india_quant.ops import registry as R
from india_quant.ops import report as RP
from india_quant.ops import simulate as SM
from india_quant.ops import supervisor as SV
from india_quant.strategy import registry as SR

ROOT = Path(__file__).resolve().parents[1]


def empty_homes():
    out = Path(tempfile.mkdtemp())
    return SM._homes(out)


class RegistryCompleteness(unittest.TestCase):
    def test_every_registered_version_is_in_the_catalog_with_a_venue(self):
        cat = R.catalog()
        keys = {e["key"] for e in cat}
        self.assertEqual(len(keys), len(cat))
        for k in SR.keys():
            self.assertIn(k, keys)
        for e in cat:
            self.assertIn(e["venue"], ("daily_shadow", "forward_tracker", "intraday_shadow", "retired", "research_only", "monthly_shadow"))
            if e["venue"] == "retired":                                 # fix plan B12: said why, never silent
                self.assertIn("B12", e["retired"])
            for f in ("entry", "exit", "stop", "universe", "data_source", "cadence", "gate"):
                self.assertTrue(e[f], (e["key"], f))
        self.assertEqual(len({e["id"] for e in cat if e["version"] != "runtime"}), 42)      # + momentum v2 (B9)

    def test_venue_matches_what_the_rules_need(self):
        for e in R.catalog():
            if e["kind"] in ("options", "futures"):
                self.assertEqual(e["venue"], "forward_tracker")        # never an underlying-only evaluation
                self.assertIn("F&O", e["data_source"])
            if e["kind"] == "intraday":
                self.assertIn(e["venue"], ("intraday_shadow", "retired"))
                self.assertEqual(e["timeframe"], "5m")
            if e["kind"] in ("per_stock", "cross_sectional"):
                self.assertIn(e["venue"], ("daily_shadow", "research_only", "monthly_shadow"))                   # momentum v2: research only
                self.assertEqual(e["timeframe"], "daily")

    def test_every_fo_strategy_shows_the_research_only_policy(self):
        fo = [e for e in R.catalog() if e["venue"] == "forward_tracker"]
        self.assertTrue(fo)
        self.assertTrue(all(e["gate"].startswith("RESEARCH ONLY (F&O policy, fix plan B21") for e in fo))

    def test_forward_tracker_lists_every_futures_and_options_version(self):
        from india_quant import config
        tracked = set()
        for sid in config.load("live/forward.json")["track"]:
            tracked.add(SR.get(*sid.split("@", 1)).definition.key())
        for e in R.catalog():
            if e["venue"] == "forward_tracker":
                self.assertIn(e["key"], tracked)

    def test_daily_shadow_evaluates_every_daily_cash_version(self):
        cands = ESH.candidates()
        want = {R.shadow_key(SR.REGISTRY[k]().definition) for k in SR.keys()
                if SR.REGISTRY[k]().definition.kind in ("per_stock", "cross_sectional")
                and not getattr(SR.REGISTRY[k], "HOLD_WHILE_SELECTED", False)}
        self.assertEqual(set(cands), want)                              # no version silently replaced by a newer one
        self.assertEqual(cands["breakout_20d"].definition.version, "1")
        self.assertEqual(cands["breakout_20d@2"].definition.version, "2")

    def test_intraday_shadow_loads_every_intraday_strategy(self):
        from india_quant.intraday import shadow_book as SB
        ids = {s["id"] for s in SB.shadow_intraday_config(FX.DAY, data_root=Path(tempfile.mkdtemp()))["strategies"]}
        for e in R.catalog():
            if e["venue"] == "intraday_shadow":
                self.assertIn(e["id"], ids)
                self.assertIn(e["id"], SB.shadow_strategies())

    def test_nothing_is_skipped_silently(self):
        doc = R.collect(dt.date(2026, 11, 16), empty_homes())
        self.assertEqual(len(doc["strategies"]), len(R.catalog()))
        for r in doc["strategies"]:
            self.assertFalse(r["evaluated"])
            self.assertTrue(r["reason"] and "NOT EVALUATED" in r["reason"], r["key"])
        self.assertEqual(doc["totals"]["not_evaluated"] + doc["totals"]["retired"] + doc["totals"]["research_only"],
                         len(doc["strategies"]))

    def test_report_covers_the_registry_and_separates_shadow_from_actual(self):
        h = empty_homes()
        p = RP.write(dt.date(2026, 11, 16), h)
        doc = json.loads(p.with_suffix(".json").read_text(encoding="utf-8"))
        self.assertEqual(len(doc["shadow_strategies"]), len(R.catalog()))
        self.assertIn("intraday_main_book", doc["actual_paper"])
        text = p.read_text(encoding="utf-8")
        self.assertIn("SHADOW (hypothetical)", text)
        self.assertIn("ACTUAL paper books", text)
        self.assertTrue((h["ops"] / "audit" / "2026-11-16.json").exists())


class Health(unittest.TestCase):
    def test_no_services_is_never_ready(self):
        a = SV.assess(FX.at(9, 20), empty_homes())
        self.assertEqual(a["state"], "WAITING_FOR_LOGIN")
        self.assertFalse(a["ready"])
        self.assertTrue(any("kotak_feed" in r for r in a["reasons"]))

    def test_a_pid_alone_is_not_health(self):
        h = empty_homes()
        d = h["feed"] / str(FX.DAY)
        d.mkdir(parents=True)
        (d / "status.json").write_text(json.dumps({"state": "recording", "pid": os.getpid(), "connected": True,
                                                   "written": FX.at(9, 0).isoformat()}), encoding="utf-8")
        a = SV.assess(FX.at(9, 30), h)                                   # the process is alive; its status is 30 minutes old
        c = [x for x in a["checks"] if x["name"] == "kotak_feed"][0]
        self.assertFalse(c["ok"])
        self.assertIn("last written", c["detail"])

    def test_news_failure_is_critical_and_shown(self):
        h = empty_homes()
        with open(h["news"] / "events.jsonl", "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"op": "health", "data": {"source": "nse_announcements", "state": "ok",
                                                          "at": FX.at(9, 0).isoformat()}}) + "\n")
        a = SV.assess(FX.at(9, 30), h, mandatory_news=["nse_announcements"])
        c = [x for x in a["checks"] if x["name"] == "news:nse_announcements"][0]
        self.assertFalse(c["ok"])
        self.assertTrue(c["critical"])

    def test_non_session_day(self):
        a = SV.assess(dt.datetime(2026, 11, 15, 10, 0, tzinfo=FX.at(9, 0).tzinfo), empty_homes())
        self.assertEqual(a["state"], "NO_SESSION")

    def test_supervisor_never_restarts_a_running_daily_engine(self):
        h = empty_homes()
        (h["daily"] / "engine_status.json").write_text(json.dumps({"pid": os.getpid(), "state": "running"}), encoding="utf-8")
        calls = []
        s = SV.Supervisor(h=h, spawn=lambda *a, **k: calls.append(a))
        self.assertEqual(s.ensure("daily", FX.DAY, FX.at(9, 0)), "running")
        self.assertEqual(calls, [])
        self.assertNotIn("stop", json.dumps(s.commands()))               # it has no command that stops anything


class KillSwitch(unittest.TestCase):
    def test_control_inbox_kill_blocks_entries_and_keeps_the_ledger_consistent(self):
        from india_quant.engine import service as ES
        from india_quant.intraday.runtime import InstrumentMaster, IntradayRuntime
        out = Path(tempfile.mkdtemp())
        paths = FX.write_recording(out / "feed")
        rt = IntradayRuntime(out / "home", InstrumentMaster.from_journal_home(out / "feed", FX.DAY))
        rt.start(FX.at(9, 10))
        ES.send_control(out / "home", "kill", reason="test")
        done = rt.apply_controls()
        self.assertIn("kill switch engaged", done[0][1])
        rt.replay(paths)
        rt.finish(rt.now, upto=rt.builder.market_time)
        t = rt.telemetry()
        self.assertEqual(t["paper"]["fills"], 0)
        self.assertTrue(t["paper"]["kill_switch"])
        self.assertTrue(t["paper"]["reconciliation"]["clean"])
        self.assertEqual(list((out / "home" / "inbox" / "control").glob("*.json")), [])   # applied once, moved to done/
        ES.send_control(out / "home", "stop")
        self.assertIn("not applied", rt.apply_controls()[0][1])           # the runtime is never stopped from the inbox
        rt.close()

    def test_dashboard_kill_only_queues_commands(self):
        h = empty_homes()
        out = D.control("kill", "test", h)
        self.assertEqual(set(out), {"intraday", "intraday_shadow", "daily"})
        for name in out:
            files = list((h[name] / "inbox" / "control").glob("*-kill.json"))
            self.assertEqual(len(files), 1)
            self.assertEqual(json.loads(files[0].read_text(encoding="utf-8"))["cmd"], "kill")
        self.assertIn("error", D.control("buy", "x", h))


class DashboardServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = empty_homes()
        cls.env = {k: os.environ.get(k) for k in ("INDIA_QUANT_OPS_HOME", "INDIA_QUANT_ENGINE_HOME", "INDIA_QUANT_INTRADAY_HOME",
                                                  "INDIA_QUANT_INTRADAY_SHADOW_HOME", "INDIA_QUANT_FEED_HOME",
                                                  "INDIA_QUANT_NEWS_HOME", "INDIA_QUANT_DATA_ROOT", "INDIA_QUANT_HISTORY_HOME")}
        for k, name in (("INDIA_QUANT_OPS_HOME", "ops"), ("INDIA_QUANT_ENGINE_HOME", "daily"), ("INDIA_QUANT_INTRADAY_HOME", "intraday"),
                        ("INDIA_QUANT_INTRADAY_SHADOW_HOME", "intraday_shadow"), ("INDIA_QUANT_FEED_HOME", "feed"),
                        ("INDIA_QUANT_NEWS_HOME", "news"), ("INDIA_QUANT_DATA_ROOT", "data"), ("INDIA_QUANT_HISTORY_HOME", "history")):
            os.environ[k] = str(cls.h[name])
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), D.Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        for k, v in cls.env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _req(self, path, method="GET", headers=None, body=None):
        req = urllib.request.Request("http://127.0.0.1:%d%s" % (self.port, path), method=method, headers=headers or {},
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8")

    def test_page_and_state(self):
        code, page = self._req("/")
        self.assertEqual(code, 200)
        self.assertIn("KILL SWITCH", page)
        self.assertNotIn("__TOKEN__", page)
        code, body = self._req("/api/state?date=2026-11-16")
        self.assertEqual(code, 200)
        s = json.loads(body)
        self.assertEqual(len(s["audit"]["strategies"]), len(R.catalog()))
        self.assertFalse(s["main_book"]["ran"])                          # an empty home is shown as empty, not invented
        self.assertFalse(s["kotak"]["connected"])
        self.assertIn("PAPER ONLY", s["mode"])

    def test_release_endpoint_read_only(self):
        code, body = self._req("/api/release")
        self.assertEqual(code, 200)
        result = json.loads(body)
        self.assertEqual(len(result["monthly"]), 3)
        self.assertFalse(any(r["ready"] for r in result["monthly"]))
        self.assertEqual(len(result["research"]), len(SR.keys()))
        self.assertFalse(result["live_enabled"])
        self.assertEqual(self._req("/api/release", "POST", {"X-Ops-Token": D.TOKEN}, {})[0], 404)

    def test_controls_need_the_token_and_a_local_origin(self):
        self.assertEqual(self._req("/api/kill", "POST", body={"reason": "x"})[0], 403)
        self.assertEqual(self._req("/api/kill", "POST", {"X-Ops-Token": "wrong"}, {"reason": "x"})[0], 403)
        self.assertEqual(self._req("/api/kill", "POST", {"X-Ops-Token": D.TOKEN, "Origin": "https://evil.example"}, {"reason": "x"})[0], 403)
        self.assertEqual(self._req("/api/state", headers={"Host": "evil.example"})[0], 403)
        code, body = self._req("/api/kill", "POST", {"X-Ops-Token": D.TOKEN, "Origin": "http://127.0.0.1:%d" % self.port}, {"reason": "t"})
        self.assertEqual(code, 200)
        self.assertEqual(set(json.loads(body)), {"intraday", "intraday_shadow", "daily"})

    def test_there_is_no_order_endpoint_and_no_broker_import(self):
        for path in ("/api/order", "/api/place", "/api/buy"):
            self.assertEqual(self._req(path, "POST", {"X-Ops-Token": D.TOKEN}, {})[0], 404)
        import ast
        for name in ("dashboard.py", "supervisor.py", "registry.py", "report.py"):
            tree = ast.parse((ROOT / "india_quant" / "ops" / name).read_text(encoding="utf-8"))
            mods = {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)} | \
                   {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            self.assertFalse([m for m in mods if "dryrun" in m or "orders" in m or "neo_api" in m], name)

    def test_page_escapes_what_it_shows(self):
        page = (ROOT / "india_quant" / "ops" / "dashboard.html").read_text(encoding="utf-8")
        self.assertIn("const esc=", page)
        self.assertNotIn("http://", page.replace("http://127.0.0.1", ""))   # no external script, style or font
        self.assertNotIn("https://", page)


class SimulatedSession(unittest.TestCase):
    def test_the_complete_simulated_session_passes(self):
        r = SM.run(Path(tempfile.mkdtemp()))
        self.assertTrue(r["passed"], {k: v for k, v in r["criteria"].items() if not v["ok"]})
        self.assertGreaterEqual(len(r["criteria"]), 11)


if __name__ == "__main__":
    unittest.main()



class EvaluationRecords(unittest.TestCase):
    """Every eligible 5-minute candle of every intraday strategy leaves one record; a gap is visible."""

    @classmethod
    def setUpClass(cls):
        from india_quant.intraday import shadow_book as SB
        cls.h = SM._homes(Path(tempfile.mkdtemp()))
        FX.write_recording(cls.h["feed"])
        SB.run(cls.h["intraday_shadow"], cls.h["feed"], FX.DAY, once=True, data_root=cls.h["data"])
        cls.f = R.evaluation_frequency(cls.h["intraday_shadow"], FX.DAY)
        cls.rows = [json.loads(x) for x in (cls.h["intraday_shadow"] / "evaluations" / ("%s.jsonl" % FX.DAY)).read_text(encoding="utf-8").splitlines()]

    def test_all_seven_strategies_are_evaluated_on_every_produced_candle(self):
        ids = {e["id"] for e in R.catalog() if e["venue"] == "intraday_shadow"}
        self.assertEqual(ids, {k for k in self.f if not k.startswith("__")})
        for sid in ids:
            f = self.f[sid]
            self.assertEqual(f["records"], f["candles_produced"], sid)       # one record per candle, none missed
            self.assertEqual(f["missed_count"], 0, sid)
            self.assertEqual(f["evaluated"] + f["skipped"], f["records"])
            self.assertGreater(f["feed_gap_count"], 0)                         # the fixture is not a full session: shown, not hidden

    def test_each_record_names_strategy_version_instrument_candle_result_and_reason(self):
        for r in self.rows:
            for k in ("strategy", "version", "instrument", "timeframe", "candle", "at", "result", "reason"):
                self.assertTrue(r[k], (k, r))
            self.assertIn(r["result"], ("signal", "no_signal", "skipped"))
        vers = {r["strategy"]: r["version"] for r in self.rows}
        self.assertNotIn("gap_and_go", vers)                           # retired by fix plan B10 (20 Nov): not evaluated
        self.assertEqual(vers["intraday_orb"], "runtime")
        keys = [(r["strategy"], r["instrument"], r["candle"]) for r in self.rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_a_skip_carries_its_reason_and_a_missed_candle_is_an_error(self):
        import shutil
        skipped = [r for r in self.rows if r["result"] == "skipped"]
        self.assertTrue(skipped)
        self.assertTrue(all(r["reason"].startswith(("data quality", "no fresh quote")) for r in skipped))
        p = self.h["intraday_shadow"] / "evaluations" / ("%s.jsonl" % FX.DAY)
        lines = p.read_text(encoding="utf-8").splitlines()
        first = next(x for x in lines if '"intraday_orb"' in x)
        keep = [x for x in lines if x != first]
        other = SM._homes(Path(tempfile.mkdtemp()))
        shutil.copytree(self.h["intraday_shadow"], other["intraday_shadow"], dirs_exist_ok=True)
        (other["intraday_shadow"] / "evaluations" / ("%s.jsonl" % FX.DAY)).write_text("\n".join(keep) + "\n", encoding="utf-8")
        f = R.evaluation_frequency(other["intraday_shadow"], FX.DAY)
        self.assertEqual(f["intraday_orb"]["missed_count"], 1)
        doc = R.collect(FX.DAY, other)
        g = next(r for r in doc["strategies"] if r["key"].split("@")[0] == "intraday_orb")
        self.assertTrue(any("MISSED EVALUATIONS" in e for e in g["errors"]))

    def test_records_do_not_touch_the_ledger(self):
        from india_quant.intraday import demo as ID
        from india_quant.intraday.runtime import InstrumentMaster, IntradayRuntime
        out = Path(tempfile.mkdtemp())
        paths = FX.write_recording(out / "feed")
        a = ID.run(out / "a", out / "feed", paths)
        b = IntradayRuntime(out / "b", InstrumentMaster.from_journal_home(out / "feed", FX.DAY))
        for st in b.engine.strategies.values():
            st.eval_sink = None                                                # the same session without the records
        b.start(FX.at(9, 10))
        b.replay(paths)
        b.finish(b.now, upto=b.builder.market_time)
        ea = [(e["kind"], e["payload"].get("order_id"), e["payload"].get("instrument_id")) for e in a.engine.broker.ledger.events()]
        eb = [(e["kind"], e["payload"].get("order_id"), e["payload"].get("instrument_id")) for e in b.engine.broker.ledger.events()]
        a.close()
        b.close()
        self.assertEqual(ea, eb)
        self.assertFalse((out / "b" / "evaluations").exists())

    def test_dashboard_matches_the_records(self):
        from india_quant.ops import verify as V
        r = V.run(FX.DAY, self.h)
        self.assertTrue(r["passed"], [c for c in r["checks"] if not c["match"]])
        self.assertGreater(r["total"], 12)
        # 20 Nov 2026: the lifetime order counter was compared with one session's records (26 vs 12)
        self.assertTrue(any("book counter, this session" in c["figure"] for c in r["checks"]))


class Freeze(unittest.TestCase):
    def test_a_change_after_the_freeze_is_seen(self):
        from india_quant.ops import freeze as F
        root = Path(tempfile.mkdtemp())
        (root / "india_quant").mkdir()
        (root / "india_quant" / "a.py").write_text("x = 1\n", encoding="utf-8")
        h = {"ops": root / "ops"}
        self.assertFalse(F.check(h, root)["frozen"])
        F.write(h, root)
        self.assertTrue(F.check(h, root)["clean"])
        (root / "india_quant" / "a.py").write_text("x = 2\n", encoding="utf-8")
        (root / "india_quant" / "b.py").write_text("y = 1\n", encoding="utf-8")
        r = F.check(h, root)
        self.assertEqual((r["clean"], r["changed"], r["added"]), (False, ["india_quant/a.py"], ["india_quant/b.py"]))
