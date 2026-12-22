import datetime as dt
import unittest
from india_quant.research.market_context import market_window, portfolio_windows, validation_diagnosis

D=dt.date.fromisoformat


class MarketContextTests(unittest.TestCase):
    def test_selected_summary_uses_signal_year(self):
        yearly={'2024':{'avg_r_net':.15,'trades':8}}
        r={'id':'1','kind':'validation','strategy':'x','metrics':{'walk_forward':{'oos':{'by_year':yearly}}}}
        evidence=[{'key':'x','status':'REJECTED','stages':{}}]
        row=validation_diagnosis([r],evidence)['strategies'][0]
        self.assertEqual(row['selected_oos_signal_year'],yearly)
        self.assertNotIn('selected_oos_exit_year',row)

    def test_only_past_anchor_and_in_window_prices(self):
        p={D('2025-12-31'):100,D('2026-01-02'):90,D('2026-01-05'):102,D('2026-01-06'):999}
        x=market_window(p,D('2026-01-01'),D('2026-01-05'))
        self.assertEqual(x['return_pct'],2.0); self.assertEqual(x['drawdown_pct'],-10.0)
        self.assertEqual(x['observations'],2); self.assertEqual(x['last'],'2026-01-05')

    def test_compare_same_window_with_lagged_not_future_exposure(self):
        p={D('2025-12-31'):100,D('2026-01-02'):102}
        path=[{'date':'2025-12-31','nav':100,'stock_value':50},{'date':'2026-01-02','nav':102.45,'stock_value':100}]
        x=portfolio_windows(path,p,[('Q1',D('2026-01-01'),D('2026-01-02'))])[0]
        self.assertEqual(x['excess_index_pp'],.45); self.assertEqual(x['lagged_exposure_gross_pct'],1)
        self.assertEqual(x['excess_exposure_gross_pp'],1.45)

    def test_missing_index_date_prevents_exposure_proxy(self):
        p={D('2025-12-31'):100,D('2026-01-05'):102}
        path=[{'date':d,'nav':n,'stock_value':50} for d,n in [('2025-12-31',100),('2026-01-02',101),('2026-01-05',102)]]
        x=portfolio_windows(path,p,[('Q1',D('2026-01-01'),D('2026-01-05'))])[0]
        self.assertIsNone(x['lagged_exposure_gross_pct']); self.assertEqual(x['missing_index_dates'],['2026-01-02'])

    def test_no_anchor_no_claim(self):
        self.assertFalse(market_window({D('2026-01-02'):100},D('2026-01-01'),D('2026-01-05'))['available'])

    def test_failure_audit_deduplicates_and_does_not_count_stale(self):
        r=lambda id,name: {'id':id,'kind':'validation','strategy':'x@1','checks':[{'name':name,'pass':False}]}
        evidence=[{'key':'x@1','status':'REJECTED','stages':{'validation':{'id':'2','current_engine_definition_protocol':True}}}]
        x=validation_diagnosis([r('1','old'),r('2','PBO')],evidence)
        self.assertEqual(x['current_rejected_validation_failures'],{'PBO':1}); self.assertEqual(x['sole_validation_failures'],{'PBO':1})
        evidence[0]['stages']['validation']['current_engine_definition_protocol']=False
        self.assertEqual(validation_diagnosis([r('2','PBO')],evidence)['current_rejected_validation_failures'],{})
