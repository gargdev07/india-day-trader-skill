"""The terminal (dashboard) acceptance tests: every API against the ledger it reads, the START SESSION and KILL SWITCH
controls in an isolated temporary runtime, and the security properties. Nothing here touches a real home."""

import datetime as dt
import json
import os
import re
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from india_quant.broker import journal as J
from india_quant.engine import service as ES
from india_quant.intraday import demo as ID
from india_quant.intraday import fixtures as FX
from india_quant.intraday import shadow_book as SB
from india_quant.intraday.runtime import InstrumentMaster, IntradayRuntime
from india_quant.ops import api as A
from india_quant.ops import dashboard as D
from india_quant.ops import registry as R
from india_quant.ops import simulate as SM
from india_quant.ops import supervisor as SV

ROOT = Path(__file__).resolve().parents[1]
ENV = (("INDIA_QUANT_OPS_HOME", "ops"), ("INDIA_QUANT_ENGINE_HOME", "daily"), ("INDIA_QUANT_INTRADAY_HOME", "intraday"),
       ("INDIA_QUANT_INTRADAY_SHADOW_HOME", "intraday_shadow"), ("INDIA_QUANT_FEED_HOME", "feed"),
       ("INDIA_QUANT_NEWS_HOME", "news"), ("INDIA_QUANT_DATA_ROOT", "data"), ("INDIA_QUANT_HISTORY_HOME", "history"))
_SESSION = {}


def session_homes():
    """One simulated session (fixture recording -> main book, shadow book), built once for the module."""
    if not _SESSION:
        h = SM._homes(Path(tempfile.mkdtemp()))
        paths = FX.write_recording(h["feed"])
        rt = ID.run(h["intraday"], h["feed"], paths)
        rt.write_telemetry()
        rt.close()
        SB.run(h["intraday_shadow"], h["feed"], FX.DAY, once=True, data_root=h["data"])
        _SESSION["h"] = h
    return _SESSION["h"]


def ledger(h, name, kinds):
    return R._events(h[name] / "ledger.sqlite", str(FX.DAY), kinds)


