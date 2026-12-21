import datetime as dt
import unittest

from india_quant.research.intraday_redesigns import failed_breakdown,vwap_trend_pullback


class RedesignRules(unittest.TestCase):
    def bar(self,k,o,h,l,c):
        return {'start':dt.datetime(2026,8,20,9,15)+dt.timedelta(minutes=5*k),'o':o,'h':h,'l':l,'c':c,'v':10000,'quality':[]}

    def test_failed_breakdown_requires_reclaim_and_observed_history(self):
        opening=[self.bar(k,1000,1100,980,1000) for k in range(6)]
        sweep=self.bar(6,981,982,950,975); reclaim=self.bar(7,976,985,975,983)
        self.assertIsNone(failed_breakdown(sweep,opening,{}))
        result=failed_breakdown(reclaim,opening+[sweep],{})
        self.assertIsNotNone(result)
        self.assertEqual(result['target'],1040)
        self.assertIsNone(failed_breakdown(reclaim,opening[1:]+[sweep],{}))

    def test_vwap_requires_confirmed_reclaim_and_volume(self):
        opening=[self.bar(k,1000,1002,998,1000) for k in range(8)]
        rising=[self.bar(8,1008,1010,1007,1009),self.bar(9,1009,1013,1008,1012),self.bar(10,1012,1015,1011,1014)]
        pullback=self.bar(11,1011,1012,980,990); reclaim=self.bar(12,1005,1016,1003,1015)
        self.assertIsNone(vwap_trend_pullback(pullback,opening+rising,{}))
        self.assertIsNotNone(vwap_trend_pullback(reclaim,opening+rising+[pullback],{}))
        bad=[dict(b) for b in opening]; bad[5]['v']=None
        self.assertIsNone(vwap_trend_pullback(reclaim,bad+rising+[pullback],{}))
