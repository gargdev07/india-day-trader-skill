"""trader-backtest, trader-goal and the trusted-news gate."""

import datetime
import gzip
import json
import os
import shutil
import tempfile
import unittest

from _load import fx, load, run, run_json

bt = load("trader-backtest", "backtest")
goal = load("trader-goal", "goal")
news = load("trader-news", "news")
check = load("trader-risk", "check")

UTC = datetime.timezone.utc


def bajaj_days():
    with gzip.open(fx("tm", "BAJAJ-AUTO-60d5m.json.gz"), "rt", encoding="utf-8") as fh:
        return bt.sessions(fh.read(), "BAJAJ-AUTO", datetime.date(2026, 11, 1))


class Backtest(unittest.TestCase):
    def test_the_rule_on_oct_30_matches_the_live_skills(self):
        s = bt.signal(bajaj_days()[datetime.date(2026, 10, 30)], slip_bps=0)
        self.assertEqual((s["entry_time"], s["entry"], s["stop"], s["target"]), ("9:45", 10402.0, 10350.0, 10506.0))
        self.assertEqual((s["or_high"], s["or_low"]), (10386.0, 10314.0))
        self.assertIn(s["exit_why"].split(" (")[0], ("stop", "target", "flat by close"))

    def test_a_gap_through_the_stop_fills_at_the_open(self):
        bar = lambda o, h, l, c: {"o": o, "h": h, "l": l, "c": c, "v": 1}
        day = [bar(100, 101, 99, 100)] * 3 + [bar(100, 102, 100, 101.5)] + [bar(97, 98, 96, 97)] + [None] * 70
        s = bt.signal(day, slip_bps=0)
        self.assertEqual((s["entry"], s["stop"], s["exit"], s["exit_why"]), (101.5, 100.0, 97.0, "stop (gap)"))
        self.assertLess(s["r"], -1)

    def test_zerodha_intraday_costs(self):
        # buy Rs 10,000: brokerage 3 + txn 0.297 + SEBI 0.01 + GST 18% of 3.307 + stamp 0.30
        self.assertAlmostEqual(bt.order_costs(10000, "buy"), 3 + 0.297 + 0.01 + 0.59526 + 0.3, places=4)
        # sell Rs 1,00,000: brokerage capped at Rs 20, STT 25
        self.assertAlmostEqual(bt.order_costs(100000, "sell"), 20 + 2.97 + 0.1 + 0.18 * 23.07 + 25, places=4)

    def test_cli_offline_writes_trades_with_costs(self):
        with tempfile.TemporaryDirectory() as d:
            shutil.copy(fx("tm", "BAJAJ-AUTO-60d5m.json.gz"), os.path.join(d, "BAJAJ-AUTO.json.gz"))
            out = os.path.join(d, "bt.json")
            code, text, err = run(bt, ["run", "--symbols", "BAJAJ-AUTO", "--offline", d, "--config",
                                       os.path.join(d, "none.json"), "--out", out, "--before", "2026-10-31"])
            self.assertEqual(code, 0, err)
            with open(out, encoding="utf-8") as fh:
                doc = json.load(fh)
        self.assertGreater(doc["summary"]["trades"], 5)
        for t in doc["trades"]:
            self.assertGreater(t["costs"], 0)
            self.assertAlmostEqual(t["net"], t["gross"] - t["costs"], places=1)
        self.assertIn("small sample", text)


def sig(date, entry, exit_, risk, sym="X"):
    return {"date": date, "symbol": sym, "entry": entry, "exit": exit_, "risk": risk, "entry_bar": 5,
            "exit_why": "target" if exit_ > entry else "stop"}


class Goal(unittest.TestCase):
    def test_small_account_caps_the_risk(self):
        g = goal.Goal(3000, 2000, 800)
        self.assertEqual(g.risk, 200)
        self.assertEqual(g.size(3000, 1000, 5), 3)        # the account, not the Rs 200 budget, decides
        self.assertEqual(g.size(3000, 5000, 25), 0)        # one share costs more than the account
        self.assertEqual(goal.Goal(3000, 2000, 800, leverage=5).size(3000, 1000, 5), 15)

    def test_never_risks_more_than_the_loss_left(self):
        g = goal.Goal(3000, 2000, 800)
        self.assertEqual(g.size(2250, 10, 1), 50)          # Rs 50 of loss left, Rs 1 a share

    def test_winners_reach_the_target_losers_the_max_loss(self):
        g = goal.Goal(3000, 2000, 800, leverage=5)
        day = lambda i: (__import__("datetime").date(2026, 1, 1) + __import__("datetime").timedelta(days=i)).isoformat()
        win = [[sig(day(i), 100, 110, 5)] for i in range(200)]
        r = g.run_days(win)
        self.assertEqual(r["outcome"], "target")
        lose = [[sig(day(i), 100, 95, 5)] for i in range(200)]
        r = g.run_days(lose)
        self.assertEqual(r["outcome"], "max loss")
        self.assertLessEqual(r["equity"], 2200)

    def test_cli_on_a_backtest_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "bt.json")
            trades = [dict(sig("2026-10-%02d" % (i + 1), 500, 510 if i % 2 else 495, 5), symbol="S%d" % i)
                      for i in range(20)]
            with open(p, "w", encoding="utf-8") as fh:
                json.dump({"settings": {"all_signals": True, "symbols": ["S"]}, "trades": trades}, fh)
            code, res = run_json(goal, ["backtest", "--capital", "3000", "--target", "2000", "--max-loss", "800",
                                        "--signals", p, "--paths", "500", "--days", "50", "--json"])
        f = res["futures"]["pct"]
        self.assertAlmostEqual(f["target"] + f["max loss"] + f["neither"], 100.0, places=0)
        self.assertEqual(res["replay"]["trades"], 20)

    def test_refuses_a_max_loss_of_the_whole_account(self):
        with self.assertRaises(goal.GoalError):
            goal.Goal(3000, 2000, 3000)


