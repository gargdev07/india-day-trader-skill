"""Live money: refused outright by the lock; the go-live gate below it is kept for the future."""

import unittest

from _load import load

bt = load("trader-backtest", "backtest")
check = load("trader-risk", "check")
ticket = load("trader-broker", "ticket")

ORDER = {"symbol": "ABC", "side": "buy", "qty": "10", "type": "market", "time_in_force": "day",
         "order_class": "bracket", "stop_loss_stop_price": "99", "take_profit_limit_price": "103",
         "plan": {"entry": 100, "stop": 99, "target": 103, "setup": "orb"}}
NOW = check.parse_now("2026-10-30 10:00")
PASSED = {"date": "2026-10-20", "setup": "orb", "passed": True}


def practice(days):
    return {"orders": [{"date": "2026-09-%02d" % (d + 1), "status": "denied", "paper": True, "symbol": "X",
                        "side": "buy"} for d in range(days)]}


def verdict(cfg, validation=None, state=None, order=ORDER):
    base = {"budget": 100000, "no_entries_before": None, "no_entries_after": None, "max_trades_per_day": 99,
            "max_orders_per_day": 99}
    base.update(cfg)
    r = check.check([order], base, None, {"ABC": 100}, state, None, NOW, None, None, validation)["results"][0]
    return r["verdict"], " ".join(r["reasons"] + r["warnings"])


class LiveLock(unittest.TestCase):
    def test_paper_needs_nothing(self):
        self.assertEqual(verdict({"paper": True})[0], "PASS")

    def test_live_is_refused_even_with_every_gate_passed(self):
        v, why = verdict({"paper": False}, PASSED, practice(30))
        self.assertEqual(v, "BLOCK")
        self.assertIn("LIVE_TRADING_ENABLED = False", why)

    def test_live_exits_are_refused_too(self):
        sell = {"symbol": "ABC", "side": "sell", "qty": "10", "type": "market", "time_in_force": "day"}
        pf = {"cash": 90000, "positions": [{"ticker": "ABC", "shares": 10}]}
        r = check.check([sell], {"budget": 100000, "paper": False}, pf, {"ABC": 100}, None, None, NOW,
                        None, None, None)["results"][0]
        self.assertEqual(r["verdict"], "BLOCK")   # nothing live can exist, so nothing live is sent

    def test_the_broker_refuses_to_render_live_tickets(self):
        import json
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = lambda n: os.path.join(d, n)
            json.dump({"orders": [ORDER]}, open(p("o.json"), "w"))
            json.dump({"paper": False}, open(p("c.json"), "w"))
            with self.assertRaises(ticket.TicketError):
                ticket._load(type("A", (), {"orders": p("o.json"), "config": p("c.json"), "risk": p("r.json"),
                                            "state": p("s.json"), "now": None, "today": None})())


class GoLiveGateLogic(unittest.TestCase):
    """The gate that would apply if the lock were ever lifted (after review). Tested directly."""

    def gate(self, validation, state):
        return check.live_gate(dict(check.DEFAULTS), validation, state, "2026-10-30", "orb")

    def test_no_passed_test(self):
        self.assertIn("no PASSED go-live test", " ".join(self.gate(None, practice(30))))
        self.assertTrue(self.gate(dict(PASSED, passed=False), practice(30)))

    def test_needs_practice(self):
        self.assertIn("5 of 20 dry-run sessions", " ".join(self.gate(PASSED, practice(5))))

    def test_both_passed(self):
        self.assertEqual(self.gate(PASSED, practice(20)), [])

    def test_recent_and_for_this_strategy(self):
        self.assertIn("older than 30 days", " ".join(self.gate(dict(PASSED, date="2026-08-01"), practice(20))))
        self.assertIn("passed for oversold, but this trade is orb",
                      " ".join(self.gate(dict(PASSED, setup="oversold"), practice(20))))


def t(r, date="2026-06-01"):
    return {"r_net": r, "r": r, "entry_date": date}


class Judge(unittest.TestCase):
    def test_passes_only_when_every_check_holds(self):
        good = {"A": {"s": [t(0.3), t(0.2), t(0.25)] * 60, "baseline": [t(0.0)] * 50},
                "B": {"s": [t(0.2), t(0.3), t(0.15)] * 60, "baseline": [t(-0.1)] * 50}}
        ok, checks, _ = bt.judge(good, "s", 300, "2026-01-01")
        self.assertTrue(ok, checks)

    def test_one_weak_group_fails_it(self):
        mixed = {"A": {"s": [t(0.3)] * 200, "baseline": [t(0.0)] * 50},
                 "B": {"s": [t(-0.1)] * 200, "baseline": [t(-0.2)] * 50}}
        ok, checks, _ = bt.judge(mixed, "s", 300, "2026-01-01")
        self.assertFalse(ok)
        self.assertIn(("average R after costs above 0 on B (-0.100)", False), checks)

    def test_a_bad_last_year_fails_it(self):
        g = {"A": {"s": [t(0.4, "2024-01-01")] * 200 + [t(-0.2, "2026-06-01")] * 100, "baseline": [t(0.0)]},
             "B": {"s": [t(0.4, "2024-01-01")] * 200 + [t(-0.2, "2026-06-01")] * 100, "baseline": [t(0.0)]}}
        ok, checks, _ = bt.judge(g, "s", 300, "2025-11-01")
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
