"""Fix plan B19: alerts that wake a human (india_quant.ops.alerts). Channels are fakes; nothing is sent."""

import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from india_quant.ops import alerts as AL


def assessment(phase="market_hours", **bad):
    names = ("kotak_feed", "main_book", "shadow_book", "calendar")
    return {"phase": phase, "checks": [{"name": n, "ok": n not in bad, "detail": bad.get(n, "ok")} for n in names]}


class Fake:
    def __init__(self):
        self.sent = []

    def __call__(self, *a):
        self.sent.append(a)
        return True


class Alerts(unittest.TestCase):
    def setUp(self):
        self.ops = Path(tempfile.mkdtemp())
        self.h = {"ops": self.ops}
        self.t = [dt.datetime(2026, 11, 20, 10, 0, 0)]

    def alerter(self, cfg=None):
        self.toast, self.push = Fake(), Fake()
        return AL.Alerter(self.ops, cfg or {"toast": True, "ntfy_topic": None}, clock=lambda: self.t[0],
                          send_toast=self.toast, send_ntfy=self.push)

    def tick(self, a, seconds):
        AL.DISK_PCT, saved = 101.0, AL.DISK_PCT                                    # the real disk is not this test's subject
        try:
            return self._tick(a, seconds)
        finally:
            AL.DISK_PCT = saved

    def _tick(self, a, seconds):
        self.t[0] += dt.timedelta(seconds=seconds)
        return a.check(AL.conditions(self.cur, self.t[0], self.h, disk_path=self.ops))

    def test_a_silent_feed_alerts_after_sixty_seconds_once_and_rearms_when_cleared(self):
        a = self.alerter()
        self.cur = assessment(kotak_feed="no tick for 75 s")
        self.assertEqual(self.tick(a, 0), [])
        self.assertEqual(self.tick(a, 30), [])
        self.assertEqual(self.tick(a, 31), ["feed"])
        self.assertEqual(self.tick(a, 60), [])                                    # once, not every poll
        self.cur = assessment()
        self.assertEqual(self.tick(a, 10), [])                                    # cleared: re-armed
        self.cur = assessment(kotak_feed="silent again")
        self.tick(a, 0)
        self.assertEqual(self.tick(a, 61), ["feed"])
        self.assertEqual(len(self.toast.sent), 2)
        self.assertEqual(self.push.sent, [])                                      # no topic set: no push

    def test_a_stopped_book_alerts_only_in_market_hours(self):
        a = self.alerter()
        self.cur = assessment(phase="post_close", main_book="telemetry 900 s old")
        self.tick(a, 0)
        self.assertEqual(self.tick(a, 120), [])
        self.cur = assessment(main_book="telemetry 900 s old")
        self.tick(a, 0)
        self.assertEqual(self.tick(a, 61), ["book:main_book"])

    def setUp_disk(self):
        self._disk = AL.DISK_PCT
        AL.DISK_PCT = 101.0                                                       # this test is not about the real disk
        self.addCleanup(setattr, AL, "DISK_PCT", self._disk)

    def test_a_missed_nightly_run_and_a_full_disk_alert_at_once(self):
        self.setUp_disk()
        c = AL.conditions(assessment(phase="pre_open"), self.t[0], self.h, disk_path=self.ops,
                          last_nightly=dt.date(2026, 11, 17), nightly_due=dt.date(2026, 11, 19))
        self.assertIn("nightly", c)
        a = self.alerter()
        self.assertEqual(a.check(c), ["nightly"])
        AL.DISK_PCT = 0.0
        self.assertIn("disk", AL.conditions(assessment(), self.t[0], self.h, disk_path=self.ops))

    def test_the_drill_fires_every_alert_through_every_configured_channel(self):
        toast, push = Fake(), Fake()
        r = AL.drill(self.ops, {"toast": True, "ntfy_topic": "iq-test-topic"}, send_toast=toast, send_ntfy=push)
        self.assertEqual(set(r), {"book:main_book", "book:shadow_book", "feed", "disk", "nightly"})
        self.assertTrue(all(v == {"log": True, "toast": True, "ntfy": True} for v in r.values()))
        self.assertEqual((len(toast.sent), len(push.sent)), (5, 5))
        log = [json.loads(x) for x in (self.ops / "alerts.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(log), 5)

    def test_the_shipped_config_sends_nothing_off_this_computer(self):
        cfg = AL.load_config()
        self.assertTrue(cfg["toast"])
        self.assertIsNone(cfg["ntfy_topic"])

    def test_qdata_completeness_is_read_from_its_manifest(self):
        root = Path(tempfile.mkdtemp())
        (root / "processed").mkdir()
        (root / "processed" / "manifest.json").write_text(json.dumps({"complete_through": "2026-11-17"}), encoding="utf-8")
        self.assertEqual(AL.last_nightly_session(root), dt.date(2026, 11, 17))


if __name__ == "__main__":
    unittest.main()
