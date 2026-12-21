"""india_quant.limits: one file for the account's sizing and portfolio limits, split into sleeves (fix plan B2)."""

import copy
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from india_quant import config, limits as L
from india_quant.engine.engine import Engine, load_config
from india_quant.intraday import strategies as IS
from india_quant.research import portfolio as P
from india_quant.risk import engine as RE
from india_quant.risk.engine import load_limits

REPO = Path(__file__).resolve().parents[1]
GOOD = json.loads((REPO / "config/limits/portfolio.json").read_text(encoding="utf-8"))


def _load(doc):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "limits").mkdir()
        (Path(d) / "limits/portfolio.json").write_text(json.dumps(doc), encoding="utf-8")
        return L.load(Path(d))


class Decisions(unittest.TestCase):
    def test_the_users_decisions_are_in_force(self):
        s = L.load()
        pf, tr = s["sleeves"]["portfolio"], s["sleeves"]["trading"]
        self.assertEqual((pf["max_positions"], pf["max_position_pct"], pf["sizing"]), (10, 10.0, "equal_weight"))
        self.assertEqual((pf["capital_pct"], tr["capital_pct"]), (70.0, 30.0))
        self.assertEqual(pf["drawdown_pause_pct"], 20.0)
        self.assertIsNone(pf["max_open_risk_pct"])                    # no stop-based caps on a portfolio
        # the trading sleeve keeps the limits in force before, as % of its own capital
        self.assertEqual((tr["sizing_risk_pct"], tr["max_risk_per_trade_pct"], tr["max_open_risk_pct"], tr["max_positions"],
                          tr["max_position_pct"], tr["max_strategy_exposure_pct"], tr["max_strategy_risk_pct"]),
                         (0.5, 1.0, 3.0, 5, 20.0, 40.0, 2.0))

    def test_sleeves_follow_the_research_kind(self):
        s = L.load()
        self.assertEqual(L.sleeve_of("momentum_12_1", s), "portfolio")
        self.assertEqual(L.sleeve_of("lowvol_momentum", s), "portfolio")
        for sid in ("high52_trend", "gap_and_go", "intraday_orb", "fut_tsmom", None, "manual", "engine_test_threshold"):
            self.assertEqual(L.sleeve_of(sid, s), "trading", sid)


class Validation(unittest.TestCase):
    def test_the_account_kill_may_not_fire_before_a_sleeve_pause(self):
        with self.assertRaises(config.ConfigError):
            _load(dict(GOOD, account_drawdown_kill_pct=10.0))         # 0.3 x 10 + 0.7 x 20 = 17

    def test_bad_sleeves_are_refused(self):
        def bad(**change):
            doc = copy.deepcopy(GOOD)
            for path, v in change.items():
                sleeve, key = path.split("__")
                doc["sleeves"][sleeve][key] = v
            return doc
        for doc in (bad(portfolio__capital_pct=60.0),                  # the shares must add up to 100
                    bad(trading__sizing_risk_pct=None),                # risk sizing needs a risk
                    bad(trading__sizing_risk_pct=2.0),                 # above the per-trade limit
                    bad(portfolio__max_positions=2.5),
                    bad(portfolio__sizing="kelly"),
                    bad(portfolio__kinds=["intraday"]),                # a kind in two sleeves
                    bad(portfolio__default=True)):                     # two defaults
            with self.assertRaises(config.ConfigError):
                _load(doc)


class OneSource(unittest.TestCase):
    def test_no_consumer_file_repeats_a_shared_key(self):
        eng = json.loads((REPO / "config/engine/engine.json").read_text(encoding="utf-8"))
        lim = json.loads((REPO / "config/risk/limits.json").read_text(encoding="utf-8"))
        for name in L.ENGINE_RISK.values():
            self.assertNotIn(name, eng["risk"])
        for name in L.ENGINE_EXECUTION.values():
            self.assertNotIn(name, eng["execution"])
        for name in L.BROKER.values():
            self.assertNotIn(name, lim)
        with self.assertRaises(config.ConfigError):
            L.engine_config({"risk": {"max_position_pct": 20.0}, "execution": {}})
        with self.assertRaises(config.ConfigError):
            L.risk_limits({"max_open_positions": 5})

    def test_every_consumer_reads_the_same_values(self):
        s, cfg, lim = L.load(), load_config(), load_limits()
        cfg["limits_active"] = lim["active_sleeves"] = ["portfolio", "trading"]          # a book running both kinds
        self.assertEqual(lim["max_drawdown_pct"], s["account_drawdown_kill_pct"])
        self.assertEqual(lim["min_cash_buffer_pct"], s["min_cash_buffer_pct"])
        for sid, name in (("momentum_12_1", "portfolio"), ("intraday_orb", "trading")):
            sl = L.sleeve(s, name)
            _, elim, share = L.engine_limits(cfg, sid)
            for ours, theirs in L.ENGINE_RISK.items():
                self.assertEqual(elim[theirs], sl[ours], (sid, theirs))
            _, blim, _ = L.broker_limits(lim, sid)
            for ours, theirs in L.BROKER.items():
                if ours not in L.ACCOUNT:
                    self.assertEqual(blim[theirs], sl[ours], (sid, theirs))
            live = P.live_limits(strategy=sid)
            self.assertEqual((live["sleeve"], live["capital_share"]), (name, share))


