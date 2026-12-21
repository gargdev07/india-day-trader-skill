"""Fix plan Phase 2 (B3-B7): one intraday simulator, no defaulted exits, the Kotak cost schedule, the SEBI protection band
on algo market orders, and the small fixes."""

import csv
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant import config, costs as C, protection as PR  # noqa: E402
from india_quant.engine import ohlc  # noqa: E402
from india_quant.intraday import research as IR  # noqa: E402
from india_quant.intraday import strategies as IS  # noqa: E402
from india_quant.paper import matching as M  # noqa: E402
from india_quant.paper.models import Instrument, Quote  # noqa: E402
from india_quant.research import cost_check as CC  # noqa: E402
from india_quant.research import portfolio as P  # noqa: E402
from india_quant.strategy import library as L  # noqa: E402
from india_quant.strategy import registry, sim  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
DAY = dt.date(2026, 11, 3)


def orb_day(breakout_open=101.2, after=None, n=75):
    """A day whose 09:15-09:30 range is 99-101, a 09:35 close above it (the ORB signal), then `after` bars."""
    bars = [{"o": 100.0, "h": 101.0, "l": 99.0, "c": 100.5, "v": 1000}] * 3
    bars = bars + [{"o": 100.6, "h": 101.6, "l": 100.4, "c": 101.5, "v": 1500}]       # 09:30 bar closes above 101
    bars.append({"o": breakout_open, "h": breakout_open + 0.3, "l": breakout_open - 0.2, "c": breakout_open + 0.1, "v": 900})
    for x in after or []:
        bars.append(x)
    while len(bars) < n:
        last = bars[-1]["c"]
        bars.append({"o": last, "h": last + 0.1, "l": last - 0.1, "c": last, "v": 500})
    return bars


class OneIntradaySimulator(unittest.TestCase):
    """B3: the registry path and the harness are the same model."""

    def test_both_entry_points_give_the_same_trade(self):
        bars = orb_day(after=[{"o": 101.5, "h": 106.0, "l": 101.4, "c": 105.0, "v": 900}])
        mine, _ = sim.run_intraday_strategy(L.ORB15(), {"X": {DAY: bars}}, {})
        harness = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, bars))
        self.assertEqual(len(mine), 1)
        self.assertEqual((mine[0]["entry"], mine[0]["stop"], mine[0]["exit"], mine[0]["exit_why"]),
                         (harness["entry"], harness["stop"], harness["exit"], harness["exit_reason"]))

    def test_entry_is_the_next_open_and_the_target_exit_pays_slippage(self):
        bars = orb_day(after=[{"o": 101.5, "h": 106.0, "l": 101.4, "c": 105.0, "v": 900}])
        t = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, bars), slip_bps=10.0)
        self.assertAlmostEqual(t["entry"], round(101.2 * 1.001, 2))          # the bar AFTER the signal, not its close
        self.assertEqual(t["exit_reason"], "target")
        self.assertAlmostEqual(t["exit"], round(t["target"] * 0.999, 2))     # slippage on every exit, the target too
        pre = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, bars), slip_bps=10.0, **IR.PREREG_E00335)
        self.assertAlmostEqual(pre["exit"], round(pre["target"], 2))         # the pre-registered execution, unchanged

    def test_one_square_off_time_from_config(self):
        cfg = config.load("intraday/intraday.json")
        self.assertEqual(IS.square_off(), cfg["square_off"])
        self.assertTrue(all("square_off" not in (s.get("params") or {}) for s in cfg["strategies"]))
        t = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, orb_day()))
        hh, mm = map(int, cfg["square_off"].split(":"))
        self.assertEqual(t["exit_reason"], "time")
        self.assertEqual((t["exit_at"].hour, t["exit_at"].minute), (hh, mm))

    def test_missing_bar_while_exposed_is_not_a_fictitious_exit(self):
        bars = orb_day()
        bars[5] = None
        t = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, bars))
        self.assertTrue(t["unresolved"])
        self.assertNotIn("exit", t)
        s = IR.summary([], [t], 1, 1)
        self.assertEqual(s["unresolved_trades"], 1)
        self.assertIn("incomplete evidence", s["verdict"])
        with self.assertRaisesRegex(ValueError, "Unresolved intraday trade"):
            sim.run_intraday_strategy(L.ORB15(), {"X": {DAY: bars}})
        unresolved = []
        trades, _ = sim.run_intraday_strategy(L.ORB15(), {"X": {DAY: bars}}, unresolved=unresolved)
        self.assertEqual(trades, [])
        self.assertEqual(len(unresolved), 1)

    def test_missing_square_off_and_truncated_signal_are_safe(self):
        bars = orb_day(n=20)
        t = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, bars))
        self.assertTrue(t["unresolved"])
        # The old confirmatory model remains explicitly reproducible.
        old = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, bars), **IR.PREREG_E00335)
        self.assertEqual(old["exit_reason"], "time (last bar)")
        short = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, bars[:4]))
        self.assertEqual(short["skipped"], "no bar after the signal")

    def test_the_previous_close_is_given_never_the_last_bar(self):
        gap = registry.get("gap_and_go")
        bars = [{"o": 103.0, "h": 104.0, "l": 102.5, "c": 103.5, "v": 1000}] * 3 + \
               [{"o": 103.6, "h": 104.6, "l": 103.5, "c": 104.5, "v": 1500}]
        bars += [{"o": 104.6, "h": 104.8, "l": 104.4, "c": 104.6, "v": 500}] * 71
        none, _ = sim.run_intraday_strategy(gap, {"X": {DAY: bars}}, {})
        self.assertEqual(none, [])                                           # no official close given: no gap trade
        got, _ = sim.run_intraday_strategy(gap, {"X": {DAY: bars}}, {"prev_close_by_symbol": {"X": {DAY: 100.0}}})
        self.assertEqual(len(got), 1)

    def test_the_old_intraday_simulator_is_gone(self):
        self.assertFalse(hasattr(sim, "run_intraday"))


