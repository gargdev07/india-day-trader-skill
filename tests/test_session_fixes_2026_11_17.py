"""Regressions from the 17 Nov 2026 live session.

1. Windows refused to replace telemetry.json while another process was reading it (WinError 5): the main book stopped at
   09:02 and the shadow book at 10:30. publish_* now retries; a telemetry write that still fails is skipped, not fatal.
2. The intraday books never loaded a sector for a real stock, so the broker's sector limits refused every entry
   ("missing input: sector_after"): 24 signals, 0 fills. The books now load the NSE industry list (the daily engine's).
3. A supervisor iteration that raises is logged and the supervisor continues.
"""

import collections
import datetime as dt
import json
import os
import sqlite3
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from india_quant.data import atomic as A
from india_quant.data.store import RawStore
from india_quant.intraday import fixtures as FX
from india_quant.intraday import shadow_book as SB
from india_quant.intraday.runtime import nse_sectors
from india_quant.ops import simulate as SM
from india_quant.ops import supervisor as SV

NIFTY500 = (b"Company Name,Industry,Symbol,Series,ISIN Code\n"
            b"Test Co,Testing,TESTCO,EQ,X\nThin Co,Testing,TESTTHIN,EQ,Y\n")


def _reasons(home):
    c = sqlite3.connect(str(Path(home) / "ledger.sqlite"))
    try:
        return collections.Counter(json.loads(p).get("reason", "") for (p,) in
                                   c.execute("select payload from events where kind='engine_order_state'"))
    finally:
        c.close()


class AtomicReplaceWhileRead(unittest.TestCase):
    def test_a_reader_holding_the_file_no_longer_breaks_the_write(self):
        d = Path(tempfile.mkdtemp())
        target = d / "telemetry.json"
        target.write_text("old", encoding="utf-8")
        fh = open(target, "r", encoding="utf-8")                 # the dashboard reading at the same instant
        threading.Timer(0.4, fh.close).start()
        A.publish_text(target, "new")
        self.assertEqual(target.read_text(encoding="utf-8"), "new")
        self.assertEqual([p.name for p in d.iterdir()], ["telemetry.json"])   # no staging file left behind

    def test_retries_then_raises_and_leaves_the_old_file(self):
        d = Path(tempfile.mkdtemp())
        target = d / "x.json"
        target.write_text("old", encoding="utf-8")
        calls = []
        with mock.patch.object(A.os, "replace", side_effect=lambda *a: calls.append(a) or (_ for _ in ()).throw(PermissionError(5, "Access is denied"))):
            with self.assertRaises(PermissionError):
                A.replace(d / "a", target, tries=4, pause=0, sleep=lambda s: None)
        self.assertEqual(len(calls), 4)
        self.assertEqual(target.read_text(encoding="utf-8"), "old")

    def test_succeeds_on_a_later_try(self):
        seq = [PermissionError(5, "busy"), PermissionError(32, "busy"), None]
        real = os.replace

        def flaky(a, b):
            e = seq.pop(0)
            if e:
                raise e
            real(a, b)
        d = Path(tempfile.mkdtemp())
        with mock.patch.object(A.os, "replace", side_effect=flaky):
            A.publish_text(d / "y.json", "ok")
        self.assertEqual((d / "y.json").read_text(encoding="utf-8"), "ok")