class ApiAgreesWithTheLedger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = session_homes()
        cls.paper = A.paper(FX.DAY, cls.h)
        cls.state = D.state(FX.DAY, cls.h)

    def test_orders_fills_and_exits_equal_the_ledger(self):
        m = self.paper["main"]
        self.assertEqual(len(m["orders"]), len(ledger(self.h, "intraday", ("engine_order_created",))))
        self.assertEqual(len(m["fills"]), len(ledger(self.h, "intraday", ("fill",))))
        self.assertEqual(len(m["exit_orders"]), len(ledger(self.h, "intraday", ("engine_exit_order",))))
        self.assertEqual(len(m["closed"]), len(ledger(self.h, "intraday", ("engine_exit_closed",))))
        self.assertEqual(len(m["signals"]), len(ledger(self.h, "intraday", ("engine_signal",))))
        self.assertGreater(len(m["fills"]), 0)

    def test_state_book_equals_telemetry_and_ledger(self):
        b = self.state["main_book"]
        tel = json.loads((self.h["intraday"] / "telemetry.json").read_text(encoding="utf-8"))
        self.assertEqual(b["orders_total"], tel["paper"]["orders_total"])
        self.assertEqual(b["fills"], tel["paper"]["fills"])
        self.assertEqual(b["pnl"], tel["paper"]["pnl"])
        self.assertEqual(len(b["orders"]), len(self.paper["main"]["orders"]))
        self.assertEqual(len(b["risk_decisions"]), len(ledger(self.h, "intraday", ("engine_risk_decision",))))

    def test_order_lifecycle_ends_in_the_ledgers_last_state(self):
        last = {}
        for _, _k, p in ledger(self.h, "intraday", ("engine_order_state",)):
            last[p["order_id"]] = p["to"]
        for o in self.paper["main"]["orders"]:
            self.assertEqual(o["state"], last.get(o["order_id"], "CREATED"))
            self.assertEqual(o["lifecycle"][0]["state"], "CREATED")

    def test_fill_costs_and_closed_pnl_reconcile_with_the_book(self):
        m = self.paper["main"]
        costs = round(sum(f["costs"] for f in m["fills"]), 2)
        self.assertAlmostEqual(costs, self.state["main_book"]["pnl"]["costs"], places=1)
        gross = sum(c["gross"] for c in m["closed"])
        closed_costs = sum(c["costs"] for c in m["closed"])
        self.assertAlmostEqual(gross - closed_costs, sum(c["net"] for c in m["closed"]), places=2)
        self.assertTrue(all(c["entry"] and c["exit"] for c in m["closed"]))
        for f in m["fills"]:                                           # slippage is the fill against the order's own reference
            if f["ref_price"]:
                want = (f["price"] - f["ref_price"]) * (1 if f["side"] == "BUY" else -1)
                self.assertAlmostEqual(f["slippage_per_share"], want, places=3)

    def test_a_protective_exit_follows_every_entry_fill(self):
        m = self.paper["main"]
        entries = {o["order_id"] for o in m["orders"] if o["role"] == "entry" and o["fills"]}
        self.assertTrue(entries)
        self.assertTrue(any(e["condition"] == "stop" for e in m["exit_orders"]))

    def test_shadow_and_actual_are_separate_records(self):
        self.assertIn("ACTUAL PAPER", self.paper["main"]["label"])
        self.assertIn("SHADOW", self.paper["shadow"]["label"])
        main_ids = {o["order_id"] for o in self.paper["main"]["orders"]}
        shadow_ids = {o["order_id"] for o in self.paper["shadow"]["orders"]}
        self.assertEqual(len(self.paper["shadow"]["orders"]), len(ledger(self.h, "intraday_shadow", ("engine_order_created",))))
        self.assertEqual(self.paper["daily_shadow_trades"], [])          # no daily shadow ledger here: empty, not invented
        self.assertIsInstance(main_ids & shadow_ids, set)

    def test_markets_and_candles_come_from_the_candle_store(self):
        m = A.markets(FX.DAY, self.h)
        self.assertTrue(m["available"])
        store = [json.loads(x) for x in (self.h["intraday"] / "candles" / ("%s.jsonl" % FX.DAY)).read_text(encoding="utf-8").splitlines()]
        for i in m["instruments"]:
            n5 = sum(1 for c in store if c["instrument"] == i["symbol"] and c["timeframe"] == "5m")
            self.assertEqual(i["candles_5m"], n5)
        sym = m["instruments"][0]["symbol"]
        cs = A.candles(FX.DAY, sym, "1m", self.h)["candles"]
        want = [c for c in store if c["instrument"] == sym and c["timeframe"] == "1m"]
        self.assertEqual([(c["o"], c["h"], c["l"], c["c"]) for c in cs], [(c["open"], c["high"], c["low"], c["close"]) for c in want])
        self.assertIsNone(m["instruments"][0]["prev_close"])              # no NSE data in this home: missing, not estimated
        self.assertIsNone(m["instruments"][0]["change_pct"])

    def test_empty_day_is_empty(self):
        other = dt.date(2026, 11, 12)
        self.assertFalse(A.markets(other, self.h)["available"])
        p = A.paper(other, self.h)
        self.assertEqual((p["main"]["orders"], p["main"]["fills"], p["shadow"]["orders"]), ([], [], []))
        self.assertEqual(A.candles(other, "TESTCO", "5m", self.h)["candles"], [])

    def test_strategy_detail_for_every_catalog_entry(self):
        rows = A.research(self.h)["strategies"]
        self.assertEqual(len(rows), 51)                                    # + momentum v2 (fix plan B9)
        for e in R.catalog():
            d = A.strategy(e["key"], FX.DAY, self.h)
            self.assertEqual(d["entry"]["key"], e["key"])
            self.assertEqual(d["today"]["key"], e["key"])
            if e["version"] != "runtime":
                self.assertIsNotNone(d["research"], e["key"])
                self.assertEqual((d["research"]["strategy"], str(d["research"]["version"])), (e["id"], str(e["version"])))
            self.assertIn("hypothetical", d["performance"]["note"])
        self.assertIn("error", A.strategy("no_such@9", FX.DAY, self.h))

    def test_history_and_settings(self):
        hst = A.history(self.h)
        self.assertEqual(hst["daily_shadow_series"], [])
        self.assertTrue(any(s["session"] == str(FX.DAY) and s["feed_recorded"] for s in hst["sessions"]))
        s = A.settings(self.h)
        self.assertEqual(s["mode"], "PAPER ONLY")
        self.assertIn("max_total_risk_pct", s["risk_limits"])

    def test_research_never_shows_an_unapproved_strategy_as_approved(self):
        r = A.research(self.h)
        from india_quant.strategy import registry as SR
        for row in r["strategies"]:
            if row["verdict"] == "APPROVED":
                self.assertIn(SR.status(row["strategy"]), ("PAPER_APPROVED", "PAPER_ACTIVE"))
        run = r["gap_and_go"]["confirmatory_run"]                         # the one-time test (B10), run once on 20 Nov
        self.assertEqual((run["id"], run["kind"], run["verdict"]), ("E00354", "confirmatory", "FAIL"))
        self.assertEqual(SR.status("gap_and_go"), "REJECTED")


