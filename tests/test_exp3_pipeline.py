"""Real offline CLI with synthetic three-domain snapshots."""
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path
import socket
import unittest
from unittest.mock import patch

from mad_index.cli import main
from mad_index.collect.gfz_kp import valid_schema
from mad_index.collect.kev import valid_catalog
from mad_index.collect.ofr import valid_schema as valid_ofr
from mad_index.config import load_method
from mad_index.registry import load_registry
from mad_index.pipeline import run
from mad_index.store import Store
import test_pipeline

ROOT = Path(__file__).resolve().parents[1]


class ExperimentalThreePipeline(test_pipeline.PipelineTests):
    def setUp(self):
        super().setUp()
        old_sources = self.sources
        self.method_path = ROOT / 'methodology/experimental-3.yaml'
        self.schema_path = ROOT / 'methodology/experimental-3.schema.json'
        self.registry_path = ROOT / 'sources/experimental-3.yaml'
        self.method, self.cfg = load_method(self.method_path, self.registry_path, self.schema_path)
        self.sources = {x['source_id']: x for x in load_registry(self.registry_path)['sources']}
        store = Store(self.root / 'blobs', self.root / 'history.db')
        pins = {}
        for sid, validator in (('cisa_kev', valid_catalog), ('ofr_fsi', valid_ofr)):
            old = self.manifest['inputs'][sid]
            data = store.read(old_sources[sid], old['sha256'])
            released = datetime(2026, 12, 18, tzinfo=timezone.utc) if sid == 'cisa_kev' else None
            rid = store.record(self.sources[sid], data, run_id='synthetic', source_version='1', config_hash=self.cfg,
                               retrieved_at=self.seen, source_release_at=released, schema='test', validator=validator, request=self.sources[sid]['endpoint'])
            pins[sid] = {'retrieval_id': rid, 'sha256': hashlib.sha256(data).hexdigest(), 'snapshot_mode': 'current'}
        start = datetime(2023, 1, 2, tzinfo=timezone.utc)
        end = datetime(2025, 12, 29, tzinfo=timezone.utc)
        times = []
        values = []
        current = start
        while current < end:
            times.append(current.strftime('%Y-%m-%dT%H:%M:%SZ'))
            values.append(7 if ((current - start).days // 7) % 2 == 0 else 0)
            current += timedelta(hours=3)
        target = datetime(2026, 12, 7, tzinfo=timezone.utc)
        times.extend((target + timedelta(hours=3*i)).strftime('%Y-%m-%dT%H:%M:%SZ') for i in range(56))
        values.extend([0] * 56)
        data = json.dumps({'meta': {'license': 'CC BY 4.0', 'source': 'GFZ Potsdam'}, 'datetime': times, 'Kp': values, 'status': ['def'] * len(times)}).encode()
        rid = store.record(self.sources['gfz_kp'], data, run_id='synthetic', source_version='1', config_hash=self.cfg,
                           retrieved_at=self.seen, source_release_at=None, schema='test', validator=valid_schema, request=self.sources['gfz_kp']['endpoint'])
        pins['gfz_kp'] = {'retrieval_id': rid, 'sha256': hashlib.sha256(data).hexdigest(), 'snapshot_mode': 'current'}
        store.close()
        self.manifest.update(version=2, config_sha256=self.cfg, inputs=pins, reference_inputs=json.loads(json.dumps(pins)))

    def invoke(self, command, manifest=None, extra=()):
        if manifest is not None:
            self.path.write_text(json.dumps(manifest), encoding='utf-8')
        args = [command, '--method', str(self.method_path), '--schema', str(self.schema_path), '--registry', str(self.registry_path),
                '--manifest', str(self.path), '--blobs', str(self.root / 'blobs'), '--history', str(self.root / 'history.db'),
                '--output', str(self.output), '--status', str(self.status), *extra]
        if command == 'replay':
            args.append('--offline')
        out = io.StringIO()
        with patch.object(socket, 'socket', side_effect=AssertionError('network forbidden')), redirect_stdout(out):
            code = main(args)
        return code, json.loads(out.getvalue())

    # Do not inherit the prototype-only golden tests.
    test_complete_partial_corrected_replay_and_denial = None
    test_identity_changes_in_isolated_package = None

    def test_cli_editions_and_stages(self):
        code, complete = self.invoke('render', self.manifest)
        self.assertEqual(code, 0)
        folder = self.output / complete['release_id']
        report = json.loads((folder / 'report.json').read_bytes())
        self.assertEqual((report['schema_version'], report['coverage']['eligible']), (2, 3))
        self.assertEqual([d['percentile'] for d in report['domains']], [{'numerator': 0, 'denominator': 1}, {'numerator': 75, 'denominator': 1}, {'numerator': 25, 'denominator': 1}])
        self.assertEqual(report['score'], {'numerator': 100, 'denominator': 3})
        self.assertEqual(json.loads((folder / 'identity.json').read_bytes())['schema_version'], 2)
        reordered = json.loads(json.dumps(self.manifest))
        for key in ('inputs', 'reference_inputs'):
            reordered[key] = dict(reversed(list(reordered[key].items())))
        replay_code, replay = self.invoke('replay', reordered)
        self.assertEqual((replay_code, replay['release_id'], replay['hashes']), (0, complete['release_id'], complete['hashes']))
        self.path.write_text(json.dumps(self.manifest), encoding='utf-8')
        self.assertEqual(self.invoke('validate-release')[0], 0)
        for stage in ('normalize', 'build-baseline', 'score'):
            self.assertEqual(self.invoke(stage)[0], 0)
        stage_id = hashlib.sha256(json.dumps(self.manifest, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
        baseline = self.output / 'stages' / stage_id / 'build-baseline'
        self.assertEqual({p.name for p in baseline.iterdir()}, {'reference_CYB-01.json', 'reference_FIN-01.json', 'reference_HAZ-KP-01.json'})
        revised = json.loads(json.dumps(self.manifest)); revised['correction'] = {'supersedes': complete['release_id'], 'reason': 'synthetic correction'}
        code, corrected = self.invoke('render', revised)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads((self.output / corrected['release_id'] / 'report.json').read_bytes())['correction']['supersedes'], complete['release_id'])
        incompatible = json.loads(json.dumps(revised)); incompatible['reference_inputs']['gfz_kp'] = None
        self.assertEqual(self.invoke('render', incompatible)[0], 3)
        partial = json.loads(json.dumps(self.manifest)); partial['inputs']['gfz_kp'] = None
        code, result = self.invoke('render', partial)
        self.assertEqual(code, 2)
        partial_report = json.loads((self.output / result['release_id'] / 'report.json').read_bytes())
        self.assertIsNone(partial_report['score'])
        self.assertEqual(partial_report['coverage'], {'eligible': 2, 'target': 3})
        self.assertEqual(partial_report['bounds'], {'lower': {'numerator': 25, 'denominator': 1}, 'upper': {'numerator': 175, 'denominator': 3}})
        self.assertEqual((partial_report['domains'][2]['expected_count'], partial_report['domains'][2]['valid_count']), (56, 0))
        late = json.loads(json.dumps(self.manifest)); late['vintage'] = 'as-of'
        code, result = self.invoke('render', late)
        self.assertEqual(code, 2)
        doc = json.loads((self.output / result['release_id'] / 'report.json').read_bytes())
        self.assertEqual(doc['domains'][2]['reason'], 'gfz_as_of_unqualified')

    def test_reject_invalid_manifest_and_fetch(self):
        for mutate in (lambda m: m.update(version=1), lambda m: m['inputs'].pop('gfz_kp'),
                       lambda m: m['reference_inputs'].update(extra=None),
                       lambda m: m['inputs']['gfz_kp'].update(sha256='a' * 64),
                       lambda m: m['inputs']['gfz_kp'].update(retrieval_id=m['inputs']['ofr_fsi']['retrieval_id'])):
            data = json.loads(json.dumps(self.manifest)); mutate(data)
            self.assertEqual(self.invoke('render', data)[0], 3)
        self.assertEqual(self.invoke('collect', self.manifest, ('--source', 'gfz_kp'))[0], 3)
        store = Store(self.root / 'blobs', self.root / 'history.db')
        try:
            bad_method = json.loads(json.dumps(self.method)); bad_method['cutoff'] = 'other'
            with self.assertRaises(ValueError):
                run(store, load_registry(self.registry_path), bad_method, self.manifest)
            with self.assertRaises(ValueError):
                run(store, load_registry(ROOT / 'sources/registry.yaml'), self.method, self.manifest)
        finally:
            store.close()
        self.registry_path = ROOT / 'sources/registry.yaml'
        self.assertEqual(self.invoke('render', self.manifest)[0], 3)