class Sectors(unittest.TestCase):
    def _run(self, with_list):
        h = SM._homes(Path(tempfile.mkdtemp()))
        FX.write_recording(h["feed"])
        if with_list:
            RawStore(h["data"]).put("nse", "reference", "ind_nifty500list_20261116.csv", NIFTY500, "fixture")
        t = SB.run(h["intraday_shadow"], h["feed"], FX.DAY, once=True, data_root=h["data"])
        return t, _reasons(h["intraday_shadow"]), h

    def test_the_industry_list_is_read(self):
        h = SM._homes(Path(tempfile.mkdtemp()))
        RawStore(h["data"]).put("nse", "reference", "ind_nifty500list_20261116.csv", NIFTY500, "fixture")
        self.assertEqual(nse_sectors(h["data"]), {"TESTCO": "Testing", "TESTTHIN": "Testing"})
        self.assertEqual(nse_sectors(Path(tempfile.mkdtemp())), {})                  # no list: {} and a warning

    def test_the_shadow_book_hands_the_nse_list_to_its_instrument_master(self):
        # The fixture's own test strategy gives TESTCO a "TEST" sector, which is why the fixture never showed the bug
        # (real stocks had none). Here: the book's master must carry the NSE list's sector, not the test strategy's.
        from india_quant.intraday import runtime as RTM
        seen = {}
        real = RTM.InstrumentMaster.from_journal_home.__func__

        def spy(cls, feed_home, day, sectors=None):
            seen["sectors"] = dict(sectors or {})
            return real(cls, feed_home, day, sectors=sectors)
        with mock.patch.object(RTM.InstrumentMaster, "from_journal_home", classmethod(spy)):
            self._run(True)
        self.assertEqual(seen["sectors"], {"TESTCO": "Testing", "TESTTHIN": "Testing"})

    def test_real_stock_names_get_a_sector(self):
        m = nse_sectors()                                      # the repository's own data root, when present
        if not m:
            self.skipTest("no NSE industry list in this checkout's data root")
        for sym in ("RELIANCE", "HDFCBANK", "ICICIBANK", "INFY", "TCS", "SBIN", "BHARTIARTL", "ITC", "LT", "AXISBANK"):
            self.assertTrue(m.get(sym), sym)

    def test_with_the_nse_list_entries_reach_the_paper_broker_and_fill(self):
        t, reasons, _ = self._run(True)
        self.assertGreater(t["paper"]["fills"], 0)
        self.assertFalse(any("no sector" in r for r in reasons), reasons)
        self.assertGreater(reasons["accepted by the paper broker"], 0)
        self.assertTrue(t["paper"]["reconciliation"]["clean"])

    def test_evaluation_total_counts_only_strategies_that_trade_the_instrument(self):
        t, _, _ = self._run(True)
        s = t["strategy"]
        self.assertEqual(s["evaluations"], sum(s["evaluations_by"].values()))


class TelemetryNeverFatal(unittest.TestCase):
    def test_a_failed_telemetry_write_is_skipped_and_counted(self):
        from india_quant.intraday import runtime as RTM
        h = SM._homes(Path(tempfile.mkdtemp()))
        FX.write_recording(h["feed"])
        with mock.patch.object(RTM, "publish_text", side_effect=PermissionError(5, "Access is denied")):
            t = SB.run(h["intraday_shadow"], h["feed"], FX.DAY, once=True, data_root=h["data"])
        self.assertIsNotNone(t)