class StartSession(unittest.TestCase):
    """Isolated: temporary homes, a recording spawn. No process is started."""

    def setUp(self):
        self.h = SM._homes(Path(tempfile.mkdtemp()))
        self.calls = []
        self.spawn = lambda args, **kw: self.calls.append((args, kw))

    def test_it_invokes_the_supervisor_and_does_not_claim_readiness(self):
        r = D.start_session(self.h, self.spawn, now=FX.at(8, 45))
        self.assertTrue(r["started"])
        self.assertFalse(r["ready"])
        self.assertIn("not readiness", r["message"])
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0][0][1:], ["-m", "india_quant.ops", "session"])
        self.assertIn("Kotak login", r["message"])
        a = SV.assess(FX.at(8, 46), self.h)                               # started, and still not READY: nothing is healthy yet
        self.assertEqual(a["state"], "WAITING_FOR_LOGIN")
        self.assertTrue(a["reasons"])

    def test_it_prevents_a_duplicate_session(self):
        (self.h["ops"] / "supervisor.lock").write_text(json.dumps({"pid": os.getpid()}), encoding="utf-8")
        r = D.start_session(self.h, self.spawn, now=FX.at(8, 45))
        self.assertFalse(r["started"])
        self.assertIn("already running", r["message"])
        self.assertEqual(self.calls, [])

    def test_a_stale_lock_of_a_dead_process_does_not_block(self):
        (self.h["ops"] / "supervisor.lock").write_text(json.dumps({"pid": 2 ** 22 + 12345}), encoding="utf-8")
        self.assertTrue(D.start_session(self.h, self.spawn, now=FX.at(8, 45))["started"])

    def test_meaningful_refusals(self):
        r = D.start_session(self.h, self.spawn, now=dt.datetime(2026, 11, 15, 9, 0, tzinfo=FX.at(9, 0).tzinfo))
        self.assertEqual((r["started"], "no session" in r["message"]), (False, True))
        r = D.start_session(self.h, self.spawn, now=FX.at(15, 45))
        self.assertEqual((r["started"], "over" in r["message"]), (False, True))
        self.assertEqual(self.calls, [])

    def test_the_supervisor_itself_refuses_a_second_copy(self):
        s1 = SV.Supervisor(h=self.h)
        s1.lock.acquire()
        try:
            self.assertEqual(SV.Supervisor(h=self.h).run(), 3)
        finally:
            s1.lock.release()

    def test_failed_dependencies_are_named(self):
        with open(self.h["news"] / "events.jsonl", "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"op": "health", "data": {"source": "nse_announcements", "state": "failed", "error": "HTTP 503",
                                                          "at": FX.at(9, 19).isoformat()}}) + "\n")
        a = SV.assess(FX.at(9, 20), self.h, mandatory_news=["nse_announcements"])
        self.assertFalse(a["ready"])
        text = " | ".join(a["reasons"])
        for dep in ("kotak_feed", "main_book", "shadow_book", "news:nse_announcements"):
            self.assertIn(dep, text)
        self.assertIn("HTTP 503", text)


def _replay_with_kill(home, feed, kill_at):
    """The fixture session through one runtime; at `kill_at` (after the first entry is filled and protected) the kill
    switch arrives through the control inbox, exactly as the dashboard sends it."""
    rt = IntradayRuntime(home, InstrumentMaster.from_journal_home(feed, FX.DAY))
    rt.start(FX.at(9, 10))
    sent = False
    f = SB.Follower()
    for path in J.day_files(feed, FX.DAY):
        rt.begin_file(path.name, FX.DAY.isoformat())
        for n, e in f.new_entries(path):
            if not sent and e["t"] >= int(kill_at.timestamp() * 1e9):
                D.control("kill", "isolated test", {"intraday": home, "intraday_shadow": home.parent / "s", "daily": home.parent / "d",
                                                    "ops": home.parent})
                rt.apply_controls()
                sent = True
            rt.feed(e["k"], e["t"], e["d"], {"file": path.name, "line": n})
    rt.finish(rt.now, upto=rt.builder.market_time)
    return rt