class OneSizingRule(unittest.TestCase):
    PAIRS = [(100.0, 98.0), (100.0, 90.0), (250.0, 249.0), (1520.5, 1490.0), (3400.0, 3300.0), (55.2, 50.0),
             (812.0, 700.0), (99.95, 99.5), (2000.0, 1999.0), (430.0, 400.0), (75.0, 74.0), (18000.0, 17500.0),
             (120.0, 60.0), (640.0, 635.0), (1001.0, 980.0), (333.3, 320.0), (90.0, 89.9), (5000.0, 4000.0),
             (260.0, 255.0), (47.5, 45.0)]

    def test_engine_intraday_and_backtest_size_identically(self):
        cfg, capital = load_config(), 100000.0
        cfg["limits_active"] = ["portfolio", "trading"]                                  # a book running both kinds
        fake = SimpleNamespace(cfg=cfg, broker=SimpleNamespace(state=SimpleNamespace(capital=capital)))
        for sid in ("intraday_orb", "momentum_12_1"):
            live = P.live_limits(strategy=sid)
            scap = capital * live["capital_share"]
            for entry, stop in self.PAIRS:
                engine = Engine._size(fake, SimpleNamespace(side="BUY", stop_loss=stop, strategy=sid),
                                      SimpleNamespace(price=entry))
                backtest = P._engine_size({"entry": entry, "stop": stop}, entry - stop, live, scap, scap, 0.0, 0.0)[0]
                self.assertEqual(engine, backtest, (sid, entry, stop))
                if sid == "intraday_orb":
                    self.assertEqual(engine, IS.capped_qty(SimpleNamespace(e=fake), entry, stop) or 0, (entry, stop))

    def test_a_book_of_trading_strategies_keeps_its_whole_capital(self):
        cfg = load_config()
        cfg["limits_active"] = L.active_sleeves(["intraday_orb", "gap_and_go", "high52_trend"], cfg["limits"])
        self.assertEqual(cfg["limits_active"], ["trading"])
        _, _, share = L.engine_limits(cfg, "intraday_orb")
        self.assertEqual(share, 1.0)
        cfg["limits_active"] = L.active_sleeves(["intraday_orb", "momentum_12_1"], cfg["limits"])
        self.assertAlmostEqual(L.engine_limits(cfg, "intraday_orb")[2], 0.3)
        self.assertAlmostEqual(L.engine_limits(cfg, "momentum_12_1")[2], 0.7)

    def test_no_active_sleeves_is_one_pool_as_before(self):
        cfg = load_config()
        s, lim, share = L.engine_limits(cfg, "momentum_12_1")
        self.assertEqual((s["name"], share, lim["max_concurrent_positions"]), (None, 1.0, 5))

    def test_sleeve_sizing(self):
        s = L.load()
        tr, pf = L.sleeve(s, "trading"), L.sleeve(s, "portfolio")
        # trading: 0.5 % of Rs 30,000 = Rs 150 at the stop, capped at 20 % of Rs 30,000
        self.assertEqual(L.position_size(30000.0, 100.0, 90.0, tr), 15)
        self.assertEqual(L.position_size(30000.0, 100.0, 99.9, tr), 60)
        # portfolio: 10 % of Rs 70,000, whatever the stop
        self.assertEqual(L.position_size(70000.0, 100.0, 90.0, pf), 70)
        self.assertEqual(L.position_size(70000.0, 100.0, None, pf), 70)
        self.assertEqual(L.position_size(70000.0, 100.0, 100.0, pf), 0)
        self.assertEqual(L.position_size(70000.0, 100.0, 90.0, pf, max_order_qty=7), 7)


