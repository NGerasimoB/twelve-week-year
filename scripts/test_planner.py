"""Synthetic cases only; no personal plans or user data."""
import unittest
from datetime import date
from planner import calendar, score, review


def case(statuses, planned=None):
    rows=[dict(id=str(n),status=v) for n,v in enumerate(statuses)]
    count=len(rows) if planned is None else planned
    start='2026-12-05'
    return dict(plan=dict(start=start,tactics=[dict(id=str(i),weeks=[1],key=i==0,minutes=30) for i in range(count)]),
        report=dict(start=start,week=1,items=rows),on='2026-12-12',week=1)


class PlannerTests(unittest.TestCase):
    def test_book_example(self):
        r=case(['done']*3+['not_done'])
        self.assertEqual(score(r)['percent'],75)
        r['report']['items'].pop()
        self.assertIsNone(score(r)['percent'])
        self.assertEqual(score(r)['missing'],['3'])
        self.assertEqual(score(r)['planned_tactics'],4)

    def test_empty(self):
        self.assertEqual(score(case([]))['state'],'no_plan')
        self.assertIsNone(score(case([]))['percent'])
        for val in (None,[],[{'id':'one','status':'done'}],{}):
            with self.assertRaises(ValueError):score(val)

    def test_partial(self):
        for status in ('unknown','partial'):
            r=score(case([status,'done']))
            self.assertEqual(r['key_unresolved'],['0'])
            self.assertIsNone(r['percent'])
        self.assertEqual(score(case(['done','not_done','not_done']))['percent'],33.33)
        self.assertEqual(score(case(['not_done']))['percent'],0)
        self.assertEqual(score(case(['done']))['percent'],100)

    def test_integrity(self):
        for field,value in [('id',' 1 '),('id','no'),('week',2),('start','other'),('status','maybe')]:
            r=case(['done','done'])
            r['report']['items'][0][field]=value
            with self.assertRaises(ValueError):score(r)
        for key,value in [('start','2026-12-04'),('week',2),('week',13)]:
            r=case(['done'])
            r['report'][key]=value
            with self.assertRaises(ValueError):score(r)
        for weeks in [[0],[1,1],[13],[True],[]]:
            r=case(['done'])
            r['plan']['tactics'][0]['weeks']=weeks
            with self.assertRaises(ValueError):score(r)

    def test_key_without_weights(self):
        r=case(['not_done']+['done']*9)
        self.assertEqual(score(r)['percent'],90)
        self.assertEqual(score(r)['key_missed'],['0'])
        r['plan']['tactics'][1]['min_count']=3
        r['report']['items'][1]['actual']=2
        self.assertIsNone(score(r)['percent'])
        self.assertEqual(score(r)['conflicts'],['1'])

    def test_load(self):
        r=case(['done','done'])
        r['plan']['tactics'].append(dict(id='future',weeks=[2]))
        r['available_minutes']=45
        self.assertEqual(score(r)['overload_minutes'],15)
        del r['plan']['tactics'][0]['minutes']
        self.assertEqual(score(r)['load'],'unknown')
        del r['report'],r['week']
        self.assertEqual(review(r)['planned_ids'],['future'])

    def test_local_dates(self):
        self.assertEqual(calendar('2026-12-05','2026-12-12')['current_week'],2)
        r=case(['done'])
        r['on']='2026-12-09'
        self.assertEqual(score(r)['state'],'in_progress')
        r['on']='2026-12-04'
        with self.assertRaises(ValueError):score(r)
        for on,phase in [('2026-12-04','before'),('2027-02-26','execution'),('2027-02-27','transition'),('2027-03-06','closed')]:
            self.assertEqual(calendar('2026-12-05',on)['phase'],phase)

    def test_revisions(self):
        r=case(['done'])
        r['plan']['changes']=[dict(from_week=2,tactics=[dict(id='new',weeks=[2])])]
        self.assertEqual(score(r)['planned_ids'],['0'])
        r.update(week=2,on='2026-12-19')
        r['report'].update(week=2,items=[dict(id='new',status='done')])
        with self.assertRaises(ValueError):score(r)
        r['report']['revision']=1
        self.assertEqual(score(r)['planned_ids'],['new'])

    def test_calendar_boundaries(self):
        result = calendar('2027-01-04')
        self.assertEqual(len(result['weeks']), 13)
        self.assertEqual(result['execution_end'], '2027-03-28')
        self.assertEqual(result['weeks'][12]['start'], '2027-03-29')
        self.assertEqual(result['weeks'][12]['kind'], 'transition')
        self.assertIsNone(result['next_cycle_start'])
        for a, b in zip(result['weeks'], result['weeks'][1:]):
            self.assertEqual((date.fromisoformat(b['start'])-date.fromisoformat(a['end'])).days, 1)

    def test_no_forced_monday(self):
        self.assertEqual(calendar('2027-01-06')['weeks'][0]['start'], '2027-01-06')

    def test_leap_year(self):
        self.assertEqual(calendar('2028-02-28')['weeks'][0]['end'], '2028-03-05')

    def test_bad_dates(self):
        for value in ('2027-1-04', '2027-02-29', '20270104', '2027-01-04T00:00:00', None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                calendar(value)


if __name__ == '__main__':
    unittest.main(verbosity=2)
