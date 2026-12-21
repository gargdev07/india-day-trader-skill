"""Fix plan B17: the recorder only records; the main book is a journal follower. A follower killed mid-session and
restarted ends with the same fills as one that never stopped (the 17 Nov recovery proof, as a standing test)."""

import json
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from india_quant.intraday import fixtures as FX
from india_quant.intraday import shadow_book as SB
from india_quant.ops import supervisor as SV


def _fills(home):
    t = json.loads((Path(home) / "telemetry.json").read_text(encoding="utf-8"))
    return t["paper"]["fills"], t["paper"]["orders_total"], t["paper"]["pnl"]


def _ledger_fills(home):
    con = sqlite3.connect(str(Path(home) / "ledger.sqlite"))
    try:
        tables = {r[0] for r in con.execute("select name from sqlite_master where type='table'")}
        if "fills" in tables:
            return sorted(tuple(r) for r in con.execute("select * from fills"))
        return sorted(r[0] for r in con.execute("select payload from events where kind like '%fill%'"))
    finally:
        con.close()


class FollowerRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="b17_"))
        cls.feed = cls.tmp / "feed"
        cls.paths = FX.write_recording(cls.feed)

    def _run(self, home, feed):
        return SB.run(home, feed, FX.DAY, once=True, main=True)

    def test_a_follower_killed_mid_journal_and_restarted_ends_with_the_same_fills(self):
        whole = self.tmp / "A_uninterrupted"
        self._run(whole, self.feed)

        part_feed = self.tmp / "feed_partial"
        day_dir = part_feed / FX.DAY.isoformat()
        day_dir.mkdir(parents=True)
        first = self.paths[0]
        for p in first.parent.glob("*.meta.json"):
            shutil.copy(p, day_dir)
        lines = first.read_bytes().splitlines(keepends=True)
        (day_dir / first.name).write_bytes(b"".join(lines[: len(lines) // 2]))   # the book is killed half way
        interrupted = self.tmp / "B_killed_and_restarted"
        self._run(interrupted, part_feed)
        before = _fills(interrupted)

        for p in self.paths:                                                        # the recorder kept recording
            shutil.copy(p, day_dir / p.name)
        self._run(interrupted, part_feed)                                           # a NEW follower process catches up

        self.assertEqual(_fills(interrupted), _fills(whole))
        self.assertEqual(_ledger_fills(interrupted), _ledger_fills(whole))
        self.assertGreater(_fills(whole)[0], 0)                                     # the proof is about real fills
        self.assertLessEqual(before[0], _fills(whole)[0])

    def test_a_record_only_recorder_hands_the_main_book_to_a_follower(self):
        feed = self.tmp / "feed_status"
        d = feed / FX.DAY.isoformat()
        d.mkdir(parents=True)
        (d / "status.json").write_text(json.dumps({"state": "recording", "paper_runtime": "none",
                                                   "started": "2026-11-16T09:00:00+05:30"}), encoding="utf-8")
        ok, why = SB.main_book_followable(feed, FX.DAY)
        self.assertTrue(ok, why)
        (d / "status.json").write_text(json.dumps({"state": "recording", "paper_runtime": "inside",
                                                   "started": "2026-11-16T09:00:00+05:30"}), encoding="utf-8")
        self.assertFalse(SB.main_book_followable(feed, FX.DAY)[0])                 # one writer per ledger

    def test_the_supervisor_starts_the_recorder_record_only(self):
        sv = SV.Supervisor.__new__(SV.Supervisor)
        sv.index, sv.until_text, sv.top, sv.symbols = "Nifty 50", "15:40", None, "RELIANCE"
        sv.h = {"intraday_shadow": Path("s"), "feed": Path("f"), "data": Path("d"), "intraday": Path("i")}
        sv.clock = lambda: FX.at(10, 0)
        cmd = sv.commands()
        self.assertIn("--record-only", cmd["live"])
        self.assertEqual(cmd["main_follow"][:3], ["-m", "india_quant.intraday", "follow"])


if __name__ == "__main__":
    unittest.main()
