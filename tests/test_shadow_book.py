"""The intraday SHADOW book (india_quant.intraday.shadow_book): unapproved candidates trade simulated orders in their own
ledger only. The flag that allows it exists in no shipped configuration, never approves anything, and the main book and
the daily engine keep their activation gate unchanged."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from india_quant.engine import activation as A
from india_quant.engine.engine import load_config
from india_quant.intraday import fixtures as FX
from india_quant.intraday import shadow_book as SB
from india_quant.strategy import registry

ROOT = Path(__file__).resolve().parents[1]


def _engine(cfg):
    return SimpleNamespace(cfg=cfg, strategies={}, state=SimpleNamespace(disabled={}), status_fn=registry.status)


class Gate(unittest.TestCase):
    def test_without_the_flag_an_unapproved_strategy_is_refused(self):
        ok, why = A.allows(_engine(load_config()), SimpleNamespace(role="entry", strategy="intraday_orb_volume"))
        self.assertFalse(ok)

    def test_the_flag_allows_only_the_listed_strategies_and_labels_them(self):
        cfg = SB.shadow_config()
        ok, why = A.allows(_engine(cfg), SimpleNamespace(role="entry", strategy="intraday_orb_volume"))
        self.assertTrue(ok)
        self.assertIn("SHADOW", why[0])
        ok, _ = A.allows(_engine(cfg), SimpleNamespace(role="entry", strategy="breakout_20d"))
        self.assertFalse(ok)                                   # anything not listed: the normal gate

    def test_no_shipped_configuration_sets_the_flag(self):
        for p in (ROOT / "config").rglob("*.json"):
            self.assertNotIn("shadow_unapproved", p.read_text(encoding="utf-8"), p)

    def test_nothing_is_approved(self):
        before = (ROOT / "research" / "strategy_status.json").read_bytes()
        SB.shadow_config()
        self.assertEqual(before, (ROOT / "research" / "strategy_status.json").read_bytes())


class Follower(unittest.TestCase):
    def test_reads_only_complete_lines_and_continues(self):
        d = Path(tempfile.mkdtemp())
        p = d / "frames-x.jsonl"
        p.write_text(json.dumps({"k": "t", "t": 1, "d": {}}) + "\n" + '{"k": "t", "t": 2', encoding="utf-8")
        f = SB.Follower()
        self.assertEqual([e["t"] for _, e in f.new_entries(p)], [1])
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(', "d": {}}\n')
        got = f.new_entries(p)
        self.assertEqual([(n, e["t"]) for n, e in got], [(2, 2)])
        self.assertEqual(f.new_entries(p), [])


class Run(unittest.TestCase):
    def test_a_recorded_day_runs_into_its_own_ledger(self):
        out = Path(tempfile.mkdtemp())
        FX.write_recording(out / "feed")
        t = SB.run(out / "shadow", out / "feed", FX.DAY, once=True)
        self.assertIsNotNone(t)
        self.assertTrue((out / "shadow" / "ledger.sqlite").exists())
        self.assertTrue((out / "shadow" / "telemetry.json").exists())
        self.assertGreater(t["candles"]["built"].get("1m", 0), 0)
        self.assertTrue(t["paper"]["reconciliation"]["clean"])
        self.assertEqual(t["errors"] if "errors" in t else [], [])        # every event accepted (none refused)


if __name__ == "__main__":
    unittest.main()


class SeenLive16Nov(unittest.TestCase):
    """Two defects the live data showed on 16 Nov, before any shadow order was trusted."""

    def _candle(self, h, m, o, hi, lo, c):
        import datetime as dt
        ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
        return {"start": dt.datetime(2026, 11, 16, h, m, tzinfo=ist), "o": o, "h": hi, "l": lo, "c": c, "v": 1000,
                "quality": []}

    def test_orb_has_no_opening_range_without_a_0915_candle(self):
        from india_quant.intraday.strategies import IntradayOpeningRange
        s = IntradayOpeningRange({"id": "intraday_orb", "type": "intraday_orb", "timeframe": "5m",
                                  "params": {"range_minutes": 15}})
        late = [self._candle(10, 5 + 5 * k, 100, 100.5, 99.5, 100) for k in range(3)]     # recording began 10:06
        c = self._candle(10, 25, 100, 102, 100, 101.5)
        ev = SimpleNamespace(instrument_id="ITC", event_id="e", ts=c["start"])
        ctx = SimpleNamespace(held=lambda *a: 0, working=lambda *a: [])
        sigs, _ = s.decide(ev, c, late, ctx)
        self.assertEqual(sigs, [])

    def test_size_fits_the_order_and_position_limits(self):
        from india_quant.intraday.strategies import capped_qty
        cfg = load_config()
        e = SimpleNamespace(broker=SimpleNamespace(state=SimpleNamespace(capital=100000.0)), cfg=cfg)
        q = capped_qty(SimpleNamespace(e=e), 293.85, 293.0)                              # a very tight stop
        self.assertGreater(q, 0)
        self.assertLessEqual(q * 293.85, min(cfg["risk"]["max_order_value"], 100000.0 * cfg["risk"]["max_position_pct"] / 100))
        self.assertIsNone(capped_qty(SimpleNamespace(), 100.0, 99.0))                    # no engine: engine sizing
