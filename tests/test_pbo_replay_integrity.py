import datetime as dt
import unittest

from india_quant import calendar as cal
from india_quant.research import pbo_portfolio as P, portfolio


class ReplayIntegrityTests(unittest.TestCase):
    def test_replay_validation_requires_matching_data_and_current_version(self):
        from india_quant.ops.release_view import replay_validation
        account = dict(strategy='sample',record='E00001')
        dev = dict(id='E00001',strategy='sample',data={'revision':1})
        check = dict(name='PBO (CSCV)',value=.48,rule='<= 0.3')
        validation = dict(dev,id='E00002',checks=[check],verdict='FAIL')
        stage = dict(id='E00002',current_engine_definition_protocol=True)
        rows = [dict(key='sample',stages={'validation':stage})]
        replay_validation([account],rows,[dev,validation])
        self.assertEqual(account['validation'],'FAIL')
        self.assertEqual(account['validation_pbo'],.48)
        replay_validation([account],rows,[dev,dict(validation,data={'revision':2})])
        self.assertEqual(account['validation'],'Unverified')
        self.assertNotIn('validation_pbo',account)
        stage['current_engine_definition_protocol'] = False
        replay_validation([account],rows,[dev,validation])
        self.assertEqual(account['validation'],'Unverified')

    def test_display_rejects_inconsistent_or_broken_newer_replay(self):
        import hashlib
        import json
        import tempfile
        from pathlib import Path
        from india_quant.ops.release_view import replay_rows
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'processed/cash_exit_series_adjusted.parquet'
            source.parent.mkdir()
            source.write_bytes(b'fixture')
            refs = {str(i):dict(record=str(i), trades_sha256='a'*64) for i in range(5)}
            ctx = dict(candidates=refs,window=['2020-07-01','2025-10-31'])
            metrics = dict(start='2020-06-30',end=ctx['window'][1],final=101000,
                           cagr_pct=.2,max_drawdown_pct=3,total_return_pct=1)
            rows = {k:dict(v,account=metrics,control=metrics,control_audit=dict(final=101000),
                           offered=1,trades=1,closed=1,open=0,refused=0,costs=2,control_costs=1,
                           excess_return_pct=0) for k,v in refs.items()}
            rows['0']=dict(refs['0'],withheld=True,missing=[dict(symbol='AAA',date='2021-01-01')])
            report=dict(ctx,candidates=rows,capital=100000)
            original=root/'pbo_replay_20261222.json'
            original.write_text(json.dumps(report))
            def digest(path):
                return hashlib.sha256(path.read_bytes()).hexdigest()
            (root/'pbo_exit_coverage.json').write_text(json.dumps(dict(
                replay_sha256=digest(original),source_sha256=digest(source),matched={'0':1})))
            self.assertEqual(replay_rows(root,root,ctx)[0]['located'],1)
            source.write_bytes(b'changed')
            self.assertIsNone(replay_rows(root,root,ctx)[0]['located'])
            newer=root/'pbo_replay_exit_series_20261222.json'
            newer.write_text('{')
            with self.assertRaises(ValueError):
                replay_rows(root,root,ctx)
            for field,value in [('costs',-1),('refused',1),('excess_return_pct',3),('record','other')]:
                altered=dict(rows)
                altered['1']=dict(rows['1'],**{field:value})
                newer.write_text(json.dumps(dict(report,candidates=altered)))
                with self.assertRaises(ValueError):
                    replay_rows(root,root,ctx)

    def test_exit_marks_only_fill_clean_non_entry_gaps(self):
        days=[dt.date(2025,1,i) for i in range(6,10)]
        closes={'AAA':([days[1]],[110.])}
        factors={('AAA',days[1]):1.}
        rows=[dict(symbol='AAA',date=d,close=100.,adj_factor=1.,series='BE',suspect_jump=d==days[3]) for d in days]
        added=P.add_exit_marks(closes,factors,[dict(symbol='AAA',entry_date=days[0])],rows)
        self.assertEqual(added,{('AAA',days[2])})
        self.assertEqual(closes['AAA'],(days[1:3],[110.,100.]))
        self.assertNotIn(('AAA',days[0]),factors)

    def test_off_calendar_endpoint_and_missing_mark_are_not_silent(self):
        a=dt.date(2025,1,2); b=dt.date(2025,1,3); c=dt.date(2025,1,6)
        trade={'symbol':'AAA','entry_date':a,'exit_date':c}
        errors=P.coverage_errors([trade],{'AAA':([a,c],[100,102])},[a,b])
        self.assertIn({'symbol':'AAA','date':str(b),'reason':'missing or invalid holding-session mark'},errors)
        self.assertIn({'symbol':'AAA','date':str(c),'reason':'off-calendar trade endpoint'},errors)

    def test_simulation_and_final_account_reconcile(self):
        a=dt.date(2025,1,2); b=dt.date(2025,1,3); c=dt.date(2025,1,6)
        days=[a,b,c]; trade=dict(n=0,symbol='AAA',entry_date=a,exit_date=c,entry=50.,stop=45.,exit=55.,risk=5.,exit_why='rule')
        closes={'AAA':(days,[50.,52.5,55.])}
        self.assertEqual(P.coverage_errors([trade],closes,days),[])
        r=portfolio.simulate([P.convert(trade,.5)],closes,days,portfolio.protocol_limits(),100000)
        P.reconcile_replay(r,1,days)
        self.assertEqual(r['fills'][0]['shares'],100)
        with self.assertRaises(ValueError):P.reconcile_replay(r,2,days)
        with self.assertRaises(ValueError):P.reconcile_replay(dict(r,cash_end=0),1,days)

    def test_2027_cash_holiday_and_unknown_special_hours(self):
        self.assertTrue(cal.primary_session(dt.date(2027,1,4)))
        self.assertFalse(cal.primary_session(dt.date(2027,1,26)))
        self.assertFalse(cal.primary_session(dt.date(2027,3,10)))
        self.assertFalse(cal.is_trading_day(dt.date(2027,10,29)))
        special=cal.session(dt.date(2027,10,29))
        self.assertIsNone(special.open)
        self.assertIsNone(special.close)
        self.assertIsNone(cal.primary_session(dt.date(2028,1,4)))

    def test_cash_only_circular_does_not_settle_absent_fo_report(self):
        from india_quant.live.daily import joint_reference_session
        self.assertIsNone(joint_reference_session(dt.date(2027,1,26)))
        self.assertTrue(joint_reference_session(dt.date(2027,1,4)))
        self.assertFalse(joint_reference_session(dt.date(2026,12,25)))
