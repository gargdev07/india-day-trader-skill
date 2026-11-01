"""One trade end to end on real NSE bars: BAJAJ-AUTO, Friday Oct 30 2026.
entry -> exit -> timemachine -> budget -> risk -> broker, every number from the fixtures."""

import json
import os
import shutil
import tempfile
import unittest
from decimal import Decimal

from _load import fx, load, run, run_json

entry = load("trader-entry", "entry")
exitp = load("trader-exit", "exit")
tm = load("trader-timemachine", "timemachine")
size = load("trader-budget", "size")
check = load("trader-risk", "check")
ticket = load("trader-broker", "ticket")

BARS = fx("entry", "BAJAJ-AUTO-1d5m.json")
SIXTY = fx("tm", "BAJAJ-AUTO-60d5m.json.gz")
EXAMPLE_CFG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "trader-budget", "config.example.json")


class Entry(unittest.TestCase):
    def test_waiting_while_the_940_bar_forms(self):
        code, r = run_json(entry, ["check", "BAJAJ-AUTO", "--offline", BARS, "--now", "2026-10-30 09:43", "--json"])
        self.assertEqual(r["status"], "waiting")
        self.assertEqual(r["symbol"], "BAJAJ-AUTO")

    def test_triggered_at_945(self):
        code, r = run_json(entry, ["check", "BAJAJ-AUTO", "--offline", BARS, "--now", "2026-10-30 09:45", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(r["status"], "triggered")
        self.assertEqual(r["symbol"], "BAJAJ-AUTO")  # NSE's symbol, not Yahoo's BAJAJ-AUTO.NS
        self.assertEqual(r["trigger"]["price"], 10402.0)
        self.assertEqual(r["opening_range"]["high"], 10386.0)
        self.assertEqual(r["opening_range"]["low"], 10314.0)

    def test_before_the_open(self):
        code, r = run_json(entry, ["check", "BAJAJ-AUTO", "--offline", BARS, "--now", "2026-10-30 09:05", "--json"])
        self.assertNotEqual(r["status"], "triggered")


class Exit(unittest.TestCase):
    def test_nse_tick_bands(self):
        for price, tick in (("120", "0.01"), ("640", "0.05"), ("1164.9", "0.10"), ("6000", "0.50"),
                            ("10402", "1.00"), ("31000", "5.00")):
            self.assertEqual(exitp.tick_size(price), Decimal(tick), price)

    def test_midpoint_stop_and_2r_target(self):
        p = exitp.compute(10402, "or_mid", None, "r", Decimal(2), or_high=10386, or_low=10314)
        self.assertEqual((p["stop"], p["target"], p["risk"]), (Decimal("10350.00"), Decimal("10506.00"),
                                                             Decimal("52.00")))

    def test_stop_rounds_down_onto_the_grid(self):
        # 1164.90 is in the 0.10 band: a 1% stop is 1153.251 -> 1153.20, never 1153.25
        p = exitp.compute(Decimal("1164.90"), "pct", Decimal(1), "r", Decimal(1))
        self.assertEqual(p["stop"], Decimal("1153.20"))
        self.assertEqual(p["target"], Decimal("1176.60"))

    def test_plan_cli_flat_by_1515(self):
        code, plan = run_json(exitp, ["plan", "--symbol", "BAJAJ-AUTO", "--entry", "10402", "--or-high", "10386",
                                      "--or-low", "10314", "--now", "2026-10-30 09:45", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(plan["flat_by"], "15:15")
        self.assertEqual(float(plan["stop"]), 10350.0)


class TimeMachine(unittest.TestCase):
    def test_seed_19_is_repeatable(self):
        args = ["run", "--symbol", "BAJAJ-AUTO", "--date", "2026-10-30", "--entry", "10402", "--stop", "10350",
                "--target", "10506", "--entry-time", "9:45 AM", "--offline", SIXTY, "--now", "2026-10-30 10:00",
                "--json"]
        code, a = run_json(tm, args)
        code2, b = run_json(tm, args)
        self.assertEqual(a["mc"], b["mc"])
        mc = a["mc"]
        self.assertEqual(round(mc["p_target"] * 100, 1), 27.5)
        self.assertEqual(round(mc["p_stop"] * 100, 1), 63.0)
        h = a["history"]
        self.assertEqual((h["sessions"], h["triggered"], h["target"], h["stop"], h["close"]), (59, 32, 7, 15, 10))

    def test_quiet_bars_are_filled_flat(self):
        s = {i: {"date": "2026-10-29", "slot": i, "c": 100.0 + i} for i in range(tm.SESSION_BARS) if i not in (7, 40)}
        self.assertEqual(tm.fill_quiet_bars(s), 2)
        self.assertEqual(s[7]["c"], s[6]["c"])
        self.assertEqual(s[7]["v"], 0)
        gappy = {i: {"c": 1.0} for i in range(1, tm.SESSION_BARS)}  # no opening bar
        self.assertIsNone(tm.fill_quiet_bars(gappy))


class SizeRiskTicket(unittest.TestCase):
    """budget -> risk -> broker in a temp trader/ folder with the example config."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d)
        self.cfg = os.path.join(self.d, "config.json")
        shutil.copy(EXAMPLE_CFG, self.cfg)
        code, _ = run_json(exitp, ["plan", "--symbol", "BAJAJ-AUTO", "--entry", "10402", "--or-high", "10386",
                                   "--or-low", "10314", "--target", "2R", "--now", "2026-10-30 09:45", "--json",
                                   "--write", os.path.join(self.d, "plan.json")])
        self.plan = os.path.join(self.d, "plan.json")
        with open(os.path.join(self.d, "newsgate.json"), "w", encoding="utf-8") as fh:  # trader-news --gate
            json.dump({"date": "2026-10-30", "symbols": {"BAJAJ-AUTO": {"verdict": "CLEAR", "reasons": []}}}, fh)
        self.orders = os.path.join(self.d, "orders.json")
        self.p = lambda n: os.path.join(self.d, n)

    def size(self):
        return run(size, ["--plan", self.plan, "--config", self.cfg, "--portfolio", self.p("pf.json"),
                          "--now", "2026-10-30 10:00", "--write", self.orders])

    def risk(self, orders=None, now="2026-10-30 10:00"):
        return run_json(check, ["--orders", orders or self.orders, "--config", self.cfg,
                                "--portfolio", self.p("pf.json"), "--prices", self.p("prices.json"),
                                "--state", self.p("broker.json"), "--out", self.p("risk.json"),
                                "--news-gate", self.p("newsgate.json"),
                                "--now", now, "--json"])

    def test_the_position_cap_decides_7_shares(self):
        code, text, err = self.size()
        self.assertEqual(code, 0, err)
        with open(self.orders, encoding="utf-8") as fh:
            o = json.load(fh)["orders"][0]
        self.assertEqual((o["symbol"], o["qty"], o["stop_loss_stop_price"], o["take_profit_limit_price"]),
                         ("BAJAJ-AUTO", "7", "10350.00", "10506.00"))
        self.assertIn("position cap", o["why"])
        self.assertIn("₹364", text)

    def test_risk_passes_7_and_blocks_8(self):
        self.size()
        code, res = self.risk()
        self.assertEqual(code, 0)
        self.assertEqual(res["results"][0]["verdict"], "PASS")
        with open(self.orders, encoding="utf-8") as fh:
            doc = json.load(fh)
        doc["orders"][0]["qty"] = "8"
        with open(self.p("o8.json"), "w", encoding="utf-8") as fh:
            json.dump(doc, fh)
        code, res = self.risk(self.p("o8.json"))
        reasons = " ".join(res["results"][0]["reasons"])
        self.assertIn("max order", reasons)
        self.assertIn("75% cap", reasons)

    def test_the_window_is_ist(self):
        self.size()
        code, res = self.risk(now="2026-10-30 09:25")
        self.assertIn("09:30 IST", " ".join(res["results"][0]["reasons"]))

    def test_the_kite_calls(self):
        self.size()
        with open(self.orders, encoding="utf-8") as fh:
            o = json.load(fh)["orders"][0]
        cfg = {"exchange": "NSE", "product": "MIS"}
        e = ticket.entry_call(o, cfg)
        self.assertEqual(e, {"variety": "regular", "exchange": "NSE", "tradingsymbol": "BAJAJ-AUTO",
                             "transaction_type": "BUY", "quantity": 7, "product": "MIS",
                             "order_type": "MARKET", "validity": "DAY", "tag": "daytrader"})
        s = ticket.stop_call(o, cfg, "5")  # a partial fill: the stop covers what filled
        self.assertEqual((s["transaction_type"], s["order_type"], s["trigger_price"], s["quantity"]),
                         ("SELL", "SL-M", 10350, 5))
        self.assertNotIn("take_profit_limit_price", json.dumps(e) + json.dumps(s))

    def test_kite_refuses_what_it_cannot_take(self):
        for bad in ({"symbol": "X", "side": "buy", "notional": "5000", "type": "market"},
                    {"symbol": "X", "side": "buy", "qty": "1", "type": "trailing_stop"},
                    {"symbol": "X", "side": "buy", "qty": "1", "type": "market", "time_in_force": "gtc"}):
            with self.assertRaises(ticket.TicketError):
                ticket.entry_call(bad, {})

    def test_paper_true_is_a_dry_run(self):
        self.size()
        self.risk()
        code, text, _ = run(ticket, ["show", "--orders", self.orders, "--config", self.cfg,
                                     "--risk", self.p("risk.json"), "--state", self.p("broker.json"),
                                     "--now", "2026-10-30 10:00"])
        self.assertIn("DRY RUN", text)
        self.assertIn("Claude would call place_order", text)
        self.assertNotIn("Alpaca", text)

    def test_a_yes_names_this_order_only(self):
        o = {"symbol": "BAJAJ-AUTO", "side": "buy", "qty": "7", "type": "market"}
        self.assertTrue(ticket.parse_yes("yes", o, ["BAJAJ-AUTO", "M&M"])[0])
        self.assertFalse(ticket.parse_yes("yes M&M", o, ["BAJAJ-AUTO", "M&M"])[0])
        self.assertFalse(ticket.parse_yes("yes to all", o)[0])
        self.assertFalse(ticket.parse_yes("yes 8 shares", o)[0])


if __name__ == "__main__":
    unittest.main()
