from datetime import date, timedelta
import json
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from scripts import dashboard as d, dashboard_daily as daily

SPEC = dict(
    license='Test',
    credit='Lab',
    method='m1',
    window='day',
    meaning='More additions',
    mechanism='Check exposure',
    footprint='Test region',
    url='https://example.org',
    unit='additions',
    limit='Reporting varies',
    tail='upper',
    count=True,
    ranked=True,
    rule='crossing',
    area='CYB',
)


def sample(i, rank=90, **kw):
    day = date(2026, 12, 1) + timedelta(days=i)
    stamp = str(day + timedelta(days=1)) + 'T13:30:00Z'
    row = dict(
        series='test',
        through=str(day),
        issued=None,
        seen=stamp,
        initial=stamp,
        checked=stamp,
        reviewed=stamp,
        state='complete',
        value=i + 1,
        rank=rank,
        ties=0,
        weeks=120,
        license='Test',
        credit='Lab',
        method='m1',
        window='day',
        expected=str(day + timedelta(days=2)) + 'T13:30:00Z',
        expires=str(day + timedelta(days=3)) + 'T13:30:00Z',
    )
    return dict(row, **kw)


class Daily(unittest.TestCase):
    def setUp(self):
        self.routes = patch.dict(daily.ROUTES, {'test': SPEC})
        self.routes.start()
        self.addCleanup(self.routes.stop)

    def test_extreme_correction_and_isolation(self):
        rows = [sample(0), sample(1, 100, value=999999)]
        self.assertEqual(daily.project(rows)[-1]['alert'], 'Crossing')
        stamp = '2026-12-03T22:30:00Z'
        correction = sample(1, 80, seen=stamp, checked=stamp, reviewed=stamp, value=0)
        updated = daily.roll(rows, [correction], stamp)
        self.assertEqual(updated, daily.roll(updated, [correction], stamp))
        baseline = d.build()
        weekly = json.loads(baseline['latest.json'])['weekly']
        for history in (rows, updated):
            files = d.build(daily_rows=history)
            data = json.loads(files['latest.json'])
            self.assertEqual(data['weekly'], weekly)
            entries = ET.fromstring(files['feed.xml']).findall('{*}entry')
            self.assertEqual(len(entries), 10)
            self.assertEqual(json.loads(entries[0].findtext('{*}content')), weekly)
        last = data['daily']['items'][-1]
        self.assertTrue(last['significant'])
        self.assertIsNone(last['alert'])
        self.assertEqual(last['revisions'][0]['value'], 999999)

    def test_windows(self):
        self.assertEqual(daily.slot('2026-12-07T13:30:00Z').hour, 13)
        self.assertEqual(daily.slot('2026-12-07T13:29:59Z').day, 6)
        self.assertEqual(daily.slot('2026-12-07T22:30:00Z').hour, 22)
        items = daily.project(
            [sample(0), sample(2, 95), sample(6, None, ties=None, state='partial'), sample(7, 99)]
        )
        self.assertEqual(items[-1]['changes'], [None, 7])
        self.assertEqual(items[-1]['alert'], 'Onset unknown')
        self.assertEqual(set(daily.calendar(items, date(2026, 12, 7), date(2026, 12, 8)).values()), {None})
        self.assertEqual(
            daily.project([sample(0), sample(1, 95), sample(2), sample(3, 96)])[-1]['alert'],
            'Repeat crossing',
        )
        with patch.dict(SPEC, tail='neither'):
            self.assertIsNone(daily.project([sample(0), sample(1, 99)])[-1]['alert'])
        with self.assertRaises(ValueError):
            daily.project([sample(0), sample(30)])
        self.assertEqual(daily.roll([sample(0)], [], '2027-01-01T13:30:00Z'), [])

    def test_invalid(self):
        for bad in [
            dict(license=''),
            dict(credit='script'),
            dict(raw='private'),
            dict(window='week'),
            dict(weeks=103),
            dict(issued='2027-01-01T00:00:00Z'),
            dict(checked='bad'),
            dict(state='partial', value=0, rank=None, ties=None),
            dict(state='failed', value=0),
        ]:
            with self.assertRaises(ValueError):
                daily.project([sample(0, **bad)])
        with self.assertRaises(ValueError):
            daily.project([sample(0)] * 2)

    def test_reference(self):
        h = {date(2023, 1, 2) + timedelta(weeks=i): i % 2 for i in range(104)}
        self.assertEqual(daily.percentile(1, h, h.keys()), (75, 52, 104))
        self.assertIsNone(daily.percentile(1, dict.fromkeys(h, 2), h.keys())[0])
        with self.assertRaises(ValueError):
            daily.percentile(1, {}, h.keys())

    def test_partial_and_completed_periods(self):
        with patch.dict(SPEC, weekly=True, window='week'):
            items = daily.project([sample(5, 91, window='week')])
            result = daily.periods(items)['2026-11-30']
            self.assertEqual(result['bounds'], [1, 7])
            self.assertEqual(result['complete'], 1)
            partial = daily.project([sample(5, None, window='week', ties=None, state='partial')])
            self.assertIsNone(daily.periods(partial)['2026-11-30']['bounds'])
            with self.assertRaises(ValueError):
                daily.project(
                    [
                        sample(
                            5, 95, window='week', initial='2026-12-06T13:30:00Z', seen='2026-12-06T13:30:00Z'
                        )
                    ]
                )
        # No trading session on the weekend or holiday. Compare calendar days only.
        rows = [sample(17), sample(20), sample(24, None, state='late', value=None, ties=None)]
        self.assertEqual(daily.project(rows)[1]['changes'], [None, None])
        self.assertIsNone(daily.project(rows)[2]['value'])

    def test_thirty_completed_days_and_open_slot(self):
        history = [sample(i) for i in range(30)]
        check = '2026-12-31T13:30:00Z'
        self.assertEqual(daily.roll(history, [], check), history)
        partial = sample(30, None, state='partial', ties=None, initial=check, seen=check,
                         checked=check, reviewed=check)
        self.assertEqual(daily.roll(history, [partial], check), [*history[1:], partial])
        self.assertEqual(daily.roll(history, [], '2027-01-01T13:30:00Z'), history[1:])
