import unittest
from datetime import date
from scripts import dashboard_reference as r


class Reference(unittest.TestCase):
    def test_joint_and_unknowns(self):
        rows = {d:dict.fromkeys(r.KEYS,i) for i,d in enumerate(r.BASE)}
        a = r.summarize(rows,3)
        self.assertEqual(a['histogram'],[140,0,0,16])
        self.assertAlmostEqual(a['participation'],1)
        rows[r.BASE[0]] = dict.fromkeys(r.KEYS)
        rows[r.BASE[1]]['FIN'] = None
        rows[r.BASE[-1]]['CYB'] = None
        a = r.summarize(rows,3)
        self.assertEqual(a['pairs']['FIN-CYB'],[15,153])
        self.assertEqual(a['incomplete'],dict(definite=1,possible=1,excluded=1))
        self.assertEqual(a['at_least'],[16,17])
        for row in rows.values():
            row['ENE'] = 2
        self.assertIsNone(r.summarize(rows,1)['participation'])
        with self.assertRaises(ValueError):
            r.summarize({},1)

    def test_season_ties_and_direction(self):
        self.assertTrue(r.seasonal(date(2020,12,28),r.BASE[0]))
        values = {d:-int(i<30) for i,d in enumerate(r.BASE)}
        v = r.describe(values,r.BASE[0],-1,ratio=True,extrema=True)
        self.assertEqual(v['ties'],29)
        self.assertIsNone(v['multiple'])
        self.assertIsNone(v['distance'])
        for d in r.BASE:
            if d.month==1:
                values[d] = None
        self.assertIsNone(r.describe(values,r.BASE[0],5)['seasonal_rank'])
        values = {d:i%4 for i,d in enumerate(r.BASE)}
        a,b = [r.describe(values,r.BASE[-1]+r.WEEK,x,changes=True) for x in (0,6)]
        self.assertNotIn('max',a['strip'])
        self.assertEqual(a['absolute_change_rank'],b['absolute_change_rank'])
        self.assertLess(a['rank'],b['rank'])
