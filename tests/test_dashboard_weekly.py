import json
import unittest
from scripts import dashboard as d


class Weekly(unittest.TestCase):
    def test_examples(self):
        data = json.loads((d.SOURCE / 'monitor.json').read_bytes())
        weeks = d.timeline(json.loads((d.SOURCE / 'weeks.json').read_bytes()), [], {},
                           d.date(2026, 12, 20), data['hospital']['series']['inpatient']['points'])
        self.assertEqual(weeks[-9]['watch'], ['CYB'])
        self.assertEqual(weeks[-8]['tail'], [36.14, 52.30])
        self.assertEqual(weeks[-5]['cells']['FIN']['spread'], 27.03)
        self.assertTrue(weeks[-5]['cells']['FIN']['sensitive'])
        self.assertIn('holiday', str(weeks[-4]['notes']))
        self.assertEqual(weeks[-2]['tail'], [48.7]*2)
        self.assertEqual(weeks[-2]['cells']['ENE']['x'], -13.73)
        self.assertEqual(weeks[-2]['watch'], [])
        self.assertNotIn('tail', weeks[-1])

    def test_gaps_ties_and_thresholds(self):
        rows = []
        for j, p in enumerate([None, 75, 75, 85, 87.5, 90, 91, 92.5, 90, None, 90]):
            week = d.date(2026, 1, 5) + d.timedelta(weeks=j)
            cell = p and dict(value=p-90, rank=p, rolling=p-15, at=None,
                              band='high' if p>=90 else 'watch' if p>=85 else 'other')
            rows.append(dict(week=str(week), areas=dict.fromkeys(d.AREAS,cell)))
        w = d.timeline(rows, [], {}, week+d.timedelta(days=6))[-len(rows):]
        self.assertEqual(w[0]['top'], w[0]['tail'])
        self.assertEqual(w[0]['tail'], [0, 100])
        self.assertEqual(w[0]['review'], 'Uncertain')
        self.assertTrue(w[5]['cells']['FIN']['new'])
        self.assertTrue(w[5]['cells']['FIN']['watchRun'])
        self.assertTrue(w[8]['cells']['FIN']['persistent'])
        self.assertTrue(w[7]['cells']['FIN']['near'])
        self.assertEqual(w[5]['risers'],list(d.AREAS))
        self.assertEqual(w[10]['cells']['FIN']['changes'], [None, None])
        self.assertEqual(w[10]['cells']['FIN']['frequency'], [5,9])
        self.assertFalse(w[10]['cells']['FIN']['persistent'])

    def test_coverage_and_direction(self):
        for reporting, warn in [(79.99,True),(80,True),(83,False)]:
            w = dict(cells={},high=[],d='2026-03-02')
            d.weekly_summary([], w, [None, reporting], [None,88])
            self.assertEqual(bool(w['notes']),warn)
        definitions = json.loads((d.SOURCE/'sources.json').read_bytes())['definitions']
        for k, tail in [('ENE','either'),('reporting','lower'),('capacity','neither')]:
            self.assertEqual(definitions[k]['tail'],tail)
            with self.assertRaises(ValueError):
                d.validate_definitions({**definitions,k:dict(definitions[k],tail='upper')})
