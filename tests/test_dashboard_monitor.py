"""Synthetic aggregate inputs and local replays. No network or operator archive."""
import csv
from datetime import date, datetime, timedelta, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import dashboard as d, dashboard_monitor as m


def feeds():
    return json.loads((d.SOURCE / 'monitor.json').read_bytes())


def tracker_rows(*rows):
    sample = dict(time_unit='week', report_period_start='2025-01-05', report_period_end='2025-01-11',
                  reporting_jurisdiction='NYC', disease_name='measles', date_type='cccd', age_group='total',
                  confirmation_status='confirmed', outcome='cases', data_source='USDT', count=2,
                  current_upload_timestamp='20250115-101112')
    f = io.StringIO()
    writer = csv.DictWriter(f, fieldnames=sample.keys())
    writer.writeheader()
    writer.writerows(dict(sample, **row) for row in rows)
    return f.getvalue().encode()


class Monitor(unittest.TestCase):
    def test_cdc_measles_reports_share_the_weekly_jurisdiction_count(self):
        cdc = dict(data_source='CDC_MEASLES')
        raw = tracker_rows({}, cdc, dict(cdc, reporting_jurisdiction='IA'),
                           dict(cdc, reporting_jurisdiction='WA', count=-1),
                           dict(cdc, reporting_jurisdiction='OR', current_upload_timestamp='20250111-101112'))
        self.assertEqual(m.tracker(raw, m.bts.START)['measles'], {'2025-01-06': [2, True]})
        for bad in (
            dict(data_source='unknown'), dict(cdc, date_type='jurisdiction date hierarchy'),
            dict(cdc, confirmation_status='confirmed and probable'), dict(cdc, outcome='deaths'),
            dict(cdc, disease_name='pertussis', confirmation_status='confirmed and probable'),
            dict(cdc, disease_name='meningococcus', confirmation_status='confirmed and probable'),
        ):
            with self.subTest(row=bad), self.assertRaises(ValueError):
                m.tracker(tracker_rows({}, bad), m.bts.START)

    def test_jurisdictions(self):
        raw = tracker_rows({}, dict(age_group='5-9'), dict(reporting_jurisdiction='IA', count=-1),
                           dict(reporting_jurisdiction='ID', time_unit='month'),
                           dict(reporting_jurisdiction='NY', data_source='NNDSS'),
                           dict(reporting_jurisdiction='WA', current_upload_timestamp='20250110-101112'))
        self.assertEqual(m.tracker(raw, m.bts.START)['measles'], {'2025-01-06': [2, True]})
        self.assertEqual(m.tracker(tracker_rows(dict(count=-1)), m.bts.START)['measles'],
                         {'2025-01-06': [None, True]})
        for bad in (dict(report_period_start='2025-01-06'), dict(outcome='other'), dict(count='NA')):
            with self.assertRaises(ValueError):
                m.tracker(tracker_rows(bad), m.bts.START)

    def test_coverage_and_reference(self):
        rows = []
        for i in range(158):
            end = date(2023, 1, 7) + timedelta(weeks=i)
            row = dict(weekendingdate=str(end) + 'T00:00:00.000', jurisdiction='USA')
            for f in m.HOSPITAL.values():
                row[f] = str(i/2)
                row[f.removesuffix('per100k') + 'perchosprep'] = '80'
            rows.append(row)
        rows[-2]['pcticubedsoccperchosprep'] = '79.99'
        data = m.project('hospital', json.dumps(rows), date(2026, 1, 5))
        self.assertEqual(data['inpatient']['points']['2025-12-29'], [100, 80, 78 - 32, 'high'])
        rows[-2]['pctinptbedsoccperchosprep'] = '79.99'
        low = m.project('hospital', json.dumps(rows), date(2026, 1, 5))
        self.assertEqual(low['inpatient']['points']['2025-12-29'], [None, 79.99, None, None])
        self.assertEqual(data['icu']['reference'], 129)
        self.assertEqual(data['icu']['points']['2025-12-29'], [None, 79.99])
        self.assertEqual(data['flu']['points']['2025-12-29'], [100, 80])
        self.assertNotIn('2026-01-05', data['flu']['points'])
        self.assertEqual(data['flu']['points']['2025-01-06'][0], round(78 * 100 / 128, 2))
        for bad in (rows[-2], dict(rows[-2], jurisdiction='XX'), dict(rows[-2], pctinptbedsocc='nan')):
            with self.assertRaises(ValueError):
                m.hospital(json.dumps([bad, *rows]), date(2026, 1, 5))

    def test_public_inputs(self):
        data = feeds()
        m.validate(data)
        html = d.render(feeds=data)
        self.assertIn(b'Copyright (c) 2026 USDiseaseTracker', html)
        for field in (b'reporting_jurisdiction', b'pcticubedsocc', b'current_upload_timestamp'):
            self.assertNotIn(field, html)
        for pair in ([90, 79], [True, 99], [91, 100, 'extra'], [90, float('nan')]):
            data['hospital']['series']['icu']['points']['2025-01-06'] = pair
            with self.assertRaises(ValueError):
                d.render(feeds=data)
        data = feeds()
        data['tracker']['series']['measles']['2025-01-06'] = [0, False]
        with self.assertRaises(ValueError):
            d.render(feeds=data)

    def test_reject_inconsistent_health_vote(self):
        data = feeds()
        for point in ([90, 80, 1, 'watch'], [85, 80, 1, 'other'], [99, 79, 1, 'high'],
                      [None, 75, 1, 'high'], [91, 90, True, 'high'], [91, 90], [91, 90, 1, 'high', 'extra']):
            data['hospital']['series']['inpatient']['points']['2025-01-06'] = point
            with self.assertRaises(ValueError):
                d.render(feeds=data)

    def test_keep_last_good_source_and_check_shipping(self):
        old = feeds()
        calls = []
        def read(url):
            calls.append(url)
            if url == m.FEEDS['shipping'][0]:
                return b'{"licenseId":"USGOV_WORKS"}'
            if url == m.FEEDS['shipping'][1]:
                return b'synthetic'
            return b'{}'
        when = datetime(2027, 1, 4, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp, patch.object(m, 'shipping', return_value=old['shipping']['series']):
            data, errors = m.collect(old, when, Path(tmp), read)
            self.assertEqual(data, old)
            self.assertEqual(errors, ['hospital', 'tracker'])
            self.assertNotIn(m.FEEDS['tracker'][1], calls)
            self.assertIn(m.FEEDS['shipping'][1], calls)
            self.assertTrue((Path(tmp) / 'receipts.jsonl').is_file())

    def test_bts_can_advance_beyond_the_first_release(self):
        row = dict(ID='1_2026_12_27', DATE='2026 Dec 27 12:00:00 AM', INDICATOR=m.bts.MEASURES['capacity'][0],
                   MEASURE1='', MEASURE2='', VALUE1='1,345,123', UNITS='TEUs')
        self.assertFalse(m.bts.observations([row], *m.bts.MEASURES['capacity']))
        new = m.bts.observations([row], *m.bts.MEASURES['capacity'], date(2026, 12, 21))
        self.assertEqual(new[date(2026, 12, 21)][1], [1345123])
