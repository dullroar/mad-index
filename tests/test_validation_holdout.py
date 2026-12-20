"""Synthetic offline validation evaluator checks; no source data or network."""
from datetime import datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mad_index.config import canonical_hash
from mad_index.collect.ofr import HEADER
from mad_index.score.baseline import build_reference
import test_exp6_render
import scripts.validation_holdout as evaluator

ROOT = Path(__file__).resolve().parents[1]


class HoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = test_exp6_render.ExperimentalSixRender
        cls.fixture.setUpClass()
        cls.method = cls.fixture.method
        cls.base_protocol = json.loads((ROOT / 'plans/validation-shadow/protocol.json').read_text())

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.refdir = self.root / 'release'
        self.refdir.mkdir()
        self.protocol = json.loads(json.dumps(self.base_protocol))
        hashes = {}
        for metric in evaluator.METRICS:
            weeks = [self.fixture.week(metric, i, i % 5) for i in range(156)]
            ref = build_reference(weeks, method=self.method, metric=metric)
            (self.refdir / ('reference_' + metric + '.json')).write_bytes(ref.manifest_bytes)
            hashes[metric] = ref.sha256
        identity = {'manifest': {'config_sha256': canonical_hash(self.method)}, 'references': hashes, 'schema_version': 3}
        raw = json.dumps(identity, sort_keys=True, separators=(',', ':')).encode()
        (self.refdir / 'identity.json').write_bytes(raw)
        self.protocol['reference_sha256'] = hashes
        self.protocol['reference_release_id'] = hashlib.sha256(raw).hexdigest()
        self.empty = {'version': 1, 'sources': {sid: None for sid in evaluator.SOURCES}}

    def test_missing_sources_and_protocol(self):
        result = evaluator.evaluate(self.protocol, self.method, self.empty, self.refdir)
        self.assertEqual((len(result['weeks']), len(result['recent_weeks']), result['complete_baskets'], result['longest_incomplete_run']), (49, 8, 0, 49))
        self.assertFalse(result['coverage_pass'])
        self.assertEqual(result['weeks'][0]['components']['GEO-UCDP-WEEK-01']['reason'], 'annual_release_ends_2025')
        self.assertEqual(result['weeks'][42]['components']['LOG-STB-01']['reason'], 'csxt_completeness_unverified')
        self.assertTrue(all(c['availability'] == 'missing' for c in result['cases']))
        self.assertTrue(all(x['holdout']['flag'] == 'not_evaluable' for x in result['correlations'].values()))
        self.assertEqual(result['weeks'][0]['bounds']['upper'], {'numerator': 100, 'denominator': 1})

    def test_exact_scores_sensitivity_and_controls(self):
        values = {m: (0 if m == 'GEO-UCDP-WEEK-01' else 3) for m in evaluator.METRICS}
        def fake(sid, source, method):
            metric = evaluator.METRICS[evaluator.SOURCES.index(sid)]
            if sid == 'ucdp_ged':
                return {}, 'source_unavailable'
            return {evaluator.START + timedelta(weeks=i): (values[metric], None, {}) for i in range(49)}, None
        with patch.object(evaluator, '_source_series', side_effect=fake):
            result = evaluator.evaluate(self.protocol, self.method, self.empty, self.refdir)
        first = result['weeks'][0]
        self.assertEqual(first['coverage'], {'eligible': 5, 'target': 6})
        self.assertIsNone(first['score'])
        self.assertIsNotNone(first['sensitivity']['GEO-UCDP-WEEK-01']['leave_one_out'])
        self.assertIsNone(first['sensitivity']['FIN-01']['double_weight'])
        self.assertIsNone(first['sensitivity']['FIN-01']['leave_one_out'])
        self.assertEqual(result['quality']['GEO-UCDP-WEEK-01']['eligible_weeks'], 0)
        self.assertEqual(result['weeks'][42]['components']['LOG-STB-01']['reason'], 'csxt_completeness_unverified')

    def test_bad_manifest_and_hash_fail_closed(self):
        path = self.root / 'sample'; path.write_bytes(b'bad schema')
        manifest = json.loads(json.dumps(self.empty))
        manifest['sources']['ofr_fsi'] = {'path': str(path), 'sha256': '0' * 64, 'first_seen_at': '2026-12-19T00:00:00Z', 'source_release_at': None}
        with self.assertRaises(ValueError):
            evaluator.evaluate(self.protocol, self.method, manifest, self.refdir)
        manifest['sources']['ofr_fsi']['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        result = evaluator.evaluate(self.protocol, self.method, manifest, self.refdir)
        self.assertEqual(result['source_status']['ofr_fsi']['reason'], 'source_schema_or_provenance_invalid')
        manifest['sources']['ucdp_ged'] = manifest['sources']['ofr_fsi']
        with self.assertRaises(ValueError):
            evaluator.evaluate(self.protocol, self.method, manifest, self.refdir)
        with self.assertRaises(ValueError):
            evaluator._json(b'{"version":1,"version":1}')

    def test_reference_tamper_and_mismatched_method(self):
        path = self.refdir / 'reference_CYB-01.json'
        path.write_bytes(path.read_bytes() + b' ')
        with self.assertRaises(ValueError):
            evaluator.evaluate(self.protocol, self.method, self.empty, self.refdir)
        changed = json.loads(json.dumps(self.method)); changed['version'] = '1.0.1'
        with self.assertRaises(ValueError):
            evaluator.evaluate(self.protocol, changed, self.empty, self.refdir)

    def test_real_source_adapters_and_failed_schema(self):
        seen = datetime(2026, 12, 19, tzinfo=timezone.utc)
        release = datetime(2026, 1, 12, tzinfo=timezone.utc)
        data = json.dumps({'title': 'synthetic', 'catalogVersion': '1', 'dateReleased': release.isoformat(), 'count': 1,
                           'vulnerabilities': [{'cveID': 'CVE-2026-1234', 'dateAdded': '2026-01-06'}]}).encode()
        out, reason = evaluator._source_series('cisa_kev', (data, seen, release, hashlib.sha256(data).hexdigest()), self.method)
        self.assertIsNone(reason)
        self.assertEqual(out[evaluator.START][0], 1)
        self.assertEqual(out[evaluator.START + timedelta(weeks=1)][1], 'coverage_unverified')
        header = ','.join(HEADER)
        rows = [f'2026-01-{d:02d},1,' + ','.join(['0'] * 8) for d in range(5, 10)]
        fsi = (header + '\n' + '\n'.join(rows) + '\n').encode()
        out, reason = evaluator._source_series('ofr_fsi', (fsi, seen, None, hashlib.sha256(fsi).hexdigest()), self.method)
        self.assertIsNone(reason)
        self.assertEqual(out[evaluator.START][0], Fraction(1))
        self.assertEqual(out[evaluator.START + timedelta(weeks=1)][1], 'missing_sessions')
        start = datetime(2026, 1, 5, tzinfo=timezone.utc)
        timestamps = [(start + timedelta(hours=3*i)).strftime('%Y-%m-%dT%H:%M:%SZ') for i in range(56)]
        payload = json.dumps({'meta': {'license':'CC BY 4.0', 'source':'GFZ Potsdam'}, 'datetime': timestamps,
                              'Kp': [7] + [0]*55, 'status': ['def']*56}).encode()
        out, reason = evaluator._source_series('gfz_kp', (payload, seen, None, hashlib.sha256(payload).hexdigest()), self.method)
        self.assertIsNone(reason)
        self.assertEqual(out[evaluator.START][0], 3)
        self.assertEqual(out[evaluator.START + timedelta(weeks=1)][1], 'missing_kp_slots')
        self.assertEqual(evaluator._source_series('gfz_kp', (b'broken', seen, None, 'a'*64), self.method)[1], 'source_schema_or_provenance_invalid')

    def test_ioda_stb_period_scope_and_page_receipt(self):
        seen = datetime(2026, 12, 19, tzinfo=timezone.utc)
        rows = [type('W', (), {'start': evaluator.START + timedelta(weeks=i), 'value': Fraction(1, 2),
                'reason': None, 'expected_count': 4, 'valid_count': 4, 'coverage_start': evaluator.START,
                'coverage_end': evaluator.END, 'diagnostics': ()})() for i in range(49)]
        source = (b'synthetic', seen, None, 'a'*64)
        for sid, module, label in (('ioda_bgp', evaluator.ioda_bgp, 'holdout-raw'), ('stb_rail', evaluator.stb_rail, 'holdout')):
            with self.subTest(sid=sid), patch.object(module, 'parse_period', return_value=(rows, seen)) as parser:
                result, reason = evaluator._source_series(sid, source, self.method)
                self.assertIsNone(reason)
                self.assertEqual(len(result), 49)
                parser.assert_called_once_with(b'synthetic', evaluator.START, evaluator.END, label_prefix=label)
            with patch.object(module, 'parse_period', return_value=(rows, seen + timedelta(seconds=1))):
                self.assertEqual(evaluator._source_series(sid, source, self.method)[1], 'source_schema_or_provenance_invalid')

    def test_seal_and_acquisition_attestation(self):
        protocol_bytes = json.dumps(self.protocol, sort_keys=True, separators=(',', ':')).encode()
        repo_names = {'scripts/validation_holdout.py', 'methodology/experimental-6.yaml',
                      'methodology/experimental-6.schema.json', 'sources/experimental-6.yaml'}
        repo_names.update(p.relative_to(ROOT).as_posix() for p in (ROOT / 'src/mad_index').rglob('*.py'))
        repo = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in repo_names}
        probes = self.root / 'probes'; probes.mkdir()
        names = ('acquire_holdout.py', 'kev_asof.py', 'bounded.py', 'seal.py', 'attest_inputs.py')
        for name in names:
            (probes / name).write_bytes(b'synthetic')
        external = {name: hashlib.sha256((probes / name).read_bytes()).hexdigest() for name in names}
        seal = {'version': 1, 'protocol_sha256': hashlib.sha256(protocol_bytes).hexdigest(),
                'repo_sha256': repo, 'external_sha256': external, 'reference_sha256': self.protocol['reference_sha256']}
        seal_bytes = json.dumps(seal).encode()
        evaluator._verify_seal(seal_bytes, protocol_bytes, self.protocol, self.root)
        bad = json.loads(seal_bytes); bad['repo_sha256'].pop('scripts/validation_holdout.py')
        with self.assertRaises(ValueError):
            evaluator._verify_seal(json.dumps(bad).encode(), protocol_bytes, self.protocol, self.root)
        (probes / names[0]).write_bytes(b'altered')
        with self.assertRaises(ValueError):
            evaluator._verify_seal(seal_bytes, protocol_bytes, self.protocol, self.root)
        ledger = self.root / 'receipt'; ledger.write_bytes(b'synthetic receipt')
        ledger_hash = hashlib.sha256(ledger.read_bytes()).hexdigest()
        path = self.root / 'source'; path.write_bytes(b'synthetic')
        manifest = json.loads(json.dumps(self.empty))
        pin = {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
               'first_seen_at': '2026-12-19T00:00:00Z', 'source_release_at': None}
        manifest['sources']['ofr_fsi'] = pin
        manifest_bytes = json.dumps(manifest).encode()
        source = {key: pin[key] for key in ('sha256', 'first_seen_at', 'source_release_at')}
        source['evidence_sha256'] = ledger_hash
        record = {'version': 1, 'manifest_sha256': hashlib.sha256(manifest_bytes).hexdigest(),
                  'seal_sha256': hashlib.sha256(seal_bytes).hexdigest(), 'sources': {sid: None for sid in evaluator.SOURCES},
                  'receipt_ledgers': {'test': {'path': str(ledger), 'sha256': ledger_hash}}}
        record['sources']['ofr_fsi'] = source
        record_bytes = json.dumps(record).encode()
        self.assertEqual(evaluator._verify_acquisition(record_bytes, manifest_bytes, seal_bytes), manifest)
        bad = json.loads(record_bytes); bad['sources']['ofr_fsi']['first_seen_at'] = '2026-12-18T00:00:00Z'
        with self.assertRaises(ValueError):
            evaluator._verify_acquisition(json.dumps(bad).encode(), manifest_bytes, seal_bytes)
        ledger.write_bytes(b'changed')
        with self.assertRaises(ValueError):
            evaluator._verify_acquisition(record_bytes, manifest_bytes, seal_bytes)

    def test_cli_rejects_unsealed_run_before_source_access(self):
        manifest = self.root / 'manifest.json'; manifest.write_text(json.dumps(self.empty))
        seal = self.root / 'seal.json'; seal.write_text('{}')
        record = self.root / 'record.json'; record.write_text('{}')
        output = self.root / 'output.json'
        with patch.object(evaluator, '_load_inputs', side_effect=AssertionError('source accessed before seal')):
            result = evaluator.main(['--manifest', str(manifest), '--reference-dir', str(self.refdir),
                                     '--seal', str(seal), '--acquisition-record', str(record), '--output', str(output)])
        self.assertEqual(result, 3)
        self.assertFalse(output.exists())

    def test_gfz_rejects_outside_frozen_period(self):
        seen = datetime(2026, 12, 19, tzinfo=timezone.utc)
        payload = json.dumps({'meta': {'license': 'CC BY 4.0', 'source': 'GFZ Potsdam'},
                              'datetime': ['2025-12-31T21:00:00Z'], 'Kp': [0], 'status': ['def']}).encode()
        self.assertEqual(evaluator._source_series('gfz_kp', (payload, seen, None, hashlib.sha256(payload).hexdigest()), self.method)[1], 'source_schema_or_provenance_invalid')

    def test_spearman_ties_and_threshold(self):
        self.assertEqual(evaluator._spearman({1: 1, 2: 1, 3: 2}, {1: 1, 2: 1, 3: 2}, 3), {'pairs': 3, 'rho': '1.000000000000', 'flag': 'flag'})
        self.assertEqual(evaluator._spearman({1: 1, 2: 1}, {1: 1, 2: 2}, 2)['flag'], 'undefined_constant')
        self.assertEqual(evaluator._spearman({1: 1, 2: 2}, {1: 2, 2: 1}, 52)['flag'], 'not_evaluable')