class BrokerSleeves(unittest.TestCase):
    """risk.engine.check on a sleeve: its own capital and limits; the account's cash and losses."""

    def view(self, **kw):
        base = dict(capital=100000.0, equity=100000.0, available=100000.0, quote_age=1.0, feed_silence=1.0, price=100.0,
                    notional=7000.0, cash_needed=7000.0, order_risk=700.0, participation=0.1, day_loss=0.0, week_loss=0.0,
                    drawdown=0.0, positions_after=1, gross_after=7000.0, open_risk_after=700.0, consecutive_losses=0,
                    sector_after=7000.0, group_risk_after=700.0, strategy_allowed=True, sector="IT")
        base.update(kw)
        return RE.View(**base)

    def limits(self, sid):
        lim = load_limits()
        _, blim, _ = L.broker_limits(lim, sid)
        s = L.sleeve(lim["limits"], L.sleeve_of(sid, lim["limits"]))
        blim["sleeve_drawdown_pause_pct"] = s["drawdown_pause_pct"]
        if s["max_open_risk_pct"] is None:
            blim["max_group_risk_pct"] = None
        return blim

    def test_a_portfolio_order_is_not_held_to_stop_based_caps(self):
        v = self.view(sleeve="portfolio", sleeve_capital=70000.0, open_risk_after=7000.0, group_risk_after=7000.0)
        self.assertEqual(RE.check(v, self.limits("momentum_12_1")), [])

    def test_a_trading_order_is_held_to_its_sleeve(self):
        v = self.view(sleeve="trading", sleeve_capital=30000.0, notional=6000.0, order_risk=150.0, open_risk_after=1200.0,
                      gross_after=6000.0, sector_after=6000.0, group_risk_after=150.0)
        out = RE.check(v, self.limits("intraday_orb"))
        self.assertTrue(any("total open risk in sleeve trading" in r for r in out), out)   # 4 % of Rs 30,000 > 3 %

    def test_a_portfolio_sleeve_pauses_at_its_drawdown(self):
        v = self.view(sleeve="portfolio", sleeve_capital=70000.0, sleeve_drawdown=14500.0)  # 20.7 % of Rs 70,000
        out = RE.check(v, self.limits("momentum_12_1"))
        self.assertTrue(any("sleeve portfolio drawdown" in r for r in out), out)

    def test_eleven_portfolio_names_are_refused(self):
        v = self.view(sleeve="portfolio", sleeve_capital=70000.0, positions_after=11)
        self.assertTrue(any("open positions in sleeve portfolio" in r for r in RE.check(v, self.limits("momentum_12_1"))))


class SimulatorSleeves(unittest.TestCase):
    def test_portfolio_replay_reserves_fees_and_pauses(self):
        D = [dt.date(2024, 1, 1) + dt.timedelta(days=i) for i in range(12)]
        live = P.live_limits(strategy="momentum_12_1")
        trades = [{"n": 0, "symbol": "AAA", "entry_date": D[0], "exit_date": D[2], "entry": 100.0, "stop": 90.0,
                   "exit": 70.0, "exit_why": "", "reason": ""},                         # -30 % on Rs 7,000
                  {"n": 1, "symbol": "BBB", "entry_date": D[0], "exit_date": D[2], "entry": 100.0, "stop": 90.0,
                   "exit": 70.0, "exit_why": "", "reason": ""}]
        trades += [{"n": 10 + i, "symbol": "C%02d" % i, "entry_date": D[0], "exit_date": D[2], "entry": 100.0,
                    "stop": 90.0, "exit": 55.0, "exit_why": "", "reason": ""} for i in range(8)]
        trades.append({"n": 99, "symbol": "ZZZ", "entry_date": D[4], "exit_date": D[6], "entry": 100.0, "stop": 90.0,
                       "exit": 100.0, "exit_why": "", "reason": ""})
        closes = {t["symbol"]: (list(D), [100.0] * len(D)) for t in trades}
        sim = P.simulate(trades, closes, D, live, capital=70000.0)
        first = [f for f in sim["fills"] if f["entry_date"] == D[0].isoformat()]
        self.assertEqual(len(first), 9)
        self.assertTrue(all(f["shares"] == 70 for f in first))          # 10 % of Rs 70,000 at Rs 100
        opening_refusals = [r for r in sim["refused"] if r["date"] == D[0].isoformat()]
        self.assertEqual([r["reason"] for r in opening_refusals], ["insufficient cash in sleeve after fees"])
        self.assertEqual(sim["refused"][-1]["symbol"], "ZZZ")
        self.assertIn("sleeve paused", sim["refused"][-1]["reason"])


if __name__ == "__main__":
    unittest.main()