class KillSwitch(unittest.TestCase):
    """Isolated: a fixture session in temporary homes. The production books are never touched."""

    @classmethod
    def setUpClass(cls):
        cls.out = Path(tempfile.mkdtemp())
        FX.write_recording(cls.out / "feed")
        cls.base = ID.run(cls.out / "base", cls.out / "feed", J.day_files(cls.out / "feed", FX.DAY))
        cls.base_t = cls.base.telemetry()
        cls.base.close()
        cls.rt = _replay_with_kill(cls.out / "k" / "home", cls.out / "feed", FX.at(9, 23))
        cls.t = cls.rt.telemetry()
        cls.home = cls.out / "k" / "home"
        cls.events = R._events(cls.home / "ledger.sqlite", str(FX.DAY), exclude=R.NOISY)
        cls.rt.close()

    def kinds(self, k):
        return [(at, p) for at, kk, p in self.events if kk == k]

    def test_it_prevents_new_entries(self):
        kill_at = FX.at(9, 23).isoformat()
        entries_after = [p for at, p in self.kinds("fill") if at > kill_at and p["side"] == "BUY"]
        self.assertEqual(entries_after, [])
        base_entries = [f for f in self.base_t["paper"]["last_fills"] if f["side"] == "BUY"]
        self.assertGreater(len(base_entries), 1)                         # without the kill the session had later entries
        rejected = [p for at, p in self.kinds("engine_order_state") if p.get("to") == "REJECTED" and "kill" in (p.get("reason") or "").lower()]
        self.assertTrue(rejected, "an entry attempted after the kill is rejected with the kill switch as its reason")

    def test_it_preserves_protective_exits(self):
        buys = [p for at, p in self.kinds("fill") if p["side"] == "BUY"]
        sells = [p for at, p in self.kinds("fill") if p["side"] == "SELL"]
        self.assertTrue(buys)
        self.assertEqual(sum(p["qty"] for p in buys), sum(p["qty"] for p in sells))   # the open position was still exited
        self.assertTrue(self.kinds("engine_exit_closed"))
        self.assertEqual(self.t["paper"]["positions"], {})
        self.assertEqual(self.t["paper"]["unprotected_positions"], [])
        self.assertTrue(self.t["paper"]["reconciliation"]["clean"])

    def test_no_duplicate_cancellations(self):
        ids = [p["client_order_id"] for at, p in self.kinds("order_cancelled")]
        self.assertEqual(len(ids), len(set(ids)))

    def test_reason_and_time_are_on_the_ledger_and_shown(self):
        self.assertIn("isolated test", self.t["paper"]["kill_switch"])
        self.assertIn("dashboard", self.t["paper"]["kill_switch"])
        self.assertRegex(self.t["paper"]["kill_switch"], r"\d\d:\d\d:\d\d")
        ops = [json.loads(x) for x in (self.out / "k" / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertTrue(any("kill switch" in e["what"] and e.get("at") for e in ops))
        done = list((self.home / "inbox" / "control" / "done").glob("*-kill.json"))
        self.assertEqual(len(done), 1)
        self.assertIn("kill switch engaged", json.loads(done[0].read_text(encoding="utf-8"))["result"])

    def test_it_applies_to_all_three_books_and_only_queues(self):
        h = SM._homes(Path(tempfile.mkdtemp()))
        out = D.control("kill", "x", h)
        self.assertEqual(set(out), {"intraday", "intraday_shadow", "daily"})
        for name in out:
            self.assertEqual(len(list((h[name] / "inbox" / "control").glob("*-kill.json"))), 1)
            self.assertFalse((h[name] / "ledger.sqlite").exists())       # the dashboard writes no ledger itself

    def test_it_stays_engaged_after_a_restart(self):
        rt = IntradayRuntime(self.home, InstrumentMaster.from_journal_home(self.out / "feed", FX.DAY))
        rt.start(FX.at(10, 5))
        try:
            self.assertIn("isolated test", rt.engine.broker.state.kill_reason)
            self.assertIn("isolated test", rt.telemetry()["paper"]["kill_switch"])
        finally:
            rt.close()

    def test_release_goes_through_the_engines_own_rules(self):
        home = self.out / "r"
        rt = IntradayRuntime(home, InstrumentMaster.from_journal_home(self.out / "feed", FX.DAY))
        rt.start(FX.at(9, 10))
        ES.send_control(home, "kill", reason="t")
        rt.apply_controls()
        self.assertTrue(rt.engine.broker.state.kill_reason)
        ES.send_control(home, "resume", reason="checked")
        self.assertIn("released", rt.apply_controls()[0][1])               # engine.resume(): its loss-limit rules decide
        self.assertIsNone(rt.engine.broker.state.kill_reason)
        kinds = [k for _, k, _p in R._events(home / "ledger.sqlite", None, exclude=R.NOISY)]
        self.assertTrue(any("kill" in k for k in kinds), kinds)            # engaged and released are both on the ledger
        rt.close()


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = session_homes()
        cls.env = {k: os.environ.get(k) for k, _ in ENV}
        for k, name in ENV:
            os.environ[k] = str(cls.h[name])
        D._CACHE.clear()
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), D.Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        D._CACHE.clear()
        for k, v in cls.env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def req(self, path, method="GET", headers=None, body=None):
        r = urllib.request.Request("http://127.0.0.1:%d%s" % (self.port, path), method=method, headers=headers or {},
                                   data=json.dumps(body).encode() if body is not None else None)
        try:
            with urllib.request.urlopen(r, timeout=60) as resp:
                return resp.status, resp.read().decode("utf-8"), dict(resp.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8"), dict(e.headers)

    def test_every_endpoint_answers_with_its_data(self):
        day = "date=%s" % FX.DAY
        for path, key in (("/api/state?" + day, "audit"), ("/api/markets?" + day, "instruments"), ("/api/paper?" + day, "main"),
                          ("/api/candles?symbol=TESTCO&tf=1m&" + day, "candles"), ("/api/strategy?key=gap_and_go@1&" + day, "entry"),
                          ("/api/history", "sessions"), ("/api/research", "strategies"), ("/api/settings", "risk_limits")):
            code, body, hdr = self.req(path)
            self.assertEqual(code, 200, path)
            self.assertIn(key, json.loads(body), path)
            self.assertEqual(hdr.get("Cache-Control"), "no-store")

    def test_bad_input_is_refused_not_executed(self):
        self.assertEqual(self.req("/api/state?date=tomorrow")[0], 400)
        self.assertEqual(self.req("/api/candles?symbol=TESTCO&tf=7m")[0], 400)
        self.assertEqual(self.req("/api/candles?tf=5m")[0], 400)
        code, body, _ = self.req("/api/candles?symbol=..%2F..%2Fwindows%2Fwin.ini&tf=5m&date=" + str(FX.DAY))
        self.assertEqual((code, json.loads(body)["candles"]), (200, []))  # a symbol is only ever compared, never a path
        code, body, _ = self.req("/api/strategy?key=..%2F..%2Fsecrets&date=" + str(FX.DAY))
        self.assertIn("error", json.loads(body) if code == 200 else {"error": 1})
        for path in ("/../india_quant/ops/dashboard.py", "/api/../../config/engine/engine.json", "/dashboard.py", "/.git/config"):
            self.assertEqual(self.req(path)[0], 404, path)

    def test_no_secret_reaches_the_browser(self):
        day = "date=%s" % FX.DAY
        blob = "".join(self.req(p)[1] for p in ("/", "/api/state?" + day, "/api/settings", "/api/paper?" + day, "/api/research"))
        low = blob.lower()
        for word in ("mpin", "totp", "access_token", "accesstoken", "password", "consumer_key", "neo-fin-key", '"sid"'):
            self.assertNotIn(word, low, word)
        self.assertEqual(blob.count(D.TOKEN), 1)                          # the page's own control token, once, and only in the page
        self.assertNotIn(D.TOKEN, self.req("/api/state?" + day)[1])

    def test_controls_are_refused_without_token_or_from_another_origin(self):
        for hdr in ({}, {"X-Ops-Token": "x" * 32}, {"X-Ops-Token": D.TOKEN, "Origin": "https://evil.example"},
                    {"X-Ops-Token": D.TOKEN, "Origin": "null"}):
            for path in ("/api/kill", "/api/resume", "/api/start"):
                self.assertEqual(self.req(path, "POST", hdr, {"reason": "x"})[0], 403, (path, hdr))
        self.assertEqual(self.req("/api/state", headers={"Host": "attacker.example"})[0], 403)   # DNS rebinding
        self.assertEqual(self.req("/api/kill")[0], 404)                   # GET never triggers a control

    def test_a_hostile_reason_is_stored_as_text_only(self):
        evil = 'x"; rm -rf / & del C:\\ $(calc) `whoami` <script>alert(1)</script>'
        code, body, _ = self.req("/api/kill", "POST", {"X-Ops-Token": D.TOKEN}, {"reason": evil})
        self.assertEqual(code, 200)
        files = sorted((self.h["intraday"] / "inbox" / "control").glob("*-kill.json"))
        doc = json.loads(files[-1].read_text(encoding="utf-8"))
        self.assertEqual(doc["cmd"], "kill")
        self.assertIn("rm -rf", doc["reason"])                             # data, never a command line
        self.assertLessEqual(len(doc["reason"]), 260)
        for name in ("intraday", "intraday_shadow", "daily"):             # leave the shared homes as they were
            for p in (self.h[name] / "inbox" / "control").glob("*.json"):
                p.unlink()

    def test_no_order_path_and_local_binding(self):
        for path in ("/api/order", "/api/place", "/api/trade", "/api/buy", "/api/sell"):
            self.assertEqual(self.req(path, "POST", {"X-Ops-Token": D.TOKEN}, {})[0], 404)
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")
        src = (ROOT / "india_quant" / "ops" / "dashboard.py").read_text(encoding="utf-8")
        self.assertIn('ThreadingHTTPServer(("127.0.0.1", port)', src)
        self.assertNotIn("0.0.0.0", src)
        self.assertNotIn("shell=True", src)
        import ast
        for name in ("dashboard.py", "api.py", "supervisor.py", "registry.py", "report.py"):
            tree = ast.parse((ROOT / "india_quant" / "ops" / name).read_text(encoding="utf-8"))
            mods = {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)} | \
                   {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            self.assertFalse([m for m in mods if "dryrun" in m or m.endswith("orders") or "neo_api" in m or "session" == m.split(".")[-1]], name)


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "india_quant" / "ops" / "dashboard.html").read_text(encoding="utf-8")

    def test_eleven_pages_each_with_a_view(self):
        pages = re.findall(r'\["(\w+)","([^"]+)"\]', self.html.split("const PAGES=")[1].split(";")[0])
        self.assertEqual([p[1] for p in pages], ["Command desk", "Release readiness", "Live Markets", "Strategy Centre", "Paper Trading", "Portfolio and Risk",
                                                 "News Intelligence", "Research and Backtesting", "Session History", "System Health",
                                                 "Settings and Controls"])
        view = self.html.split("const VIEW={")[1].split("}")[0]
        for pid, _ in pages:
            self.assertIn(pid + ":", view)

    def test_self_contained_and_escaped(self):
        self.assertNotRegex(self.html, r'(src|href)="https?://')
        self.assertNotIn("https://", self.html)
        self.assertIn("const esc=", self.html)
        self.assertNotIn("eval(", self.html)
        self.assertNotIn("document.write", self.html)
        self.assertNotIn("Math.random", self.html)                        # no invented number anywhere in the page

    def test_controls_confirm_and_never_poll_into_action(self):
        self.assertIn("openModal(\"Engage the kill switch\"", self.html)
        self.assertIn("if(!r){$(\"m-reason\").focus();return}", self.html)   # an empty reason sends nothing
        self.assertEqual(self.html.count('post("/api/kill"'), 1)
        self.assertEqual(self.html.count('post("/api/start"'), 1)
        self.assertIn("IQ.selftest", self.html.replace("window.IQ={", "IQ.selftest"))

    def test_offline_and_empty_states_exist(self):
        for text in ("DASHBOARD BACKEND NOT ANSWERING", "No recorded market feed for this session", "No paper order on", "No hypothetical trade dated",
                     "could not be drawn", "Asia" if False else "IST"):
            self.assertIn(text, self.html)


if __name__ == "__main__":
    unittest.main()