class ProtectionBand(unittest.TestCase):
    """B6: Kotak's published bands; a gap beyond the band is a missed trade, in the backtest and at the paper broker."""

    def test_kotak_bands(self):
        self.assertAlmostEqual(PR.band("cash", 50.0), 1.0)             # below Rs 100: 2 %
        self.assertAlmostEqual(PR.band("cash", 250.0), 2.5)            # Rs 100-500: 1 %
        self.assertAlmostEqual(PR.band("cash", 2000.0), 10.0)          # above Rs 500: 0.5 %
        self.assertAlmostEqual(PR.band("options", 0.5), 0.1)           # below Rs 1: Rs 0.10
        self.assertAlmostEqual(PR.band("options", 50.0), 1.5)          # Rs 10-100: 3 %
        self.assertTrue(PR.missed("cash", 1000.0, 1005.01))
        self.assertFalse(PR.missed("cash", 1000.0, 1005.0))

    def test_a_gap_beyond_the_band_is_a_missed_backtest_trade(self):
        bars = orb_day(breakout_open=103.0)                            # signal close 101.5, limit 101.5 x 1.01
        t = IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, bars))
        self.assertTrue(t.get("missed"), t)
        s = IR.summary([], [t], 1, 1)
        self.assertEqual((s["missed_beyond_protection_band"], s["missed_rate"]), (1, 1.0))
        self.assertIn("entry", IR.simulate_day(IS.registry_rule("orb_15m"), {}, IR.candles(DAY, orb_day(102.4))))

    def test_a_marketable_protected_fill_never_exceeds_limit_after_slippage(self):
        limit = PR.limit("cash", "BUY", 101.5)
        bars = IR.candles(DAY, orb_day(limit - 0.01))
        t = IR.trade_path(IS.registry_rule("orb_15m"), {}, bars, slip_bps=10)
        self.assertAlmostEqual(t["entry"], limit)

    def test_a_protected_market_entry_rests_when_the_market_ran_past_it(self):
        cfg = config.load("paper/execution.json")
        inst = Instrument("X", "cash")
        t0 = dt.datetime(2026, 11, 3, 10, 0, tzinfo=IST)
        order = {"instrument": inst, "side": "BUY", "order_type": "MARKET", "qty": 10, "filled": 0, "price": None,
                 "active_from": t0, "protection_limit": PR.limit("cash", "BUY", 1000.0, cfg), "rested": False}
        far = Quote("X", t0 + dt.timedelta(seconds=1), 1012.0, bid=1011.5, ask=1012.5, bid_size=10 ** 5, ask_size=10 ** 5,
                    volume=10 ** 7)
        r = M.match(order, far, cfg, t0 + dt.timedelta(seconds=1))
        self.assertEqual(r["qty"], 0)                                   # never filled beyond the band
        self.assertEqual(r["note"], "limit not traded through")
        near = Quote("X", t0 + dt.timedelta(seconds=1), 1001.0, bid=1000.5, ask=1001.5, bid_size=10 ** 5,
                     ask_size=10 ** 5, volume=10 ** 7)
        r = M.match(order, near, cfg, t0 + dt.timedelta(seconds=1))
        self.assertGreater(r["qty"], 0)
        self.assertLessEqual(r["price"], order["protection_limit"])

    def test_the_account_replay_refuses_a_missed_entry(self):
        days = [dt.date(2026, 11, 2), dt.date(2026, 11, 3), dt.date(2026, 11, 4)]
        closes = {"X": (days, [100.0, 110.0, 111.0])}
        t = {"n": 0, "symbol": "X", "signal_date": days[0], "entry_date": days[1], "exit_date": days[2],
             "entry": 106.0, "stop": 100.0, "exit": 111.0}
        lim = P.protocol_limits()
        out = P.simulate([t], closes, days, lim, protection=True)
        self.assertEqual(out["fills"], [])
        self.assertEqual(out["refused"][0]["reason"], "missed: opened beyond the protection band")
        self.assertEqual(len(P.simulate([t], closes, days, lim)["fills"]), 1)      # without the band it was taken


