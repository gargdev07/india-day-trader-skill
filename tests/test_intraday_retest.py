import datetime as dt
import unittest

from india_quant.research.intraday_retest import retest_rule


class RetestRule(unittest.TestCase):
    def setUp(self):
        self.start=dt.datetime(2026,8,20,9,15)

    def candle(self,k,o,h,l,c):
        return {'start':self.start+dt.timedelta(minutes=5*k),'o':o,'h':h,'l':l,'c':c,'v':10000,'quality':[]}

    def test_first_breakout_not_entry_then_retest(self):
        opening=[self.candle(k,1000,1010,980,1005) for k in range(6)]
        breakout=self.candle(6,1011,1013,1011,1012)
        retest=self.candle(7,1011,1015,1009,1014)
        self.assertIsNone(retest_rule(breakout,opening,{}))
        result=retest_rule(retest,opening+[breakout],{})
        self.assertIsNotNone(result)
        self.assertEqual(result['stop'],995)
        self.assertEqual(result['target'],1052)
        self.assertIsNone(retest_rule(self.candle(8,1011,1015,1009,1014),opening+[breakout,retest],{}))
        self.assertIsNone(retest_rule(retest,opening[:2]+opening[3:]+[breakout],{}))

    def test_tight_range_fails_cost_budget(self):
        opening=[self.candle(k,1000,1000.1,999.9,1000) for k in range(6)]
        breakout=self.candle(6,1000.2,1000.3,1000.11,1000.2)
        retest=self.candle(7,1000.2,1000.4,1000.09,1000.3)
        self.assertIsNone(retest_rule(retest,opening+[breakout],{}))