class SupervisorSurvives(unittest.TestCase):
    def test_an_iteration_that_raises_does_not_end_the_supervisor(self):
        from india_quant import calendar as cal
        h = SM._homes(Path(tempfile.mkdtemp()))
        ist = cal.ist()
        n = {"i": 0}
        clock = lambda: dt.datetime(2026, 11, 17, 16 if n["i"] >= 3 else 10, 0, tzinfo=ist)
        sup = SV.Supervisor(h, clock=clock, sleep=lambda s: None, spawn=lambda *a, **k: None)

        def boom(day, now):
            n["i"] += 1
            raise PermissionError(5, "Access is denied")
        sup._iteration = boom
        with mock.patch.object(SV.Supervisor, "close", lambda self, day: 0):
            self.assertEqual(sup.run(), 0)
        self.assertEqual(n["i"], 3)                                  # three polls, each failed, none ended the loop
        ev = [json.loads(x) for x in (h["ops"] / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(sum("iteration failed (it continues)" in e["what"] for e in ev), 3)


class ClosingAuction(unittest.TestCase):
    """NSE cash: continuous trading ends 15:15 and the closing auction runs 15:15-15:35 (since 3 Aug 2026)."""

    def test_the_supervisor_does_not_call_the_auction_stale(self):
        from india_quant import calendar as cal
        ist = cal.ist()
        sess = cal.session(dt.date(2026, 11, 17))
        self.assertEqual(SV.phase(dt.datetime(2026, 11, 17, 15, 14, tzinfo=ist), sess), "market_hours")
        self.assertEqual(SV.phase(dt.datetime(2026, 11, 17, 15, 20, tzinfo=ist), sess), "closing_auction")
        self.assertEqual(SV.phase(dt.datetime(2026, 11, 17, 15, 45, tzinfo=ist), sess), "after_close")

    def test_the_backstop_square_off_is_inside_continuous_trading(self):
        cfg = json.loads((Path(__file__).resolve().parents[1] / "config" / "paper" / "execution.json").read_text(encoding="utf-8"))
        hh, mm = map(int, cfg["squareoff"].split(":"))
        self.assertLess(dt.time(hh, mm), SV.CONTINUOUS_END)

    def test_december_seventh_auction_confirms_through_1545(self):
        from india_quant import calendar as cal
        day = dt.date(2026, 12, 7)
        sess = cal.session(day)
        at = lambda m: dt.datetime.combine(day, dt.time(15, m), cal.ist())
        self.assertEqual(SV.phase(at(29), sess), "market_hours")
        self.assertEqual(SV.phase(at(30), sess), "closing_auction")
        self.assertEqual(SV.phase(at(44), sess), "closing_auction")
        self.assertEqual(SV.phase(at(45), sess), "after_close")
        self.assertEqual(cal.cash_final_close(sess), at(45))
        self.assertEqual(cal.recorder_cutoff(day), "15:50")
        self.assertEqual(cal.recorder_cutoff(day, derivatives_only=True), "15:45")

    def test_intraday_orb_carries_an_intraday_time_exit(self):
        from india_quant.intraday import strategies as ST
        start = dt.datetime(2026, 11, 17, 9, 35)
        spec = ST._time_exit_spec(start, "5m", "15:10")
        self.assertIsNone(spec["max_hold_sessions"])
        self.assertEqual(start + dt.timedelta(minutes=5, seconds=spec["max_hold_seconds"]), dt.datetime(2026, 11, 17, 15, 10))
        src = (Path(ST.__file__)).read_text(encoding="utf-8")
        i = src.index("class IntradayOpeningRange"); j = src.index("def _today")
        self.assertIn("exit_spec=_time_exit_spec(", src[i:j])          # never the engine's swing default again


class OpsCommandLine(unittest.TestCase):
    """Every ops command must at least start: a local import once broke all of them (17 Nov 2026)."""

    def test_status_registry_and_freeze_check_run(self):
        import subprocess
        import sys
        root = Path(__file__).resolve().parents[1]
        env = dict(os.environ, INDIA_QUANT_OPS_HOME=tempfile.mkdtemp())
        for args in (["status"], ["registry", "--date", "2026-11-17"], ["freeze", "--check"]):
            r = subprocess.run([sys.executable, "-m", "india_quant.ops"] + args, cwd=root, env=env,
                               capture_output=True, text=True, timeout=300)
            self.assertNotIn("Traceback", r.stderr, (args, r.stderr[-800:]))


class MainBookRecovery(unittest.TestCase):
    """09:02 on 17 Nov: the recorder switched its paper runtime (the main book) off and kept recording; nothing
    recovered it. Now the supervisor starts the main book as a journal follower, which catches up without duplicates."""

    def _feed(self):
        h = SM._homes(Path(tempfile.mkdtemp()))
        paths = FX.write_recording(h["feed"])
        RawStore(h["data"]).put("nse", "reference", "ind_nifty500list_20261116.csv", NIFTY500, "fixture")
        return h, paths

    @staticmethod
    def _alert(h, at, started):
        d = h["feed"] / FX.DAY.isoformat()
        (d / "ALERT.txt").write_text("%s PAPER RUNTIME STOPPED (PermissionError: [WinError 5]). Recording continues\n" % at,
                                     encoding="utf-8")
        (d / "status.json").write_text(json.dumps({"state": "recording", "pid": os.getpid(), "started": started}),
                                       encoding="utf-8")

    @staticmethod
    def _fills(home):
        c = sqlite3.connect(str(Path(home) / "ledger.sqlite"))
        try:
            return [(json.loads(p)["client_order_id"], json.loads(p)["qty"], json.loads(p)["price"]) for (p,) in
                    c.execute("select payload from events where kind='fill' order by seq")]
        finally:
            c.close()

    def test_the_stop_is_detected_only_for_the_running_recorder(self):
        h, _ = self._feed()
        self.assertFalse(SB.main_runtime_stopped(h["feed"], FX.DAY)[0])                       # no alert at all
        self._alert(h, "2026-11-16T09:20:00+05:30", "2026-11-16T09:10:00+05:30")
        self.assertTrue(SB.main_runtime_stopped(h["feed"], FX.DAY)[0])
        self._alert(h, "2026-11-16T09:20:00+05:30", "2026-11-16T09:30:00+05:30")             # a recorder restarted since
        self.assertFalse(SB.main_runtime_stopped(h["feed"], FX.DAY)[0])

    def test_a_stopped_main_book_resumes_from_the_journal_with_the_same_fills(self):
        from india_quant.intraday.runtime import InstrumentMaster, IntradayRuntime, nse_sectors
        h, paths = self._feed()
        clean = Path(tempfile.mkdtemp()) / "clean"
        SB.run(clean, h["feed"], FX.DAY, once=True, data_root=h["data"], main=True)          # never interrupted
        broken = Path(tempfile.mkdtemp()) / "broken"
        rt = IntradayRuntime(broken, InstrumentMaster.from_journal_home(h["feed"], FX.DAY, sectors=nse_sectors(h["data"])),
                             source="live")
        rt.start(FX.at(9, 10))
        rt.replay(paths[:1])                                                                   # stops after the first journal
        rt.close()
        SB.run(broken, h["feed"], FX.DAY, once=True, data_root=h["data"], main=True)          # the follower catches up
        self.assertTrue(self._fills(clean))
        self.assertEqual(self._fills(broken), self._fills(clean))

    def test_follow_is_refused_while_the_live_runtime_is_healthy(self):
        import subprocess
        import sys
        h, _ = self._feed()
        root = Path(__file__).resolve().parents[1]
        r = subprocess.run([sys.executable, "-m", "india_quant.intraday", "follow", "--home", str(h["intraday"]),
                            "--feed-home", str(h["feed"]), "--date", FX.DAY.isoformat()], cwd=root,
                           env=dict(os.environ, INDIA_QUANT_NO_NEWS="1"), capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("refused", r.stdout)
        self.assertFalse((h["intraday"] / "ledger.sqlite").exists())

    def test_the_supervisor_starts_the_follower_once_and_keeps_it(self):
        from india_quant import calendar as cal
        h, _ = self._feed()
        self._alert(h, "2026-11-16T09:20:00+05:30", "2026-11-16T09:10:00+05:30")
        started = []

        class Proc:
            pid = 1

            def poll(self):
                return None
        sup = SV.Supervisor(h, sleep=lambda s: None, spawn=lambda name, args, console=False: started.append((name, args)) or Proc())
        sup.announced = False
        now = dt.datetime(2026, 11, 16, 9, 30, tzinfo=cal.ist())
        with mock.patch.object(SV.Supervisor, "ensure", wraps=sup.ensure) as ens:
            for name in ("daily", "news", "live", "shadow"):
                sup.children[name] = Proc()
            sup._iteration(FX.DAY, now)
            sup._iteration(FX.DAY, now + dt.timedelta(seconds=10))
        follow = [a for n, a in started if n == "main_follow"]
        self.assertEqual(len(follow), 1)                                                        # once, then kept
        self.assertIn("follow", follow[0])
        self.assertIn(str(h["intraday"]), follow[0])
        ev = [json.loads(x) for x in (h["ops"] / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertTrue(any("journal follower" in e["what"] for e in ev))



    def test_a_restarted_recorder_takes_the_book_back_from_the_follower(self):
        from india_quant import calendar as cal
        h, _ = self._feed()
        self._alert(h, "2026-11-16T09:20:00+05:30", "2026-11-16T09:10:00+05:30")
        procs = []

        class Proc:
            pid = 1
            alive = True

            def poll(self):
                return None if self.alive else 0

            def terminate(self):
                self.alive = False
        sup = SV.Supervisor(h, sleep=lambda s: None, spawn=lambda name, args, console=False: procs.append(Proc()) or procs[-1])
        sup.announced = False
        for name in ("daily", "news", "live", "shadow"):
            sup.children[name] = Proc()
        now = dt.datetime(2026, 11, 16, 9, 30, tzinfo=cal.ist())
        sup._iteration(FX.DAY, now)
        self.assertTrue(sup._running("main_follow"))
        self._alert(h, "2026-11-16T09:20:00+05:30", "2026-11-16T09:40:00+05:30")             # the live process restarted
        sup._iteration(FX.DAY, now + dt.timedelta(minutes=11))
        self.assertFalse(sup._running("main_follow"))

class PreviousClose(unittest.TestCase):
    """gap_and_go measures the gap from the PREVIOUS session's close: a stale close must give no gap, not a wrong one."""

    def _data(self, last):
        import pyarrow as pa
        import pyarrow.parquet as pq
        root = Path(tempfile.mkdtemp())
        (root / "processed").mkdir()
        pq.write_table(pa.table({"date": [dt.date(2026, 11, 13), last], "symbol": ["SBIN", "SBIN"],
                                 "close_raw": [1000.0, 1010.0]}), root / "processed" / "cash_eq_adjusted.parquet")
        return root

    def test_the_previous_session_close_is_used(self):
        self.assertEqual(SB.previous_closes(dt.date(2026, 11, 17), self._data(dt.date(2026, 11, 16))), {"SBIN": 1010.0})

    def test_a_stale_close_gives_nothing_and_the_record_says_why(self):
        root = self._data(dt.date(2026, 11, 16))
        self.assertEqual(SB.previous_closes(dt.date(2026, 11, 18), root), {})           # 17 Nov not published
        real = SB.load_intraday_config

        def listed():                                  # gap_and_go is retired (B10, 20 Nov); the rule is tested as if listed
            c = real()
            c["shadow"]["strategies"] = list(c["shadow"]["strategies"]) + ["gap_and_go"]
            return c
        with mock.patch.object(SB, "load_intraday_config", listed):
            cfg = SB.shadow_intraday_config(dt.date(2026, 11, 18), root)
        g = next(x for x in cfg["strategies"] if x.get("registry_id") == "gap_and_go")
        self.assertEqual(g["prev_close"], {})
        from india_quant.intraday import strategies as ST
        st = ST.RegistryIntraday(g)
        ctx = mock.Mock()
        ctx.held.return_value = 0
        ctx.working.return_value = False
        ev = mock.Mock(instrument_id="SBIN")
        sig, notes = st.decide(ev, {"start": dt.datetime(2026, 11, 18, 9, 20)}, [], ctx)
        self.assertEqual(sig, [])
        self.assertIn("no previous close", notes[0])


class EngineDataRoot(unittest.TestCase):
    """17 Nov 19:10: a restart got --data-root "..qdata" (a lost backslash); the engine ran "healthy" and blind."""

    def test_a_folder_without_nse_data_is_refused(self):
        import argparse
        from india_quant.engine import __main__ as EM
        ap = argparse.ArgumentParser()
        with self.assertRaises(SystemExit):
            EM._require_qdata(ap, tempfile.mkdtemp())
        good = Path(tempfile.mkdtemp())
        (good / "processed").mkdir()
        (good / "processed" / "manifest.json").write_text("{}", encoding="utf-8")
        EM._require_qdata(ap, good)                                                      # no error



if __name__ == "__main__":
    unittest.main()