class NoDefaultExits(unittest.TestCase):
    """B4: a strategy without its own exits is refused at start-up."""

    def test_a_strategy_without_exits_is_refused(self):
        from india_quant.engine import exits as X

        class Bare:
            cfg = {}
            test = False

        class Own:
            OWN_EXITS = True
            cfg = {}
            test = False

        with self.assertRaises(config.ConfigError) as e:
            X.check_exits({"bare": Bare(), "own": Own(), "cfg": type("C", (), {"cfg": {"exits": {"stop_pct": 2.0}}})()})
        self.assertIn("bare", str(e.exception))
        self.assertNotIn("own", str(e.exception).split(":")[1])
        X.check_exits({"own": Own()})

    def test_the_engine_refuses_at_start_up(self):
        from india_quant.engine.engine import Engine, SimClock, load_config

        class Bare:
            cfg = {}
            test = False

        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(config.ConfigError):
            Engine(Path(tmp) / "h", load_config(), SimClock(), strategy_loader=lambda c, f: {"bare": Bare()})

    def test_every_shipped_strategy_states_its_exits(self):
        from india_quant.engine.exits import check_exits
        cfg = config.load("engine/engine.json")
        self.assertNotIn("default", cfg["exits"])
        self.assertIn("unowned", cfg["exits"])
        for s in config.load("intraday/intraday.json")["strategies"]:
            cls = IS.TYPES[s["type"]]
            self.assertTrue(getattr(cls, "OWN_EXITS", False) or s.get("exits"), s["id"])
        check_exits({s["id"]: type("S", (), {"cfg": s})() for s in cfg["strategies"]})


