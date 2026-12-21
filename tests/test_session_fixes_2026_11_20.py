"""Fixes from the live session of 20 Nov 2026 (made during the session on a branch, deployed after the close):

1. A status file read at the instant another process replaced it failed on Windows. One such read made the supervisor
   stop the main book's follower (twice) and show "login needed" for 10 s with the recorder connected.
2. Right after the open the book check said "the newest 1-minute candle ended never s ago" and an alert fired, though
   the first candle had only just closed.
3. A follower restarted mid-day replayed the journal for ~50 s without writing telemetry, so it looked stopped.
4. The main book refused intraday_orb with "is not registered", which read like a fault.
"""

import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from india_quant.data import atomic as AT
from india_quant.engine import activation as ACT
from india_quant.intraday import fixtures as FX
from india_quant.intraday import shadow_book as SB
from india_quant.ops import simulate as SM
from india_quant.ops import supervisor as SV


class RetriedRead(unittest.TestCase):
    def setUp(self):
        self.p = Path(tempfile.mkdtemp()) / "status.json"
        self.p.write_text(json.dumps({"paper_runtime": "none"}), encoding="utf-8")

    def test_a_read_that_meets_a_replace_is_retried(self):
        real = Path.read_text
        calls = []

        def flaky(self_, *a, **k):
            calls.append(1)
            if len(calls) < 3:
                raise PermissionError(13, "in use")
            return real(self_, *a, **k)
        with mock.patch.object(Path, "read_text", flaky):
            self.assertEqual(AT.read_json(self.p, sleep=lambda s: None), {"paper_runtime": "none"})
        self.assertEqual(len(calls), 3)

    def test_a_missing_file_is_none_at_once_and_a_lasting_failure_is_none(self):
        slept = []
        self.assertIsNone(AT.read_json(self.p.with_name("absent.json"), sleep=slept.append))
        self.assertEqual(slept, [])                                      # nothing is being replaced: no waiting
        with mock.patch.object(Path, "read_text", side_effect=PermissionError(13, "in use")):
            self.assertIsNone(AT.read_json(self.p, tries=4, sleep=slept.append))
        self.assertEqual(len(slept), 3)

    def test_followable_is_undecided_when_the_status_exists_but_cannot_be_read(self):
        feed = Path(tempfile.mkdtemp())
        d = feed / FX.DAY.isoformat()
        d.mkdir(parents=True)
        (d / "status.json").write_text(json.dumps({"paper_runtime": "none"}), encoding="utf-8")
        self.assertTrue(SB.main_book_followable(feed, FX.DAY)[0])
        with mock.patch.object(AT, "read_json", return_value=None):
            ok, why = SB.main_book_followable(feed, FX.DAY)
        self.assertIsNone(ok)
        self.assertIn("could not be read", why)
        self.assertFalse(SB.main_book_followable(Path(tempfile.mkdtemp()), FX.DAY)[0])   # no recorder yet: False


class SupervisorKeepsTheFollower(unittest.TestCase):
    def _sv(self, running):
        sv = SV.Supervisor.__new__(SV.Supervisor)
        sv.h = SM._homes(Path(tempfile.mkdtemp()))
        sv.prev, sv.last_state, sv.announced = None, "READY", True
        sv.events, sv.ensured, sv.terminated = [], [], []
        sv.ensure = lambda name, day, now: sv.ensured.append(name) or "running"
        sv._running = lambda name: running
        sv.children = {"main_follow": SimpleNamespace(terminate=lambda: sv.terminated.append(1))}
        sv.event = lambda level, what, **k: sv.events.append(what)
        sv._alerts = lambda a, now, day: None
        sv.write_status = lambda a, extra: None
        return sv

    def test_an_unreadable_status_never_stops_a_running_follower(self):
        sv = self._sv(running=True)
        with mock.patch.object(SB, "main_book_followable", return_value=(None, "unreadable")):
            sv._iteration(FX.DAY, FX.at(11, 19))
        self.assertEqual(sv.terminated, [])
        self.assertIn("main_follow", sv.ensured)
        self.assertFalse(any("stopped the follower" in e for e in sv.events))

    def test_an_unreadable_status_starts_nothing_either(self):
        sv = self._sv(running=False)
        with mock.patch.object(SB, "main_book_followable", return_value=(None, "unreadable")):
            sv._iteration(FX.DAY, FX.at(11, 19))
        self.assertNotIn("main_follow", sv.ensured)

    def test_a_recorder_with_its_own_book_still_stops_the_follower(self):
        sv = self._sv(running=True)
        with mock.patch.object(SB, "main_book_followable", return_value=(False, "inside")):
            sv._iteration(FX.DAY, FX.at(11, 19))
        self.assertEqual(sv.terminated, [1])                             # one writer per ledger, unchanged


