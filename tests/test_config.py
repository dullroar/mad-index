"""Method configuration validation and canonical manifest identity."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mad_index.config import canonical_hash, load_method, manifest_method, validate_method
from mad_index.registry import permits_routine_fetch


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.method_path = ROOT / "methodology/experimental-2.yaml"
        self.registry_path = ROOT / "sources/registry.yaml"
        self.schema_path = ROOT / "methodology/method.schema.json"
        self.method = json.loads(self.method_path.read_text(encoding="utf-8"))
        self.registry = json.loads(self.registry_path.read_text(encoding="utf-8"))
        self.schema = json.loads(self.schema_path.read_text(encoding="utf-8"))

    def test_real_method_and_offline_permissions(self):
        method, digest = load_method(self.method_path, self.registry_path, self.schema_path)
        self.assertEqual(method, self.method)
        self.assertEqual(method["reference"]["vintage"], "retrospective")
        self.assertNotIn("vintage", method)
        self.assertEqual(manifest_method(method, self.registry, self.schema)["method_sha256"], digest)
        self.assertTrue(all(not permits_routine_fetch(x) for x in self.registry["sources"]))

    def test_hash_is_canonical_and_changes_with_version(self):
        reversed_order = dict(reversed(list(self.method.items())))
        self.assertEqual(canonical_hash(self.method), canonical_hash(reversed_order))
        changed = copy.deepcopy(self.method)
        changed["version"] = "1.0.1"
        validate_method(changed, self.registry, self.schema)
        self.assertNotEqual(canonical_hash(changed), canonical_hash(self.method))

    def test_rejects_method_changes_and_invalid_shapes(self):
        mutations = [lambda x: x["metrics"][0].update(unit="unknown"),
                     lambda x: x["metrics"][0].update(source_id="ofr_fsi"),
                     lambda x: x["metrics"][1].update(id="GEO-01"),
                     lambda x: x["metrics"][0].update(weight="1"),
                     lambda x: x.update(cutoff="Friday 19:00 UTC"),
                     lambda x: x["reference"].update(start="2022-01-01"),
                     lambda x: x["calendar"]["full_closures"].append("2024-02-14"),
                     lambda x: x.update(version="invalid"),
                     lambda x: x.update(extra=True)]
        for mutate in mutations:
            method = copy.deepcopy(self.method)
            mutate(method)
            with self.subTest(method=method), self.assertRaises(ValueError):
                validate_method(method, self.registry, self.schema)

    def test_registry_rights_and_state_fail_closed(self):
        for change in (lambda x: x.update(status="candidate"),
                       lambda x: x["permissions"]["replay"].update(decision="denied"),
                       lambda x: x["permissions"]["transformation"].update(decision="unresolved"),
                       lambda x: x.update(source_id="other")):
            registry = copy.deepcopy(self.registry)
            change(registry["sources"][0])
            with self.assertRaises(ValueError):
                validate_method(self.method, registry, self.schema)

    def test_calendar_boundary_and_known_closures(self):
        cal = self.method["calendar"]
        self.assertEqual((cal["start"], cal["end_exclusive"]), ("2023-01-01", "2027-01-01"))
        self.assertEqual(len(cal["full_closures"]), 41)
        self.assertIn("2025-01-09", cal["full_closures"])
        self.assertNotIn("2024-02-14", cal["full_closures"])
        self.assertEqual(cal["early_close"], "session")
        self.assertEqual(len(set(cal["full_closures"])), 41)

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.yaml"
            p.write_text('{"version":"1.0.0","version":"1.0.0"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_method(p, self.registry_path, self.schema_path)
