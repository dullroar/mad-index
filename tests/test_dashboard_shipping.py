"""Exercise shipping calculations with synthetic BTS panels and the public ranks."""
from datetime import date, timedelta
import json
import unittest

from scripts import bts_shipping as bts, dashboard


def sample(label, value, day=7, measure='waiting'):
    return dict(ID=f'9_2025_01_{day:02}_{label}', DATE=f'2025 Jan {day:02} 12:00:00 AM',
                INDICATOR=bts.MEASURES[measure][0], MEASURE1=label, MEASURE2='',
                VALUE1=str(value), UNITS='Number of vessels')


class Shipping(unittest.TestCase):
    def test_panels_and_zero(self):
        rows = [sample(k, v) for k, v in zip(bts.MEASURES['waiting'][1], [4, 0, 1, 3])]
        def waiting(data):
            return bts.observations(data, *bts.MEASURES['waiting'])
        week = date(2025, 1, 6)
        self.assertEqual(waiting(rows)[week], (date(2025, 1, 7), [4, 0, 1, 3]))
        self.assertEqual(waiting(rows[1:]), {})
        self.assertEqual(waiting(rows + [sample('Savannah', 3, 8)]), {})
        for bad in (rows + rows[:1], [dict(rows[0], VALUE1='6'), *rows[1:]],
                    [dict(rows[0], UNITS='hours')], [dict(rows[0], VALUE1='-2')]):
            with self.assertRaises(ValueError):
                waiting(bad)
        coast = [sample(k, v, measure='anchored')
                 for k, v in zip(bts.MEASURES['anchored'][1], [2, 4, 1])]
        obs = bts.observations(coast, *bts.MEASURES['anchored'])
        self.assertEqual(obs[week][1], [7, 2, 4, 1])

    def test_reference_and_pin(self):
        values = [1, 3] * 52
        self.assertEqual([bts.percentile(x, values) for x in range(5)], [0, 25, 50, 75, 100])
        for bad in (values[:-1], [1] * 156):
            with self.assertRaises(ValueError):
                bts.percentile(1, bad)
        with self.assertRaisesRegex(ValueError, 'release changed'):
            bts.build(b'unknown export')

    def test_exclude_reference_week_and_keep_future_out(self):
        rows = []
        for i in range(157):
            d = bts.REFERENCE + timedelta(weeks=i)
            month = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[d.month - 1]
            row = sample('', i if i < 156 else 200, measure='capacity')
            row.update(ID=d.strftime('1_%Y_%m_%d'), UNITS='TEUs',
                       DATE=f'{d.year} {month} {d.day:02} 12:00:00 AM')
            rows.append(row)
        data = bts.project(rows)['capacity']
        self.assertEqual(data['reference'], 156)
        self.assertEqual(data['points']['2025-01-06'], ['2025-01-06', round(100 * 105 / 155, 2)])
        self.assertEqual(data['points']['2025-12-29'], ['2025-12-29', 100])
        self.assertNotIn('2024-12-30', data['points'])

    def test_published_analysis(self):
        data = json.loads(bts.TARGET.read_bytes())
        self.assertEqual({k: (s['reference'], len(s['points'])) for k, s in data.items()},
                         {'waiting': (146, 89), 'anchored': (148, 89), 'capacity': (156, 98)})
        self.assertEqual(data['waiting']['points']['2026-12-14'][:3], ['2026-12-15', 51.71, 97.95])
        self.assertEqual(data['waiting']['points']['2025-02-10'][1], 99.31)
        self.assertNotIn('2026-12-14', data['capacity']['points'])
        self.assertIn('2026-10-26', data['capacity']['points'])
        html = dashboard.render()
        self.assertIn(b'Ships waiting for berths', html)
        self.assertNotIn(b'VALUE1', html)
        self.assertNotIn(b'LAST_UPDT', html)

    def test_public_boundary(self):
        through = date(2026, 12, 20)
        data = json.loads(bts.TARGET.read_bytes())
        dashboard.validate_shipping(data, through)
        points = data['capacity']['points']
        for bad in (['2026-11-22', 30, 40], ['2026-11-23', 30], ['2026-11-22', 101],
                    ['2026-11-22', True], ['2026-11-22', 20.005]):
            points['2026-11-16'] = bad
            with self.assertRaises(ValueError):
                dashboard.validate_shipping(data, through)
        data = json.loads(bts.TARGET.read_bytes())
        data['waiting']['raw'] = []
        with self.assertRaises(ValueError):
            dashboard.validate_shipping(data, through)
