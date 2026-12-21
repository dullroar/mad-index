"""Public aggregate checks and a fake publisher. Never contact a provider or GitHub."""
from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import dashboard as d, dashboard_publish as pub


class Fake:
    def __init__(self):
        self.files = {**pub.outputs(version='0123456789abcdef', trial=[]),
                      pub.INTERIM: b'[]', pub.MONITOR: (d.SOURCE / 'monitor.json').read_bytes(),
                      pub.ROWS: b'[]', pub.MIRROR: b'old'}
        self.changes = []

    def head(self, repo, base):
        return 'a' * 40

    def read(self, repo, commit, name):
        return self.files[name]

    def propose(self, repo, base, commit, files, title):
        self.changes.append(repo)
        self.files.update(files)


def original_release():
    rows = json.loads((d.SOURCE / 'weeks.json').read_bytes())
    return [row for row in rows if '2026-10-19' <= row['week'] <= '2026-12-07']


class Publication(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(d.render(), d.OUTPUT.read_bytes(),
                         'Rebuild with python scripts/dashboard.py after changing collectors')
        self.assertEqual({'index.html', 'latest.json', 'feed.xml'}, {p.name for p in d.OUTPUT.parent.iterdir()})
        d.publish_files(d.build(), d.OUTPUT.parent, True)
        rows = original_release()
        self.assertEqual(len(rows), 8)
        obs = [v for row in rows for v in row['areas'].values() if v]
        self.assertEqual(len(obs), 47)
        self.assertEqual(sum(v['band'] == 'high' for v in obs), 7)
        self.assertIsNone(rows[1]['areas']['LOG'])
        self.assertEqual(rows[0]['areas']['CYB']['band'], 'watch')
        self.assertEqual(rows[-1]['areas']['ENE']['rank'], 0)
        self.assertEqual(rows[-1]['areas']['CYB']['value'], 12)
        for text in (b'six.json', b'private trial approved', b'../pilot', b'review.html',
                     b'__DATA__', b'__VERSION__', b'file:', b'localhost'):
            self.assertNotIn(text, d.render())

    def test_calendar_and_reviewed_gaps(self):
        history = original_release()
        sample = dict(week='2025-01-06', areas=history[0]['areas'])
        d.validate([sample, *history])
        for invalid in ([sample, sample, *history], history[1:],
                        [dict(sample, week='2025-01-07'), *history]):
            with self.assertRaises(ValueError):
                d.validate(invalid)
        first = dict.fromkeys(d.AREAS)
        for k in ('FIN', 'LOG', 'CYB'):
            first[k] = dict(value=9, rank=91, band='high', at='2027-03-05T18:00:00Z')
        trial = [dict(week='2027-02-22', areas=first),
                 dict(week='2027-03-01', areas=dict.fromkeys(d.AREAS))]
        d.validate(trial, True)
        timeline = d.timeline([sample, *history], trial, {}, d.date(2026, 12, 20))
        self.assertEqual(timeline[0]['kind'], 'Reference period')
        self.assertEqual(timeline[1]['kind'], 'No edition')
        self.assertEqual(timeline[-3]['kind'], 'No edition')
        self.assertEqual(timeline[-2]['n'], 3)
        self.assertEqual(len(timeline[-2]['high']), 3)
        self.assertIsNone(timeline[-2]['cells']['CYB']['delta'])
        self.assertIsNone(timeline[-2]['cells']['CYB']['rolling'])
        self.assertEqual(timeline[-2]['cells']['CYB']['run'], 1)
        self.assertEqual(timeline[-1]['kind'], 'Friday edition')
        self.assertEqual(timeline[-1]['peak'], [])
        self.assertEqual(timeline[-1]['n'], 0)
        with self.assertRaises(ValueError):
            d.validate(trial[1:], True)

    def test_seven_area_score_and_health_gaps(self):
        history = original_release()
        # Two original highs plus one eligible inpatient observation trigger review.
        history[0]['areas']['CYB'] = dict(history[0]['areas']['CYB'], band='high', rank=95)
        points = {'2026-10-12': [99, 90, 3, 'high'],
                  '2026-10-19': [90, 80, 1, 'high'],
                  '2026-10-26': [91, 85, 2, 'high'],
                  '2026-11-02': [None, 79.99, None, None],
                  '2026-11-09': [99, 85, 4, 'high']}
        weeks = d.timeline(history, [], {}, d.date(2026, 12, 13), points)
        self.assertEqual(weeks[-9]['kind'], 'No edition')
        self.assertEqual(weeks[-9]['n'], 0)
        first, second, third, fourth = weeks[-8:-4]
        self.assertEqual((first['n'], set(first['high'])), (7, {'CYB', 'GEO', 'HLT'}))
        self.assertEqual(second['n'], 6)
        self.assertIsNone(second['cells']['LOG'])
        self.assertEqual(second['cells']['HLT']['delta'], 1)
        self.assertEqual(second['cells']['HLT']['run'], 2)
        self.assertIsNone(third['cells']['HLT'])
        self.assertEqual(fourth['cells']['HLT']['run'], 1)
        self.assertIsNone(fourth['cells']['HLT']['delta'])
        self.assertIsNone(weeks[-1]['cells']['HLT'])
        self.assertNotIn('HLT', history[0]['areas'])

    def test_public_score_joins_trial_without_changing_original(self):
        trial = [dict(week='2027-02-22', areas=dict.fromkeys(d.AREAS))]
        for key in ('FIN', 'CYB'):
            trial[0]['areas'][key] = dict(value=12, rank=91, band='high', at='2027-03-05T18:00:00Z')
        data = json.loads((d.SOURCE / 'monitor.json').read_bytes())
        data['hospital']['asof'] = max('2027-03-06', data['hospital']['asof'])
        data['hospital']['series']['inpatient']['points']['2027-02-22'] = [99, 85, 2.8, 'high']
        html = d.render(trial=trial, feeds=data).decode()
        weeks, areas, _, original, *_ = json.JSONDecoder().raw_decode(html.split('snapshots,definitions,slices,summaries,pulse]=', 1)[1])[0]
        self.assertEqual(original, trial)
        self.assertEqual(len(original[0]['areas']), 6)
        self.assertEqual(set(areas), set(d.PUBLIC_AREAS))
        row = next(w for w in weeks if w['d'] == '2027-02-22')
        self.assertEqual(set(row['high']), {'CYB', 'FIN', 'HLT'})
        self.assertEqual(row['peak'], ['HLT'])
        self.assertEqual(row['n'], 3)
        self.assertIsNone(row['cells']['HLT']['at'])

    def test_source_inventory_and_comparison(self):
        catalog = json.loads((d.SOURCE / 'catalog.json').read_bytes())
        d.validate_catalog(catalog)
        by_id = {s['id']: s for s in catalog}
        self.assertGreaterEqual(len(by_id), 65)
        self.assertEqual(by_id['bts_container']['status'], 'Link only')
        for key in ('eia_wti', 'eia_brent', 'vix', 'identity_incidents'):
            self.assertEqual(by_id[key]['status'], 'Link only')
        for key in ('imf_ports', 'imf_passage'):
            self.assertEqual(by_id[key]['status'], 'Candidate')
        self.assertLess(list(by_id).index('imf_passage'), list(by_id).index('imf_ports'))
        self.assertEqual(by_id['hhs_breach']['status'], 'Evidence only')
        self.assertEqual([s['id'] for s in catalog if s['status'] == 'On hold'], ['entsoe'])
        self.assertNotIn('acled', by_id)
        self.assertEqual(by_id['vix']['license'], 'Unknown')
        self.assertEqual({s['area'] for s in catalog if s['status']=='Weekly' and s['region']=='US'},
                         {'HAZ', 'ENE', 'LOG', 'HLT'})
        for field in ('region', 'license'):
            self.assertIn(f'<label>{"License" if field=="license" else "Observation region"}<select id="{field}"',
                          d.render().decode())
        self.assertTrue(by_id['bts_tanker']['shipping'])
        for bad in (dict(catalog[0], attempts=[]), dict(catalog[0], status='Historical'),
                    dict(catalog[0], license='<script>'), dict(catalog[0], evidence='https://invalid'), dict(catalog[0], url='javascript:alert(0)'),
                    dict(catalog[0], id='bts_container')):
            with self.assertRaises(ValueError):
                d.validate_catalog([bad, *catalog[1:]])
        public = json.loads((d.ROOT / 'docs/validation/sample-series.json').read_bytes())
        comparison = json.loads((d.SOURCE / 'comparison.json').read_bytes())
        self.assertEqual(comparison.keys(), public.keys())
        for week, row in comparison.items():
            for area, source in [('CYB', 'CYB-01'), ('GEO', 'GEO-GPR-01'), ('Kp', 'HAZ-KP-NOW-01')]:
                original = public[week][source]
                rank = Fraction(original['rank'])
                self.assertEqual(row[area], dict(
                    rank=round(float(rank), 2), value=round(float(Fraction(original['observed'])), 2),
                    band='high' if rank >= 90 else 'watch' if rank >= 85 else 'other'))

    def test_new_collector(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            version = d.collector_id(p)
            (p / 'src').mkdir()
            (p / 'src/feed.py').write_bytes(b'new')
            self.assertNotEqual(version, d.collector_id(p))

    def test_reject_extra_or_private_fields(self):
        rows = original_release()
        rows[0]['areas']['CYB']['attempts'] = []
        with self.assertRaises(ValueError):
            d.validate(rows)
        rows[0]['areas']['CYB'].pop('attempts')
        rows[1]['areas']['LOG'] = rows[0]['areas']['LOG']
        with self.assertRaises(ValueError):
            d.validate(rows)

    def test_review_then_mirror_once(self):
        api = Fake()
        when = datetime(2027, 3, 5, 19, tzinfo=timezone.utc)
        trial = [dict(week='2027-02-22', areas=dict.fromkeys(d.AREAS))]
        with tempfile.TemporaryDirectory() as tmp, patch.object(pub.dashboard_trial, 'public_weeks', return_value=trial):
            p = Path(tmp)
            pub.refresh(api, p, when)
            self.assertEqual(api.changes, [pub.SITE, pub.MAD])
            self.assertNotEqual(api.files[pub.PAGE], api.files[pub.MIRROR])
            pub.refresh(api, p, when)
            pub.refresh(api, p, when)
            self.assertEqual(api.changes, [pub.SITE, pub.MAD, pub.SITE])
            self.assertEqual(api.files[pub.PAGE], api.files[pub.MIRROR])
            (p / 'STOP').touch()
            with self.assertRaises(PermissionError):
                pub.refresh(api, p, when)

    def test_refresh_before_first_friday_and_after_merge(self):
        api = Fake()
        api.files[pub.MONITOR] = (d.SOURCE / 'monitor.json').read_bytes()
        api.files[pub.MIRROR] = api.files[pub.PAGE]
        updated = json.loads(api.files[pub.MONITOR])
        points = updated['shipping']['series']['capacity']
        value = 67.25 if points.get('2026-12-21') != ['2026-12-27', 67.25] else 50.25
        points['2026-12-21'] = ['2026-12-27', value]
        updated['tracker']['series']['measles']['2026-12-21'] = [7, False]
        for name in ('shipping', 'tracker'):
            updated[name]['asof'] = max('2026-12-28', updated[name]['asof'])
        when = datetime(2026, 12, 28, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp, patch.object(d.monitor, 'collect', return_value=(updated, [])), \
                patch.object(pub.dashboard_trial, 'public_weeks', side_effect=AssertionError):
            p = Path(tmp)
            pub.refresh(api, p, when, p)
            self.assertEqual(api.changes, [pub.MAD])
            self.assertEqual(api.files[pub.ROWS], b'[]')
            self.assertEqual(json.loads(api.files[pub.MONITOR]), updated)
            self.assertIn(f'2026-12-27",{value}'.encode(), api.files[pub.PAGE])
            pub.refresh(api, p, when, p)
            self.assertEqual(api.changes, [pub.MAD, pub.SITE])
            self.assertEqual(api.files[pub.PAGE], api.files[pub.MIRROR])

    def test_reject_changed_template(self):
        api = Fake()
        api.files[pub.PAGE] += b'unreviewed'
        with tempfile.TemporaryDirectory() as tmp, patch.object(pub.dashboard_trial, 'public_weeks',
                return_value=[dict(week='2027-02-22', areas=dict.fromkeys(d.AREAS))]):
            with self.assertRaises(ValueError):
                pub.refresh(api, Path(tmp), datetime(2027, 3, 5, 19, tzinfo=timezone.utc))
            self.assertNotIn(pub.MAD, api.changes)