class NoCandleAlarmAtTheOpen(unittest.TestCase):
    def _detail(self, now):
        h = SM._homes(Path(tempfile.mkdtemp()))
        for home in (h["intraday"], h["intraday_shadow"]):
            home.mkdir(parents=True, exist_ok=True)
            (home / "telemetry.json").write_text(json.dumps({
                "at": now.isoformat(), "paper": {"reconciliation": {"clean": True}}, "errors": [],
                "strategy": {"evaluations": 0, "loaded": {"intraday_orb": {}}}, "candles": {"last": {"1m": {}}},
                "subscriptions": {"instruments": {}}}), encoding="utf-8")
        a = SV.assess(now, h, expected_shadow=["intraday_orb"], mandatory_news=[])
        return next(c for c in a["checks"] if c["name"] == "main_book")["detail"]

    def test_no_candle_yet_just_after_the_open_is_not_stale(self):
        self.assertNotIn("stale candles", self._detail(FX.at(9, 16, 6)))

    def test_no_candle_long_after_the_open_is_still_stale(self):
        self.assertIn("stale candles", self._detail(FX.at(9, 25)))


class TelemetryDuringCatchUp(unittest.TestCase):
    def test_a_long_catch_up_writes_telemetry_on_the_way(self):
        feed = Path(tempfile.mkdtemp())
        FX.write_recording(feed)
        home = Path(tempfile.mkdtemp())
        ticks = iter(range(0, 10 ** 6, 3))                              # each look at the clock: 3 s later
        writes = []
        real = SB.IntradayRuntime.write_telemetry

        def counted(self_):
            writes.append(1)
            return real(self_)
        with mock.patch.object(SB.time, "monotonic", lambda: next(ticks)), \
                mock.patch.object(SB.IntradayRuntime, "write_telemetry", counted):
            SB.run(home, feed, FX.DAY, once=True, main=True)
        self.assertGreater(len(writes), 3)                              # not only once at the end of the replay


class ClearRefusal(unittest.TestCase):
    def test_a_strategy_outside_the_research_registry_is_refused_with_the_real_reason(self):
        eng = SimpleNamespace(strategies={}, cfg={"risk": {"allow_test_strategy": False}}, state=SimpleNamespace(disabled=set()),
                              status_fn=None)
        with mock.patch.object(ACT, "evaluate", return_value={}):
            ok, why = ACT.allows(eng, SimpleNamespace(role="entry", strategy="intraday_orb"))
        self.assertFalse(ok)
        self.assertIn("not in the research registry", why[0])
        self.assertIn("approved strategies only", why[0])


class ChainInTheSupervisor(unittest.TestCase):
    """Fix plan B14: the option-chain recorder runs every session with the stored login, in market hours only."""

    def _sv(self, login):
        sv = SV.Supervisor.__new__(SV.Supervisor)
        sv.events = []
        sv.event = lambda level, what, **k: sv.events.append(what)
        from india_quant.broker.kotak import vault as V
        self.p = mock.patch.object(V, "load", return_value={"access_token": "x"} if login else None)
        self.p.start()
        self.addCleanup(self.p.stop)
        return sv

    def test_with_the_stored_login_it_records_in_market_hours_only(self):
        sv = self._sv(True)
        self.assertFalse(sv._chain_wanted(FX.at(9, 0)))
        self.assertTrue(sv._chain_wanted(FX.at(9, 15)))
        self.assertTrue(sv._chain_wanted(FX.at(15, 29)))
        self.assertFalse(sv._chain_wanted(FX.at(15, 30)))           # stopped: it is not restarted after its own end

    def test_without_the_stored_login_it_never_starts_and_says_why_once(self):
        sv = self._sv(False)
        self.assertFalse(sv._chain_wanted(FX.at(10, 0)))
        self.assertFalse(sv._chain_wanted(FX.at(10, 5)))
        self.assertEqual(len([e for e in sv.events if "option chains" in e]), 1)

    def test_the_command_is_the_market_data_chain_recorder(self):
        sv = SV.Supervisor.__new__(SV.Supervisor)
        sv.index, sv.until_text, sv.top, sv.symbols = "Nifty 50", "15:40", None, "RELIANCE"
        sv.h = {"intraday_shadow": Path("s"), "feed": Path("f"), "data": Path("d"), "intraday": Path("i")}
        sv.clock = lambda: FX.at(10, 0)
        self.assertEqual(sv.commands()["chain"], ["-m", "india_quant.broker.kotak", "chain", "--until", "15:30"])
        sv.clock = lambda: FX.at(10, 0).replace(month=12, day=7)
        self.assertEqual(sv.commands()["chain"][-1], "15:45")
        sv._chain_login = True
        self.assertTrue(sv._chain_wanted(sv.clock().replace(hour=15, minute=44)))
        self.assertFalse(sv._chain_wanted(sv.clock().replace(hour=15, minute=45)))

    def test_the_iteration_starts_it_when_wanted(self):
        sv = SupervisorKeepsTheFollower._sv(self, running=True)
        sv._chain_wanted = lambda now: True
        with mock.patch.object(SB, "main_book_followable", return_value=(True, "records only")):
            sv._iteration(FX.DAY, FX.at(10, 0))
        self.assertIn("chain", sv.ensured)