class KotakCosts(unittest.TestCase):
    """B5: Kotak's schedule by channel, the statutory rows shared, a contract note reconciled."""

    def test_channels(self):
        d = dt.date(2026, 11, 17)
        api = C.order_costs("cash_intraday", d, "buy", 50000.0, "kotak_neo:api").components
        app = C.order_costs("cash_intraday", d, "buy", 50000.0, "kotak_neo:app").components
        z = C.order_costs("cash_intraday", d, "buy", 50000.0, "zerodha_nse").components
        self.assertEqual(api["brokerage"], 0.0)
        self.assertAlmostEqual(app["brokerage"], 10.0)                 # Rs 10 or 0.05 %, the lower
        self.assertAlmostEqual(C.order_costs("cash_intraday", d, "buy", 10000.0, "kotak_neo:app").components["brokerage"], 5.0)
        for k in ("stt", "exchange", "sebi", "stamp"):                  # the statutory rows are the same
            self.assertAlmostEqual(api[k], z[k])
        dp = C.order_costs("cash_delivery", d, "sell", 10000.0, "kotak_neo:api").components["dp"]
        self.assertAlmostEqual(dp, 20.0)                                # 0.04 %, at least Rs 20
        self.assertAlmostEqual(C.order_costs("cash_delivery", d, "sell", 100000.0, "kotak_neo:api").components["dp"], 40.0)
        with self.assertRaises(C.CostError):
            C.schedule("kotak_neo")                                     # a channel must be named

    def test_the_zerodha_schedule_is_unchanged_and_still_the_default(self):
        self.assertEqual(C.DEFAULT, "zerodha_nse")
        self.assertTrue(CC.sweep(C.order_costs)["clean"])

    def test_a_contract_note_reconciles_or_says_where_not(self):
        d = dt.date(2026, 11, 17)
        rows = []
        for seg, side, v in (("cash_intraday", "buy", 50000.0), ("cash_intraday", "sell", 50500.0)):
            comps = C.order_costs(seg, d, side, v, "kotak_neo:api").components
            rows.append(dict(date=d.isoformat(), segment=seg, side=side, value=v, **{k: round(x, 2) for k, x in comps.items()}))
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "note.csv")
            with open(p, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(CC.NOTE_FIELDS))
                w.writeheader()
                w.writerows(rows)
            self.assertTrue(CC.reconcile_note(CC.read_note(p), "kotak_neo:api")["reconciled"])
            r = CC.reconcile_note(CC.read_note(p), "kotak_neo:app")       # Rs 10 brokerage a side the note did not charge
            self.assertFalse(r["reconciled"])
            self.assertEqual({x["component"] for x in r["differences"]}, {"brokerage", "gst"})

    def test_the_kotak_schedule_is_secondary(self):
        doc = json.loads((REPO / "config" / "costs" / "kotak_neo.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["verification"], "secondary")
        rules = doc["rules"] + [r for rs in doc["channels"].values() for r in rs]
        self.assertTrue(all(r["verified"] != "primary" for r in rules))


class SmallFixes(unittest.TestCase):
    """B7: configs pass a schema test; the modelled spread follows the stock's traded value."""

    def test_forward_tracking_names_each_version_once(self):
        cfg = config.load("live/forward.json")
        keys = [(registry.get(*s.split("@", 1)) if "@" in s else registry.get(s)).definition.key() for s in cfg["track"]]
        self.assertEqual(len(keys), len(set(keys)), sorted(k for k in keys if keys.count(k) > 1))

    def test_the_test_strategy_is_marked_and_trades_test_instruments_only(self):
        for s in config.load("intraday/intraday.json")["strategies"]:
            if s["type"] == "intraday_test_breakout":
                self.assertTrue(s.get("test_only"))
                self.assertTrue(s["note"].startswith("TEST ONLY"))
                self.assertTrue(s["instruments"] and all(i.startswith("TEST") for i in s["instruments"]))

    def test_config_schema(self):
        ex = config.load("paper/execution.json")
        for k in ("latency_ms", "slippage_bps", "modelled_half_spread_bps", "cash_half_spread_by_traded_value",
                  "algo_market_protection"):
            self.assertIn(k, ex)
        tiers = ex["cash_half_spread_by_traded_value"]["tiers"]
        self.assertEqual([t[0] for t in tiers], sorted((t[0] for t in tiers), reverse=True))
        self.assertEqual(tiers[-1][0], 0.0)
        for kind in ("cash", "futures", "options"):
            b = ex["algo_market_protection"][kind]
            self.assertIsNone(b[-1][0])
        icfg = config.load("intraday/intraday.json")
        self.assertRegex(icfg["square_off"], r"^1[45]:[0-5]\d$")
        for name in ("zerodha_nse", "kotak_neo:api", "kotak_neo:app"):
            C._SCHEDULES.pop(name, None)
            C.schedule(name)                                             # loads, no overlapping rules

    def test_spread_by_traded_value_never_below_the_flat_value(self):
        ex = config.load("paper/execution.json")
        flat = ex["modelled_half_spread_bps"]["cash"]
        self.assertEqual(ohlc.half_spread_bps(ex, None), flat)
        self.assertEqual(ohlc.half_spread_bps(ex, 5e9), flat)             # Rs 500 crore a day: unchanged
        self.assertEqual(ohlc.half_spread_bps(ex, 3e8), 8.0)
        self.assertEqual(ohlc.half_spread_bps(ex, 6e7), 15.0)
        self.assertEqual(ohlc.half_spread_bps(ex, 1e6), 30.0)
        self.assertTrue(all(ohlc.half_spread_bps(ex, v) >= flat for v in (1.0, 1e5, 1e7, 1e8, 1e9, 1e11)))
        thin = ohlc.with_spread(ex, 1e6)
        self.assertGreater(ohlc.adverse(100.0, "BUY", thin), ohlc.adverse(100.0, "BUY", ex))
        self.assertIs(ohlc.with_spread(ex, 5e9), ex)


if __name__ == "__main__":
    unittest.main()
