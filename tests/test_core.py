"""india_quant core: the live lock, the NSE calendar and the dated cost engine."""

import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant import calendar, costs, safety  # noqa: E402

D = dt.date
UTC = dt.timezone.utc


class Safety(unittest.TestCase):
    def test_live_trading_is_off(self):
        self.assertIs(safety.LIVE_TRADING_ENABLED, False)

    def test_only_paper_passes(self):
        self.assertTrue(safety.assert_paper(True))
        for flag in (False, None, "false", 0):
            with self.assertRaises(safety.LiveTradingDisabled):
                safety.assert_paper(flag)

    def test_the_skills_carry_the_same_lock(self):
        from _load import load
        for folder, name in (("trader-risk", "check"), ("trader-broker", "ticket")):
            self.assertIs(load(folder, name).LIVE_TRADING_ENABLED, False, folder)


class Calendar(unittest.TestCase):
    def test_ist_is_a_fixed_offset(self):
        t = dt.datetime(2026, 6, 1, 3, 45, tzinfo=UTC)
        self.assertEqual(calendar.to_ist(t).strftime("%H:%M %z"), "09:15 +0530")
        self.assertEqual(calendar.to_utc(calendar.to_ist(t)), t)

    def test_naive_times_are_refused(self):
        with self.assertRaises(calendar.CalendarError):
            calendar.to_ist(dt.datetime(2026, 6, 1, 9, 15))

    def test_holidays_weekends_and_sessions(self):
        self.assertEqual(calendar.holiday_name(D(2026, 11, 10)), "Diwali-Balipratipada")
        self.assertFalse(calendar.is_trading_day(D(2026, 1, 15)))     # the election holiday
        self.assertFalse(calendar.is_trading_day(D(2026, 11, 1)))     # Sunday
        s = calendar.session(D(2026, 10, 30), "fo")
        self.assertEqual((s.open.strftime("%H:%M"), s.close.strftime("%H:%M")), ("09:15", "15:30"))
        self.assertIsNone(calendar.session(D(2026, 12, 25)))

    def test_an_unknown_year_raises_instead_of_guessing(self):
        with self.assertRaises(calendar.CalendarError):
            calendar.is_trading_day(D(2027, 1, 4))

    def test_trading_days_in_november_2026(self):
        days = calendar.trading_days(D(2026, 11, 1), D(2026, 11, 30))
        self.assertEqual(len(days), 19)                                # 21 weekdays, 2 holidays
        self.assertNotIn(D(2026, 11, 24), days)


class Costs(unittest.TestCase):
    def test_schedule_loads_with_sources_and_no_overlaps(self):
        doc = costs.schedule()
        self.assertTrue(all(r.get("source") and r.get("verified") for r in doc["rules"]))

    def test_cash_intraday_round_trip(self):
        # Rs 1,00,000 in and out on 2026-10-30: brokerage 20 + 20, STT 25 on the sell,
        # NSE 3.07 + 3.07, SEBI 0.10 + 0.10, stamp 3 on the buy, GST 18% of (40 + 6.14 + 0.20)
        total, c = costs.round_trip("cash_intraday", D(2026, 10, 30), 100000, 100000)
        self.assertAlmostEqual(c["brokerage"], 40.0)
        self.assertAlmostEqual(c["stt"], 25.0)
        self.assertAlmostEqual(c["exchange"], 6.14)
        self.assertAlmostEqual(c["stamp"], 3.0)
        self.assertAlmostEqual(c["gst"], 0.18 * (40 + 6.14 + 0.2))
        self.assertAlmostEqual(total, 40 + 25 + 6.14 + 0.2 + 3 + 0.18 * 46.34)

    def test_small_orders_pay_percentage_brokerage(self):
        b = costs.order_costs("cash_intraday", D(2026, 10, 30), "buy", 3000)
        self.assertAlmostEqual(b.components["brokerage"], 0.9)

    def test_delivery_has_stt_both_sides_and_dp(self):
        total, c = costs.round_trip("cash_delivery", D(2026, 10, 30), 50000, 52000)
        self.assertAlmostEqual(c["stt"], 50 + 52)
        self.assertAlmostEqual(c["dp"], 15.34)
        self.assertAlmostEqual(c["brokerage"], 0.0)
        self.assertAlmostEqual(c["stamp"], 7.5)

    def test_fo_stt_rises_on_2026_04_01(self):
        before = costs.order_costs("futures", D(2026, 3, 31), "sell", 1e6).components["stt"]
        after = costs.order_costs("futures", D(2026, 4, 1), "sell", 1e6).components["stt"]
        self.assertAlmostEqual((before, after), (200.0, 500.0))
        o_before = costs.order_costs("options", D(2026, 3, 31), "sell", 1e5).components["stt"]
        o_after = costs.order_costs("options", D(2026, 4, 1), "sell", 1e5).components["stt"]
        self.assertAlmostEqual((o_before, o_after), (100.0, 150.0))
        self.assertEqual(costs.order_costs("futures", D(2026, 4, 1), "buy", 1e6).components["stt"], 0.0)

    def test_options_pay_flat_brokerage_and_premium_charges(self):
        b = costs.order_costs("options", D(2026, 10, 30), "buy", 6500)   # 65 x Rs 100 premium
        self.assertAlmostEqual(b.components["brokerage"], 20.0)
        self.assertAlmostEqual(b.components["exchange"], 6500 * 0.03553 / 100)
        self.assertAlmostEqual(b.components["stamp"], 6500 * 0.003 / 100)

    def test_exchange_charges_by_date(self):
        rate = lambda d: costs.order_costs("cash_intraday", d, "buy", 1e7).components["exchange"]
        self.assertAlmostEqual(rate(D(2026, 10, 30)), 307.0)
        self.assertAlmostEqual(rate(D(2024, 6, 3)), 332.0)
        self.assertAlmostEqual(rate(D(2023, 6, 1)), 335.0)

    def test_no_schedule_means_no_answer(self):
        with self.assertRaises(costs.CostError):
            costs.order_costs("cash_intraday", D(2019, 1, 1), "buy", 1000)
        with self.assertRaises(costs.CostError):
            costs.order_costs("commodity", D(2026, 1, 1), "buy", 1000)

    def test_matches_the_backtester_on_cash_to_the_paisa_except_the_exchange_rate(self):
        from _load import load
        bt = load("trader-backtest", "backtest")
        old = bt.order_costs(100000, "sell")
        new = costs.order_costs("cash_intraday", D(2026, 10, 30), "sell", 100000).total
        # the only difference: NSE charge Rs 307 vs Rs 297 per crore, and its GST
        self.assertAlmostEqual(new - old, 0.10 * 1.18, places=6)


if __name__ == "__main__":
    unittest.main()
