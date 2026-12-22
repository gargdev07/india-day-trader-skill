import unittest
from india_quant.ops.loss_review import review


class LossReviewTests(unittest.TestCase):
    def test_recovery_requires_previous_week_balance(self):
        rows=[dict(date='2025-01-'+d,nav=n,suspended=d=='13') for d,n in
              [('03',100),('06',90),('10',98),('13',80),('14',99),('15',100)]]
        result=review(rows)
        self.assertEqual(result['losing_weeks'],1)
        loss=result['losses'][0]
        self.assertEqual(loss['loss_inr'],-2)
        self.assertEqual(loss['recovered'],'2025-01-15')
        self.assertEqual(loss['sessions_after_week'],3)
        self.assertEqual(loss['suspended_sessions'],1)
        self.assertAlmostEqual(loss['low_pct'],-20)
        self.assertIsNone(review(rows[:-1])['losses'][0]['recovered'])

    def test_calendar_year_boundary_and_flat_path(self):
        rows=[dict(date=d,nav=100) for d in ('2024-12-27','2024-12-31','2025-01-03')]
        self.assertEqual(review(rows)['weeks'],1)
        self.assertEqual(review(rows)['losses'],[])

    def test_invalid_history_is_not_reported(self):
        row=dict(date='2025-01-03',nav=100)
        for path in ([],[row,row],[dict(row,nav=float('nan'))],[dict(row,date='2025-11-03')]):
            with self.assertRaises(ValueError):
                review(path)
