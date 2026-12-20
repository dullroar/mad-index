"""Six-domain scoring and untrusted scoped reference validation."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import unittest

from mad_index.config import canonical_hash
from mad_index.normalize.weekly import ScopedWeekly
from mad_index.score.baseline import build_reference
from mad_index.score.composite import score
import test_exp3_scoring


class SixScoring(unittest.TestCase):
    def setUp(self):
        self.old = test_exp3_scoring.ExperimentalThreeScoring()
        self.old.setUp()
        self.method = json.loads(Path('methodology/experimental-6.yaml').read_text())
        self.cfg = canonical_hash(self.method)
        self.start = date(2023, 1, 2)
        self.metrics = [m['id'] for m in self.method['metrics']]
        self.refs = {m: build_reference([self.week(m, i, i * 3) for i in range(5)], method=self.method, metric=m,
                        synthetic_test=True, test_period=(self.start, self.start + timedelta(weeks=5))) for m in self.metrics}

    def week(self, metric, index, value):
        if metric in ('CYB-01', 'FIN-01', 'HAZ-KP-01'):
            return replace(self.old.week(metric, index, value), config_hash=self.cfg)
        start = self.start + timedelta(weeks=index)
        end = start + timedelta(days=7)
        cutoff = datetime.combine(end + timedelta(days=4), datetime.min.time(), timezone.utc) + timedelta(hours=18)
        seen = datetime(2026, 1, 2, tzinfo=timezone.utc)
        versions = {'NET-BGP-VIS-01': ('country-hour-shortfall-share', 'IODA-BGP-visibility-v1'),
                    'LOG-STB-01': ('rail-system-dwell-hours', 'STB-EP724-system-dwell-v1'),
                    'GEO-UCDP-WEEK-01': ('ged-record-count', 'UCDP-GED-26.1')}
        unit, version = versions[metric]
        if metric == 'NET-BGP-VIS-01':
            diagnostics = tuple((f'{c}_{k}_hours', (168 if k == 'eligible' else index)) for c in ('CA', 'DE', 'JP', 'KE', 'BR') for k in ('eligible', 'shortfall'))
            value, expected, valid, low, high = Fraction(index, 168), 840, 840, start, end
        elif metric == 'LOG-STB-01':
            diagnostics = tuple((c, 1) for c in ('BNSF', 'CSXT', 'NS', 'UP'))
            value, expected, valid, low, high = Fraction(index * 3), 4, 4, start - timedelta(days=2), start + timedelta(days=5)
        else:
            diagnostics = (('contained', value), ('cross_week_overlap_count', 0))
            expected, valid, low, high = value, value, self.start, date(2025, 12, 29)
        return ScopedWeekly(metric, start, end, cutoff, 'retrospective', unit, value, 'valid', None, expected, valid,
                            1, 'a' * 64, self.cfg, version, None, (), seen, None, 'archive', (), low, high, diagnostics)

    def edition(self, index=6):
        return [self.week(m, index, 12) for m in self.metrics]

    def test_exact_complete_partial_and_missing(self):
        weeks = self.edition(4)
        result = score(self.method, weeks, self.refs, synthetic_test=True)
        self.assertEqual((result.value, result.target, result.coverage), (Fraction(90), 6, 6))
        self.assertEqual((result.breadth, result.concurrence), (6, 'true'))
        missing = replace(weeks[-1], value=None, quality='missing', reason='temporal_coverage_below_80_percent',
                          expected_count=5, valid_count=3, diagnostics=(('contained', 3), ('cross_week_overlap_count', 2)))
        partial = score(self.method, weeks[:-1] + [missing], self.refs, synthetic_test=True)
        self.assertIsNone(partial.value)
        self.assertEqual((partial.lower, partial.upper, partial.coverage, partial.breadth, partial.concurrence),
                         (Fraction(75), Fraction(275, 3), 5, 5, 'true'))
        self.assertTrue(partial.coverage < partial.target and partial.concurrence == 'true')

    def test_scoped_reference_missing_and_evidence(self):
        metric = 'GEO-UCDP-WEEK-01'
        weeks = [self.week(metric, i, i * 3) for i in range(5)]
        weeks[1] = replace(weeks[1], value=None, quality='missing', reason='temporal_coverage_below_80_percent',
                           expected_count=5, valid_count=3, diagnostics=(('contained', 3), ('cross_week_overlap_count', 2)))
        ref = build_reference(weeks, method=self.method, metric=metric, synthetic_test=True, test_period=(self.start, self.start + timedelta(weeks=5)))
        doc = json.loads(ref.manifest_bytes)
        self.assertEqual(doc['schema_version'], 2)
        self.assertEqual((doc['excluded'][0]['quality'], doc['excluded'][0]['valid_count']), ('missing', 3))
        score(self.method, self.edition(4), dict(self.refs, **{metric: ref}), synthetic_test=True)

    def test_tampered_rehashed_reference(self):
        metric = 'NET-BGP-VIS-01'; ref = self.refs[metric]
        changes = [lambda d: d['eligible'][0].update(expected_count=839),
                   lambda d: d['eligible'][0].update(retrieval_id=0),
                   lambda d: d['eligible'][0].update(first_seen_at='2020-01-01T00:00:00+00:00'),
                   lambda d: d['eligible'][0].update(source_sha256='b'*64),
                   lambda d: d['eligible'][0].update(week=d['eligible'][1]['week']),
                   lambda d: d['eligible'].reverse(),
                   lambda d: d['eligible'][0].update(cutoff='2023-01-13T17:00:00+00:00'),
                   lambda d: d['eligible'][0]['diagnostics'][0].__setitem__(1, 167),
                   lambda d: d['eligibility_reasons'].append('invented'),
                   lambda d: d['missingness'].update(excluded_weeks=1),
                   lambda d: d.update(extra='unexpected')]
        for change in changes:
            doc = json.loads(ref.manifest_bytes); change(doc)
            raw = json.dumps(doc, sort_keys=True, separators=(',', ':')).encode()
            forged = replace(ref, manifest_bytes=raw, sha256=hashlib.sha256(raw).hexdigest())
            with self.subTest(change=change), self.assertRaises(ValueError):
                score(self.method, self.edition(4), dict(self.refs, **{metric: forged}), synthetic_test=True)
        raw = ref.manifest_bytes.replace(b'{"calendar_id":', b'{"calendar_id":null,"calendar_id":', 1)
        with self.assertRaises(ValueError):
            score(self.method, self.edition(4), dict(self.refs, **{metric: replace(ref, manifest_bytes=raw, sha256=hashlib.sha256(raw).hexdigest())}), synthetic_test=True)

    def test_mixed_snapshots_and_missing_evidence_rejected(self):
        metric = 'GEO-UCDP-WEEK-01'
        weeks = [self.week(metric, i, i * 3) for i in range(5)]
        for bad in (replace(weeks[0], sha256='b' * 64), replace(weeks[0], retrieval_id=2),
                    replace(weeks[0], first_seen_at=datetime(2026, 1, 3, tzinfo=timezone.utc)),
                    replace(weeks[0], value=None, quality='missing', reason='unavailable', expected_count=0,
                            valid_count=0, diagnostics=(), coverage_start=None, coverage_end=None,
                            retrieval_id=None, sha256=None, source_version=None, first_seen_at=None, snapshot_mode=None)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                build_reference([bad] + weeks[1:], method=self.method, metric=metric, synthetic_test=True,
                                test_period=(self.start, self.start + timedelta(weeks=5)))
        ref = self.refs[metric]
        doc = json.loads(ref.manifest_bytes)
        doc['eligible'][0]['source_sha256'] = 'b' * 64
        doc['source_hashes'].append('b' * 64)
        raw = json.dumps(doc, sort_keys=True, separators=(',', ':')).encode()
        with self.assertRaises(ValueError):
            score(self.method, self.edition(4), dict(self.refs, **{metric: replace(ref, manifest_bytes=raw, sha256=hashlib.sha256(raw).hexdigest())}), synthetic_test=True)

    def test_as_of_scoped_values_rejected_and_missing_allowed(self):
        weeks = self.edition(4)
        all_missing = []
        for w in weeks:
            values = dict(vintage='as-of', value=None, quality='missing', reason='not_available_at_cutoff')
            if isinstance(w, ScopedWeekly):
                values.update(expected_count={'NET-BGP-VIS-01': 840, 'LOG-STB-01': 4, 'GEO-UCDP-WEEK-01': 0}[w.metric],
                              valid_count=0, diagnostics=(), coverage_start=None, coverage_end=None,
                              retrieval_id=None, sha256=None, source_version=None, first_seen_at=None,
                              source_release_at=None, snapshot_mode=None)
            all_missing.append(replace(w, **values))
        result = score(self.method, all_missing, self.refs, synthetic_test=True)
        self.assertEqual((result.value, result.coverage, result.concurrence), (None, 0, 'unknown'))
        bad = replace(weeks[4], vintage='as-of')
        with self.assertRaises(ValueError):
            build_reference([bad], method=self.method, metric=bad.metric, synthetic_test=True, test_period=(bad.start, bad.end))
        mixed = all_missing[:]; mixed[4] = bad
        with self.assertRaises(ValueError):
            score(self.method, mixed, self.refs, synthetic_test=True)

    def test_excluded_and_other_source_reference_tampering(self):
        for metric in ('LOG-STB-01', 'GEO-UCDP-WEEK-01'):
            ref = self.refs[metric]
            doc = json.loads(ref.manifest_bytes)
            doc['eligible'][0]['coverage_start'] = '2022-01-01'
            raw = json.dumps(doc, sort_keys=True, separators=(',', ':')).encode()
            with self.subTest(metric=metric), self.assertRaises(ValueError):
                score(self.method, self.edition(4), dict(self.refs, **{metric: replace(ref, manifest_bytes=raw, sha256=hashlib.sha256(raw).hexdigest())}), synthetic_test=True)
        metric = 'GEO-UCDP-WEEK-01'
        weeks = [self.week(metric, i, i * 3) for i in range(5)]
        weeks[1] = replace(weeks[1], value=None, quality='missing', reason='temporal_coverage_below_80_percent', expected_count=5, valid_count=3, diagnostics=(('contained', 3), ('cross_week_overlap_count', 2)))
        ref = build_reference(weeks, method=self.method, metric=metric, synthetic_test=True, test_period=(self.start, self.start + timedelta(weeks=5)))
        for field, value in (('quality', 'valid'), ('valid_count', 4), ('source_version', 'fake'), ('reason', 'fake')):
            doc = json.loads(ref.manifest_bytes); doc['excluded'][0][field] = value
            raw = json.dumps(doc, sort_keys=True, separators=(',', ':')).encode()
            with self.subTest(field=field), self.assertRaises(ValueError):
                score(self.method, self.edition(4), dict(self.refs, **{metric: replace(ref, manifest_bytes=raw, sha256=hashlib.sha256(raw).hexdigest())}), synthetic_test=True)

    def test_scoped_boundary_rejections(self):
        metric = 'LOG-STB-01'; weeks = self.edition(4)
        for bad in (replace(weeks[4], coverage_start=weeks[4].start), replace(weeks[4], valid_count=3),
                    replace(weeks[4], vintage='as-of'), replace(weeks[4], first_seen_at=datetime(2025, 1, 1, tzinfo=timezone.utc))):
            altered = weeks[:]; altered[4] = bad
            with self.assertRaises(ValueError):
                score(self.method, altered, self.refs, synthetic_test=True)
        bad = replace(weeks[4], value=None, quality='missing', reason='missing_carriers', valid_count=3,
                      diagnostics=(('BNSF', 1), ('CSXT', 1), ('NS', 1), ('UP', 0)), source_version='bad')
        with self.assertRaises(ValueError):
            build_reference([bad], method=self.method, metric=metric, synthetic_test=True,
                            test_period=(bad.start, bad.end))
