import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest

from india_quant import calendar as cal
from india_quant.ops.pbo_observation import session_coverage, monthly_progress
from india_quant.engine import warmup
from india_quant.research.pbo_trade_context import compare


class PBOObservationTests(unittest.TestCase):
    def test_monthly_cadence_and_gap_boundary(self):
        start = dt.date(2026,12,22)
        now = dt.datetime(2026,12,23,1,tzinfo=cal.ist())
        source = dt.date(2026,12,17)
        coverage = session_coverage(start,now,[],source)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            report = dict(session=str(source),freshness=dict(fresh=True,index_current=True,
                          cash=str(source),index_last=str(source),forward_sessions=33))
            for name in ('latest',str(source)):
                (path/(name+'.json')).write_text(json.dumps(report))
            progress = monthly_progress(path,start,coverage)
            self.assertEqual(progress['next_scheduled'],'2027-01-01')
            self.assertEqual(progress['missing_rebalances'],[])
            for row in progress['rows']:
                self.assertEqual(row['status'],'No rebalance due yet')
                self.assertEqual(row['remaining'],271)
                n=row['minimum']
                bars=[{'d':source}]+[{'d':start+dt.timedelta(days=i)} for i in range(n)]
                self.assertTrue(warmup.gap_in_lookback(bars,n-1,n-1,start))
                self.assertFalse(warmup.gap_in_lookback(bars,n,n-1,start))
            (path/'latest.json').write_text('{}')
            self.assertIsNone(monthly_progress(path,start,coverage)['rows'][0]['remaining'])

    def test_marker_alone_does_not_count_as_monthly_evaluation(self):
        day=dt.date(2027,1,1)
        now=dt.datetime(2027,1,1,23,tzinfo=cal.ist())
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            def state(observed):
                c=session_coverage(day,now,observed,day)
                return monthly_progress(path,day,c)['rows'][0]['status']
            self.assertEqual(state([]),'Missing monthly session')
            self.assertEqual(state([str(day)]),'Unverified monthly report')
            r=dict(session=str(day),freshness=dict(fresh=True,index_current=True,cash=str(day),index_last=str(day)),
                   strategies={'lowvol_momentum':dict(evaluated=200)})
            (path/f'{day}.json').write_text(json.dumps(r))
            self.assertEqual(state([str(day)]),'Evaluated')
            r['freshness']['cash']='2027-01-02'
            (path/f'{day}.json').write_text(json.dumps(r))
            self.assertEqual(state([str(day)]),'Unverified monthly report')

    def test_today_counts_only_after_final_close(self):
        day = dt.date(2026, 12, 22)
        before = dt.datetime(2026, 12, 22, 12, tzinfo=cal.ist())
        after = before.replace(hour=23)
        self.assertIsNone(session_coverage(day, before, [], None)['coverage_pct'])
        r = session_coverage(day, after, [], dt.date(2026, 12, 17))
        self.assertEqual(r['expected_sessions'], ['2026-12-22'])
        self.assertEqual(r['missing_sessions'], ['2026-12-22'])
        self.assertEqual(r['missing_reference_sessions'], ['2026-12-22'])
        self.assertEqual(r['coverage_pct'], 0)
        r = session_coverage(day, after, ['2026-12-22', '2026-12-21'], day)
        self.assertEqual(r['coverage_pct'], 100)
        self.assertEqual(r['unexpected_markers'], ['2026-12-21'])

    def test_matched_and_missing_are_separate(self):
        row = dict(entry_date='2025-01-01', exit_date='2025-01-02',
                   signal_date='2024-12-31', entry='100', shares='10', net='25')
        index = {dt.date(2025, 1, 1): {'open': 100}, dt.date(2025, 1, 2): {'close': 102}}
        r = compare([row, dict(row, exit_date='2025-01-03')], index)
        self.assertEqual(r['matched_trades'], 1)
        self.assertEqual(r['unmatched_trades'], 1)
        self.assertAlmostEqual(r['mean_net_trade_return_pct'], 2.5)
        self.assertAlmostEqual(r['mean_index_gross_return_pct'], 2)
        self.assertAlmostEqual(r['mean_excess_pp'], 0.5)
        self.assertIn('2024', r['by_signal_year'])
        self.assertIsNone(compare([row], {})['mean_excess_pp'])
