import datetime as dt
import unittest

from india_quant.research.pullback_costs import select, strength, strongest
from india_quant.research.selection_audit import ranks
from india_quant.research.stats import pbo_cscv
from india_quant.research.momentum_comparison import compare_months, summarize, overlap


class SelectionDiagnostics(unittest.TestCase):
    def test_overlap_requires_same_stock_and_day_and_preserves_both_returns(self):
        d=dt.date(2024,1,1)
        a={(d,'X'):(1,.1),(d,'Y'):(2,.1)}
        b={(d,'X'):(3,.2),(dt.date(2025,1,1),'Y'):(4,.1)}
        total,first,last=overlap(a,b)
        self.assertEqual(total['shared_left'],dict(count=1,mean=1,double_fees=.9))
        self.assertEqual(total['shared_right']['mean'],3)
        self.assertEqual(total['right_only']['count'],1)
        self.assertIsNone(first['right_only']['mean'])
        self.assertIsNone(last['shared_left']['mean'])

    def test_paired_months_weighted_equally_and_missing_refused(self):
        a={(dt.date(2021,i,1),'A'):(1.,0.) for i in range(1,7)}
        b={key:(0.,0.) for key in a}
        a[dt.date(2021,1,1),'B']=(1.,0.)
        out=compare_months(a,b)
        self.assertEqual(out['interval'],[1.,1.])
        self.assertEqual(out['shared_signals'],6)
        self.assertEqual(out['wins'],6)
        b.popitem()
        with self.assertRaises(ValueError):
            compare_months(a,b)

    def test_concentration_drops_entire_symbols_and_extra_fee_once(self):
        signals={(dt.date(year,1,1),str(i)):(float(i),.25)
                 for year in (2020,2021) for i in range(1,7)}
        val={'strategy':'example','metrics':{'top5_symbols':list('23456'),
             'walk_forward':{'base_by_year':{'2021':3.5},
             'oos':{'by_year':{'2021':{'avg_r_net':1}},'trades':6,'avg_r_net':1}},
             'info_slippage_20bps':{'avg_r_net':.5}}}
        row=summarize(signals,val)
        self.assertEqual(row['minus_five'],1.)
        self.assertEqual(row['minus_five_double_cost'],.75)
        self.assertEqual(row['minimum'],3.5)

    start = dt.date(2020, 1, 1)
    end = dt.date(2020, 1, 20)

    def grid(self, values):
        return {name:[dict(signal_date=self.start+dt.timedelta(days=2*i),
                           exit_date=self.start+dt.timedelta(days=2*i+1), r_net=r)
                       for i,r in enumerate(series)] for name,series in values.items()}

    def test_rank_reversals_with_no_losses(self):
        trials = self.grid({'A':[1,3]*5,'B':[3,1]*5,'C':[2]*10})
        result = ranks(trials,self.start,self.end)
        self.assertEqual(result['splits'],252)
        self.assertEqual(result['negative'],0)
        self.assertEqual(result['pbo'],1)
        self.assertEqual(result['pbo'],pbo_cscv(trials,self.start,self.end)['pbo'])

    def test_tied_and_stable_winners(self):
        for score,expected in [(1,1),(2,0)]:
            trials = self.grid({'A':[score]*10,'B':[1]*10})
            self.assertEqual(ranks(trials,self.start,self.end)['pbo'],expected)
            self.assertEqual(pbo_cscv(trials,self.start,self.end)['pbo'],expected)

    def test_boundary_crossers_and_empty_folds(self):
        trials = self.grid({'A':[2]*10,'B':[1]*10})
        trials['A'][0]['exit_date'] += dt.timedelta(days=1)
        self.assertEqual(ranks(trials,self.start,self.end,purge=True)['removed'],1)
        with self.assertRaises(ValueError):
            ranks(trials,self.start,self.end,blocks=3)
        with self.assertRaises(ValueError):
            ranks(dict(trials,C=[]),self.start,self.end)

    def test_fee_budget_and_ties(self):
        offers=[('d','C',1,21,100),('d','B',2,20,100),('d','A',3,20,100),
                ('e','Z',4,20,0),('f','Q',5,float('nan'),10)]
        self.assertEqual(select(offers),{3})
        self.assertEqual(select(reversed(offers)),{3})

    def test_momentum_ignores_latest_month(self):
        bars=[{'c':100} for _ in range(127)]
        bars[-22]['c']=110
        bars[-1]['c']=1
        self.assertAlmostEqual(strength(bars),.10)
        self.assertIsNone(strength(bars[1:]))
        self.assertEqual(strongest([('d','X',1,.3),('d','Y',2,.5),('e','Z',3,-1)]),{2})