class QuietFeedIsNotADeadBook(unittest.TestCase):
    """20 Nov 2026, 09:10 and 09:18: both books were "47-54 s old" because telemetry "at" is the newest frame's time,
    which stands still while the feed is quiet. Liveness now uses "written", the wall clock of the write."""

    def _check(self, now, at, written):
        h = SM._homes(Path(tempfile.mkdtemp()))
        for home in (h["intraday"], h["intraday_shadow"]):
            home.mkdir(parents=True, exist_ok=True)
            doc = {"at": at.isoformat(), "paper": {"reconciliation": {"clean": True}}, "errors": [],
                   "strategy": {"evaluations": 0, "loaded": {"intraday_orb": {}}}, "candles": {"last": {"1m": {}}},
                   "subscriptions": {"instruments": {}}}
            if written is not None:
                doc["written"] = written.isoformat()
            (home / "telemetry.json").write_text(json.dumps(doc), encoding="utf-8")
        a = SV.assess(now, h, expected_shadow=["intraday_orb"], mandatory_news=[])
        return next(c for c in a["checks"] if c["name"] == "main_book")["detail"]

    def test_an_old_frame_with_a_fresh_write_is_alive(self):
        self.assertNotIn("telemetry is", self._check(FX.at(9, 10), FX.at(9, 9), FX.at(9, 9, 58)))

    def test_a_stale_write_is_still_caught(self):
        self.assertIn("telemetry is", self._check(FX.at(9, 10), FX.at(9, 9), FX.at(9, 9)))

    def test_old_telemetry_without_written_falls_back_to_at(self):
        self.assertIn("telemetry is", self._check(FX.at(9, 10), FX.at(9, 9), None))

    def test_the_runtime_stamps_written(self):
        feed, home = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        FX.write_recording(feed)
        SB.run(home, feed, FX.DAY, once=True, main=True)
        t = json.loads((home / "telemetry.json").read_text(encoding="utf-8"))
        self.assertTrue(t["written"])
        self.assertNotEqual(t["written"][:10], t["at"][:10])            # wall clock today, data clock the fixture day


class PerSessionCounters(unittest.TestCase):
    def test_orders_are_counted_per_day_from_their_creation_time(self):
        from india_quant.engine.engine import _count_by_day
        self.assertEqual(_count_by_day(["2026-11-19T10:00:00+05:30", "2026-11-20T09:35:00+05:30",
                                        "2026-11-20T10:15:00+05:30"]), {"2026-11-19": 1, "2026-11-20": 2})

    def test_a_throwaway_replay_ledger_skips_the_fsync_and_a_real_one_does_not(self):
        from india_quant.paper.ledger import Ledger, scratch
        d = Path(tempfile.mkdtemp())
        with scratch():
            a = Ledger(d / "replay.sqlite")
        b = Ledger(d / "book.sqlite")
        self.assertEqual(a.db.execute("PRAGMA synchronous").fetchone()[0], 0)      # OFF
        self.assertEqual(b.db.execute("PRAGMA synchronous").fetchone()[0], 2)      # FULL
        a.db.close()
        b.db.close()


class ReportTimeout(unittest.TestCase):
    def test_a_report_that_runs_too_long_is_stopped(self):
        import sys as _sys
        sv = SV.Supervisor.__new__(SV.Supervisor)
        sv.h = SM._homes(Path(tempfile.mkdtemp()))
        sv.home = sv.h["ops"]
        sv.events = []
        sv.event = lambda level, what, **k: sv.events.append(what)
        real = SV.subprocess.Popen

        def slow(cmd, **k):                                  # a child that would run for a minute
            return real([_sys.executable, "-c", "import time; time.sleep(60)"], **k)
        import time as _t
        t0 = _t.monotonic()
        with mock.patch.object(SV.subprocess, "Popen", slow):
            r = sv._session_report(FX.DAY, timeout=2)
        self.assertLess(_t.monotonic() - t0, 30)
        self.assertIn("timed out", r)
        self.assertTrue(any("did not finish" in e for e in sv.events))

    def test_a_finished_report_gives_its_first_line(self):
        import sys as _sys
        sv = SV.Supervisor.__new__(SV.Supervisor)
        sv.h = SM._homes(Path(tempfile.mkdtemp()))
        sv.home = sv.h["ops"]
        sv.event = lambda *a, **k: None
        real = SV.subprocess.Popen
        with mock.patch.object(SV.subprocess, "Popen",
                               lambda cmd, **k: real([_sys.executable, "-c", "print('session X: COMPLETE')"], **k)):
            self.assertEqual(sv._session_report(FX.DAY, timeout=30), ["session X: COMPLETE"])


if __name__ == "__main__":
    unittest.main()
