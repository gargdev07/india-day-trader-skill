"""india_quant.limits: one file for the account's sizing and portfolio limits (fix plan B2)."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from india_quant import config, limits as L
from india_quant.engine.engine import Engine, load_config
from india_quant.intraday import strategies as IS
from india_quant.research import portfolio as P
from india_quant.risk.engine import load_limits

REPO = Path(__file__).resolve().parents[1]


class OneSource(unittest.TestCase):
    def test_the_user_decision_is_in_force(self):
        s = L.load()
        self.assertEqual((s["max_positions"], s["max_position_pct"], s["max_gross_exposure_pct"]), (10, 10.0, 100.0))

    def test_no_consumer_file_repeats_a_shared_key(self):
        eng = json.loads((REPO / "config/engine/engine.json").read_text(encoding="utf-8"))
        lim = json.loads((REPO / "config/risk/limits.json").read_text(encoding="utf-8"))
        for name in L.ENGINE_RISK.values():
            self.assertNotIn(name, eng["risk"])
        for name in L.ENGINE_EXECUTION.values():
            self.assertNotIn(name, eng["execution"])
        for name in L.BROKER.values():
            self.assertNotIn(name, lim)

    def test_every_consumer_reads_the_same_values(self):
        s, cfg, lim, live = L.load(), load_config(), load_limits(), P.live_limits()
        for k, name in L.ENGINE_RISK.items():
            self.assertEqual(cfg["risk"][name], s[k], name)
        for k, name in L.ENGINE_EXECUTION.items():
            self.assertEqual(cfg["execution"][name], s[k], name)
        for k, name in L.BROKER.items():
            self.assertEqual(lim[name], s[k], name)
        for k in L.KEYS:
            self.assertEqual(live[k], s[k], k)

    def test_a_repeated_key_is_refused(self):
        with self.assertRaises(config.ConfigError):
            L.engine_config({"risk": {"max_position_pct": 20.0}, "execution": {}})
        with self.assertRaises(config.ConfigError):
            L.risk_limits({"max_open_positions": 5})

    def test_bad_values_are_refused(self):
        good = json.loads((REPO / "config/limits/portfolio.json").read_text(encoding="utf-8"))
        for bad in ({"max_positions": 0}, {"max_positions": 2.5}, {"sizing_risk_pct": 2.0}, {"max_order_value": "x"}):
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "limits").mkdir()
                (Path(d) / "limits/portfolio.json").write_text(json.dumps(dict(good, **bad)), encoding="utf-8")
                with self.assertRaises(config.ConfigError, msg=str(bad)):
                    L.load(Path(d))


class OneSizingRule(unittest.TestCase):
    PAIRS = [(100.0, 98.0), (100.0, 90.0), (250.0, 249.0), (1520.5, 1490.0), (3400.0, 3300.0), (55.2, 50.0),
             (812.0, 700.0), (99.95, 99.5), (2000.0, 1999.0), (430.0, 400.0), (75.0, 74.0), (18000.0, 17500.0),
             (120.0, 60.0), (640.0, 635.0), (1001.0, 980.0), (333.3, 320.0), (90.0, 89.9), (5000.0, 4000.0),
             (260.0, 255.0), (47.5, 45.0)]

    def test_engine_intraday_and_backtest_size_identically(self):
        cfg = load_config()
        capital = 100000.0
        fake = SimpleNamespace(cfg=cfg, broker=SimpleNamespace(state=SimpleNamespace(capital=capital)))
        live = P.live_limits()
        for entry, stop in self.PAIRS:
            engine = Engine._size(fake, SimpleNamespace(side="BUY", stop_loss=stop), SimpleNamespace(price=entry))
            intraday = IS.capped_qty(SimpleNamespace(e=fake), entry, stop) or 0
            t = {"entry": entry, "stop": stop}
            backtest = P._engine_size(t, entry - stop, live, capital, capital, 0.0, 0.0)[0]
            self.assertEqual(engine, intraday, (entry, stop))
            self.assertEqual(engine, backtest, (entry, stop))

    def test_size_is_capped_by_position_and_order(self):
        s = L.load()
        # 0.5 % of Rs 1 lakh = Rs 500 risk; a Rs 0.10 stop would ask for 5,000 shares of a Rs 100 stock
        self.assertEqual(L.position_size(100000.0, 100.0, 99.9, s), int(100000 * s["max_position_pct"] / 100 // 100))
        self.assertEqual(L.position_size(100000.0, 100.0, 100.0, s), 0)
        self.assertEqual(L.position_size(100000.0, 100.0, 90.0, s, max_order_qty=7), 7)


if __name__ == "__main__":
    unittest.main()
