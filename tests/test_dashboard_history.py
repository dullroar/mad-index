import unittest
from scripts import dashboard as d


class History(unittest.TestCase):
    def test_calendar_offsets(self):
        for count in (3, 300):
            rows = [dict(n=7,cells=dict.fromkeys(d.PUBLIC_AREAS,True)) for i in range(count)]
            rows[1]['cells']['LOG'] = None
            d.pair_windows(rows)
            self.assertNotIn('-1',rows[0]['windows'])
            self.assertNotIn('LOG',rows[0]['windows']['2'][1])
            self.assertEqual(rows[2]['windows']['-1'][0],1)
            self.assertNotIn('1',rows[-1]['windows'])
            rows[1] = dict(n=0,cells=dict.fromkeys(d.PUBLIC_AREAS))
            d.pair_windows(rows)
            self.assertEqual(set(rows[0]['windows']),{'0'})

    def test_local_threshold(self):
        self.assertEqual(d.local_gaps(['2026-01-01',50,75,74.99,25]),[25,None,-25])
