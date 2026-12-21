import json
import tempfile
import unittest
from pathlib import Path
from india_quant.ops.release_view import intraday_candidate_reports


class Shelf(unittest.TestCase):
    def test_missing_reports_are_not_zero_or_approved(self):
        with tempfile.TemporaryDirectory() as d:
            rows=intraday_candidate_reports(Path(d))
            self.assertEqual(len(rows),4)
            self.assertTrue(all(not r['approved'] and not r['scenarios'] for r in rows))
            self.assertEqual(rows[-1]['status'],'RESULT NOT AVAILABLE')

    def test_partial_report_preserves_unresolved_and_does_not_promote(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'intraday_cost_aware_retest_yahoo_2026-12-21.json'
            g={'trades':3,'unresolved':1,'avg_gross_r':.5,'avg_net_r':.3,'avg_fee_r':.2}
            p.write_text(json.dumps({'scenarios':{'base':{'cost_aware_retest':g}}}),encoding='utf-8')
            r=intraday_candidate_reports(Path(d))[0]
            self.assertEqual(r['status'],'PARTIAL EVIDENCE')
            self.assertFalse(r['approved']); self.assertEqual(r['scenarios']['base']['unresolved'],1)
            self.assertAlmostEqual(r['scenarios']['base']['net_r'],.3)
            self.assertIn('Unresolved trades',r['blockers'])

    def test_actual_reports_are_separate_from_registry(self):
        from india_quant.strategy import registry
        from india_quant.ops.release_view import REPO
        rows=intraday_candidate_reports(REPO/'research'/'reports')
        for r in rows:
            self.assertNotIn(r['id']+'@1',registry.keys())
            self.assertFalse(r['approved'])
