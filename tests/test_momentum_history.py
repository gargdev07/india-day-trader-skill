import datetime as dt
import unittest

from india_quant.research.momentum_history import (
    KEYS, assess_forward, compare, first_monthly_check, minimum_history, snapshot)
from india_quant.strategy import registry


class MomentumHistoryTests(unittest.TestCase):
    def test_inclusive_lags_and_future_bar_exclusion(self):
        start=dt.date(2023,1,1)
        bars=[dict(d=start+dt.timedelta(days=i),h=i+3,l=i+1,c=i+2) for i in range(308)]
        day=bars[-1]['d']
        history={'A':([b['d'] for b in bars],bars)}
        for key in KEYS:
            s=registry.REGISTRY[key]()
            self.assertEqual(minimum_history(s),254)
            self.assertEqual(snapshot(s,day,{'A':bars},253),([],[]))
            original=compare(s,{day:{'A'}},history)
            self.assertEqual(original['picks'],1)
            self.assertEqual(original['mismatch_dates'],[])
            self.assertEqual(original['one_bar_short_changes'],1)
            history['A'][0].append(day+dt.timedelta(days=1))
            bars.append(dict(d=history['A'][0][-1],h=1,l=0,c=0))
            self.assertEqual(compare(s,{day:{'A'}},history),original)
            bars.pop()
            history['A'][0].pop()

    def test_skip_does_not_count_as_agreement(self):
        d=dt.date(2024,1,1)
        result=compare(registry.REGISTRY[KEYS[0]](),{d:{'A'}},{'A':([d],[dict(d=d)])})
        self.assertEqual(result['months'],0)
        self.assertEqual(result['skipped'],[[str(d),'A']])

    def test_distinct_observed_dates_and_missing_index(self):
        a,b=dt.date(2026,12,21),dt.date(2026,12,22)
        rows=[('A',a),('A',b),('B',b)]
        result=assess_forward(a,b,rows,[a],254,304)
        self.assertEqual(result['index_missing'],[str(b)])
        self.assertEqual(result['complete_equities'],1)
        self.assertEqual(result['remaining'],252)
        self.assertFalse(result['promotion_allowed'])
        for cash,index in [(rows+[rows[0]],[a]),(rows,[a,a]),([('A',a-dt.timedelta(days=1))],[a])]:
            with self.assertRaises(ValueError):
                assess_forward(a,b,cash,index,254,304)

    def test_next_month_requires_calendar_confirmation(self):
        self.assertEqual(first_monthly_check(dt.date(2026,12,31),1),'2027-01-01')
        self.assertEqual(first_monthly_check(dt.date(2027,1,1),0),'2027-02-01')
        self.assertIsNone(first_monthly_check(dt.date(2027,12,31),1))