def item(source, title, kind="headline", hours_ago=2, ticker="ABC", important=False, tags=()):
    t = datetime.datetime(2026, 11, 1, 8, 0, tzinfo=UTC) - datetime.timedelta(hours=hours_ago)
    return {"id": title, "source": source, "kind": kind, "ticker": ticker, "title": title, "summary": "",
            "link": "", "time": t, "touches": [ticker], "important": important, "tags": list(tags)}


NOW = datetime.datetime(2026, 11, 1, 8, 0, tzinfo=UTC)


class NewsGate(unittest.TestCase):
    def test_only_trusted_sources_count(self):
        self.assertTrue(news.trusted_source("The Economic Times"))
        self.assertTrue(news.trusted_source("Moneycontrol.com"))
        self.assertFalse(news.trusted_source("scanx.trade"))
        self.assertFalse(news.trusted_source(""))
        v = news.gate({"ABC": "Abc Ltd"}, [item("randomblog.in", "SEBI bans Abc promoters")], [], {}, NOW)
        self.assertEqual(v["ABC"]["verdict"], "CLEAR")
        self.assertEqual(v["ABC"]["untrusted_ignored"], 1)

    def test_a_red_flag_from_a_trusted_source_blocks(self):
        v = news.gate({"ABC": "Abc Ltd"}, [item("Reuters", "SEBI bars Abc promoters from market over fraud")],
                      [], {}, NOW)
        self.assertEqual(v["ABC"]["verdict"], "BLOCK")

    def test_results_tomorrow_blocks(self):
        meetings = {"ABC": [(datetime.date(2026, 11, 2), "To consider and approve the financial results")]}
        self.assertEqual(news.gate({"ABC": "Abc"}, [], [], meetings, NOW)["ABC"]["verdict"], "BLOCK")

    def test_a_big_block_deal_is_caution(self):
        deals = [{"kind": "block", "symbol": "ABC", "client": "FUND", "side": "SELL", "qty": 1000000,
                  "price": 500.0, "value_cr": 50.0}]
        v = news.gate({"ABC": "Abc"}, [], [], {}, NOW, deals=deals)
        self.assertEqual(v["ABC"]["verdict"], "CAUTION")
        self.assertIn("block deal", v["ABC"]["reasons"][0])

    def test_old_items_do_not_count(self):
        v = news.gate({"ABC": "Abc"}, [item("Reuters", "Abc default", hours_ago=72)], [], {}, NOW)
        self.assertEqual(v["ABC"]["verdict"], "CLEAR")

    def test_risk_needs_todays_gate(self):
        order = {"symbol": "ABC", "side": "buy", "qty": "10", "type": "market", "time_in_force": "day",
                 "order_class": "bracket", "stop_loss_stop_price": "99", "take_profit_limit_price": "103",
                 "plan": {"entry": 100, "stop": 99, "target": 103}}
        cfg = {"budget": 100000, "require_news_gate": True, "no_entries_before": None, "no_entries_after": None}
        now = check.parse_now("2026-10-30 10:00")

        def reasons(g):
            r = check.check([order], cfg, None, {"ABC": 100}, None, None, now, None, g)["results"][0]
            return r["verdict"], " ".join(r["reasons"] + r["warnings"])
        self.assertEqual(reasons(None)[0], "BLOCK")
        self.assertIn("no trusted-news check", reasons(None)[1])
        old = {"date": "2026-10-29", "symbols": {"ABC": {"verdict": "CLEAR"}}}
        self.assertEqual(reasons(old)[0], "BLOCK")
        clear = {"date": "2026-10-30", "symbols": {"ABC": {"verdict": "CLEAR", "reasons": []}}}
        self.assertEqual(reasons(clear)[0], "PASS")
        bad = {"date": "2026-10-30", "symbols": {"ABC": {"verdict": "BLOCK", "reasons": ["SEBI order"]}}}
        self.assertIn("SEBI order", reasons(bad)[1])
        careful = {"date": "2026-10-30", "symbols": {"ABC": {"verdict": "CAUTION", "reasons": ["block deal"]}}}
        v, text = reasons(careful)
        self.assertEqual(v, "PASS")
        self.assertIn("news CAUTION", text)


if __name__ == "__main__":
    unittest.main()
