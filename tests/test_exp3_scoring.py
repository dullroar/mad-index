"""Synthetic scoring checks for the reviewed three-domain method."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import unittest

from mad_index.config import canonical_hash
from mad_index.normalize.weekly import Weekly
from mad_index.score.baseline import build_reference
from mad_index.score.composite import score
from mad_index.score.trend import summarize


class ExperimentalThreeScoring(unittest.TestCase):
    def setUp(self):
        self.method = json.loads(Path('methodology/experimental-3.yaml').read_text())
        self.cfg = canonical_hash(self.method)
        self.start = date(2023, 1, 2)
        self.roster = ('CYB-01', 'FIN-01', 'HAZ-KP-01')
        self.refs = {metric: build_reference([self.week(metric, i, i * 3) for i in range(5)], method=self.method,
                     metric=metric, synthetic_test=True, test_period=(self.start, self.start + timedelta(weeks=5)))
                     for metric in self.roster}

    def week(self, metric, index, value):
        start = self.start + timedelta(weeks=index)
        units = {'CYB-01': 'cve-count', 'FIN-01': 'fsi-index', 'HAZ-KP-01': 'kp-ge-7-hours'}
        return Weekly(metric, start, start + timedelta(days=7), datetime.combine(start + timedelta(days=11), datetime.min.time(), timezone.utc) + timedelta(hours=18),
                      'retrospective', units[metric], value, 'missing' if value is None else 'valid', 'missing_input' if value is None else None,
                      56 if metric == 'HAZ-KP-01' else None, 56 if metric == 'HAZ-KP-01' and value is not None else 0,
                      1, 'b' * 64, self.cfg, '1', self.method['calendar']['id'] if metric == 'FIN-01' else None,
                      (), datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2025, 12, 31, tzinfo=timezone.utc) if metric == 'CYB-01' else None,
                      'current', (), None, None)

    def edition(self, index, values):
        return score(self.method, [self.week(m, index, v) for m, v in zip(self.roster, values)], self.refs, synthetic_test=True)

    def test_complete_partial_zero_and_concurrence(self):
        high = self.edition(6, (12, 12, 12))
        self.assertEqual((high.value, high.coverage, high.target, high.concurrence), (Fraction(90), 3, 3, 'true'))
        self.assertEqual(self.edition(6, (0, 0, 0)).value, 10)
        self.assertEqual(self.edition(6, (12, 12, 9)).concurrence, 'false')
        partial = self.edition(6, (12, 12, None))
        self.assertEqual((partial.value, partial.lower, partial.upper, partial.concurrence), (None, 60, Fraction(280, 3), 'unknown'))

    def test_invalid_kp_and_roster(self):
        base = [self.week(m, 6, 3) for m in self.roster]
        for change in ({'value': -3}, {'value': 2}, {'value': 171}, {'value': Fraction(3)}, {'valid_count': 55}, {'expected_count': 55}, {'vintage': 'as-of'}):
            weeks = base[:]; weeks[2] = replace(weeks[2], **change)
            if change.get('vintage') == 'as-of':
                weeks = [replace(w, vintage='as-of', first_seen_at=w.cutoff) for w in weeks]
            with self.subTest(change=change), self.assertRaises(ValueError):
                score(self.method, weeks, self.refs, synthetic_test=True)
        with self.assertRaises(ValueError):
            score(self.method, base[:2], self.refs, synthetic_test=True)
        method = json.loads(json.dumps(self.method)); method['cutoff'] = 'other'
        with self.assertRaises(ValueError):
            score(method, base, self.refs, synthetic_test=True)
        with self.assertRaises(ValueError):
            build_reference([replace(self.week('HAZ-KP-01', 0, 4), valid_count=56)], method=self.method, metric='HAZ-KP-01', synthetic_test=True, test_period=(self.start, self.start + timedelta(weeks=1)))
        missing = [replace(w, vintage='as-of', first_seen_at=w.cutoff, source_release_at=w.cutoff if w.metric == 'CYB-01' else None) for w in base]
        missing[2] = replace(missing[2], value=None, quality='missing', reason='not_available_at_cutoff')
        self.assertIsNone(score(self.method, missing, self.refs, synthetic_test=True).value)

    def test_kp_reference_provenance_and_roster(self):
        ref = self.refs['HAZ-KP-01']
        base = [self.week(m, 6, 3) for m in self.roster]
        original = json.loads(ref.manifest_bytes)
        self.assertEqual((original['eligible'][0]['expected_count'], original['eligible'][0]['valid_count']), (56, 56))
        changes = [lambda d: d['eligible'][0].update(expected_count=55),
                   lambda d: d['eligible'][0].update(valid_count=55),
                   lambda d: d['eligible'][0].update(retrieval_id=0),
                   lambda d: d['eligible'][0].update(source_sha256='c' * 64),
                   lambda d: d['eligible'][0].update(first_seen_at='2023-01-03T00:00:00+00:00'),
                   lambda d: d['eligible'][0].update(first_seen_at='2026-01-01T00:00:00'),
                   lambda d: d['eligible'][0].update(source_release_at='2027-01-01T00:00:00+00:00'),
                   lambda d: d['eligible'][0].update(source_release_at='2025-01-01T00:00:00'),
                   lambda d: d['eligible'][0].update(week=d['eligible'][1]['week']),
                   lambda d: d['eligible'][0].update(week='2023-01-03')]
        for change in changes:
            data = json.loads(ref.manifest_bytes); change(data)
            raw = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
            forged = replace(ref, manifest_bytes=raw, sha256=hashlib.sha256(raw).hexdigest())
            with self.subTest(data=data['eligible'][0]), self.assertRaises(ValueError):
                score(self.method, base, dict(self.refs, **{'HAZ-KP-01': forged}), synthetic_test=True)
        future = replace(base[2], first_seen_at=datetime.combine(base[2].start, datetime.min.time(), timezone.utc))
        with self.assertRaises(ValueError):
            score(self.method, base[:2] + [future], self.refs, synthetic_test=True)
        with self.assertRaises(ValueError):
            build_reference([future], method=self.method, metric='HAZ-KP-01', synthetic_test=True, test_period=(future.start, future.end))

    def test_reference_mismatch_and_trends(self):
        base = [self.week(m, 6, 3) for m in self.roster]
        ref = self.refs['HAZ-KP-01']
        for field, value in (('method_id', 'wrong'), ('unit', 'wrong'), ('method_version', '9.0.0')):
            data = json.loads(ref.manifest_bytes); data[field] = value
            raw = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
            changed = replace(ref, manifest_bytes=raw, sha256=hashlib.sha256(raw).hexdigest())
            with self.subTest(field=field), self.assertRaises(ValueError):
                score(self.method, base, dict(self.refs, **{'HAZ-KP-01': changed}), synthetic_test=True)
        with self.assertRaises(ValueError):
            score(self.method, base, dict(self.refs, **{'HAZ-KP-01': replace(ref, sha256='0' * 64)}), synthetic_test=True)
        data = json.loads(ref.manifest_bytes); data['eligible'][0]['numerator'] = 171
        raw = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
        bad = replace(ref, manifest_bytes=raw, sha256=hashlib.sha256(raw).hexdigest(), values=(Fraction(171),) + ref.values[1:])
        with self.assertRaises(ValueError):
            score(self.method, base, dict(self.refs, **{'HAZ-KP-01': bad}), synthetic_test=True)
        history = [self.edition(i, (3, 3, 3)) for i in range(6, 10)]
        self.assertIsNotNone(summarize(history)['four_week_mean'])
        history[2] = replace(history[2], method_id='MAD-experimental-2')
        self.assertIsNone(summarize(history)['four_week_mean'])
