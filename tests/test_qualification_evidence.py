import datetime as dt
import hashlib
import json
import unittest

from india_quant.ops import REPO, qualification as q, release_view


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.day = dt.date(2026,12,21)
        self.root = REPO/'research'/'reports'
        self.lock = (REPO/q.LOCK).read_bytes()
        self.report = json.loads((self.root/f'intraday_qualification_execution_window_prospective_{self.day}.json').read_text())

    def test_existing_empty_report_is_not_coverage(self):
        self.assertFalse(q.validate_evidence(self.report,self.day,self.lock))
        rows = release_view.intraday_candidate_reports(self.root)
        self.assertEqual(len([r for r in rows if r['id'] in q.CANDIDATES]),3)
        self.assertTrue(all(not r['approved'] for r in rows))

    def test_invalid_identity_and_premature_promotion(self):
        for change in [dict(execution_slots=75),dict(window_complete=True),dict(approved=True),
                       dict(candidates={}),dict(lock_sha256='changed'),dict(regime_dates=1)]:
            with self.subTest(change=change),self.assertRaises(ValueError):
                q.validate_evidence(dict(self.report,**change),self.day,self.lock)

    def test_stress_cannot_claim_a_pass(self):
        self.report['candidates']['cost_aware_retest']['stress']['historical_pass']=True
        with self.assertRaises(ValueError):
            q.validate_evidence(self.report,self.day,self.lock)

    def test_full_coverage_does_not_imply_profitability(self):
        self.report.update(end=str(q.START),expected_sessions=1,regime_dates=1,
                           coverage={s:dict(expected=1,usable=1,unavailable=0) for s in q.SYMBOLS})
        for row in self.report['candidates'].values():
            row['status']='INSUFFICIENT / FAILED QUALIFICATION'
            for label in ('base','stress'):
                row[label]['checks']['coverage_complete']=True
        self.report['lock_sha256']=hashlib.sha256(self.lock).hexdigest()
        self.assertTrue(q.validate_evidence(self.report,q.START+dt.timedelta(days=1),self.lock))
        self.assertFalse(self.report['approved'])
        self.report['coverage']['LT']['usable']=0
        with self.assertRaises(ValueError):
            q.validate_evidence(self.report,q.START+dt.timedelta(days=1),self.lock)
