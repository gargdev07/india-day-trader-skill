"""The go-live gate: live money only after a passed test and dry-run practice."""

import unittest

from _load import load

bt = load("trader-backtest", "backtest")
check = load("trader-risk", "check")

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


class GoLive(unittest.TestCase):
    def test_paper_needs_nothing(self):
        self.assertEqual(verdict({"paper": True})[0], "PASS")

    def test_live_without_a_passed_test_is_blocked(self):
        v, why = verdict({"paper": False}, None, practice(30))
        self.assertEqual(v, "BLOCK")
        self.assertIn("no PASSED go-live test", why)
        v, why = verdict({"paper": False}, dict(PASSED, passed=False), practice(30))
        self.assertEqual(v, "BLOCK")

    def test_live_needs_practice(self):
        v, why = verdict({"paper": False}, PASSED, practice(5))
        self.assertEqual(v, "BLOCK")
        self.assertIn("5 of 20 dry-run sessions", why)

    def test_live_with_both_passes(self):
        self.assertEqual(verdict({"paper": False}, PASSED, practice(20))[0], "PASS")

    def test_the_test_must_be_recent_and_for_this_strategy(self):
        v, why = verdict({"paper": False}, dict(PASSED, date="2026-08-01"), practice(20))
        self.assertIn("older than 30 days", why)
        v, why = verdict({"paper": False}, dict(PASSED, setup="oversold"), practice(20))
        self.assertIn("passed for oversold, but this trade is orb", why)

    def test_an_exit_is_never_blocked_by_the_gate(self):
        sell = {"symbol": "ABC", "side": "sell", "qty": "10", "type": "market", "time_in_force": "day"}
        pf = {"cash": 90000, "positions": [{"ticker": "ABC", "shares": 10}]}
        r = check.check([sell], {"budget": 100000, "paper": False}, pf, {"ABC": 100}, None, None, NOW,
                        None, None, None)["results"][0]
        self.assertEqual(r["verdict"], "PASS")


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
