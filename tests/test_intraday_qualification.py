import datetime as dt
import unittest
from india_quant.research.intraday_qualification import evaluate


class Qualification(unittest.TestCase):
    def test_no_data_cannot_pass(self):
        r=evaluate([],[],{},coverage_ok=False,window_complete=False)
        self.assertFalse(r['historical_pass']); self.assertIsNone(r['avg_net_r'])

    def test_positive_fixture_only_passes_when_all_gates_satisfied(self):
        dates=[dt.date(2027,1,1)+dt.timedelta(days=i) for i in range(60)]
        trades=[{'date':d,'symbol':s,'net_r':.3} for d in dates for s in 'ABCD']
        regimes={d:('up' if i%2 else 'down') for i,d in enumerate(dates)}
        good=evaluate(trades,[],regimes,coverage_ok=True,window_complete=True)
        self.assertTrue(good['historical_pass'])
        self.assertFalse(evaluate(trades,[],regimes,coverage_ok=True,window_complete=False)['historical_pass'])
        self.assertFalse(evaluate(trades,[{'unresolved':True}],regimes,coverage_ok=True,window_complete=True)['historical_pass'])
        self.assertFalse(evaluate(trades,[],regimes,coverage_ok=False,window_complete=True)['historical_pass'])

    def test_one_month_one_symbol_not_enough(self):
        d=dt.date(2027,1,1); rows=[{'date':d,'symbol':'A','net_r':1}]*250
        r=evaluate(rows,[],{d:'up'},coverage_ok=True,window_complete=True)
        self.assertFalse(r['historical_pass']); self.assertFalse(r['checks']['not_single_symbol']); self.assertFalse(r['checks']['not_single_month'])
