"""Strict three-domain configuration and supported roster checks."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest

from mad_index.config import load_method, validate_method, validate_roster

ROOT = Path(__file__).resolve().parents[1]


class ExperimentalThreeConfigTests(unittest.TestCase):
    def setUp(self):
        self.method_path = ROOT / "methodology/experimental-3.yaml"
        self.registry_path = ROOT / "sources/experimental-3.yaml"
        self.schema_path = ROOT / "methodology/experimental-3.schema.json"
        self.method = json.loads(self.method_path.read_text())
        self.registry = json.loads(self.registry_path.read_text())
        self.schema = json.loads(self.schema_path.read_text())

    def test_load_and_roster(self):
        method, _ = load_method(self.method_path, self.registry_path, self.schema_path)
        self.assertEqual(validate_roster(method), ("CYB-01", "FIN-01", "HAZ-KP-01"))
        method["version"] = "1.0.1"
        validate_method(method, self.registry, self.schema)

    def test_method_mutations_fail_closed(self):
        changes = [lambda m: m.update(method_id="other"), lambda m: m.update(cutoff="later"),
                   lambda m: m["scoring"].update(completeness="both-required"),
                   lambda m: m["metrics"][2].update(unit="other"),
                   lambda m: m["metrics"][0].update(weight="1/2"),
                   lambda m: m["metrics"][2].update(source_id="ofr_fsi"),
                   lambda m: m["metrics"].append(m["metrics"][0]),
                   lambda m: m["metrics"][2].update(precision="float"),
                   lambda m: m["kp_rule"].update(threshold=6),
                   lambda m: m["kp_rule"].update(threshold=7.0),
                   lambda m: m["kp_rule"].update(slot_hours=1),
                   lambda m: m.update(extra=True)]
        for change in changes:
            method = copy.deepcopy(self.method); change(method)
            with self.subTest(method=method), self.assertRaises(ValueError):
                validate_roster(method)

    def test_schema_substitution_and_registry_pair(self):
        schema = copy.deepcopy(self.schema)
        schema["properties"]["cutoff"] = {"const": "later"}
        method = copy.deepcopy(self.method); method["cutoff"] = "later"
        with self.assertRaises(ValueError):
            validate_method(method, self.registry, schema)
        with self.assertRaises(ValueError):
            validate_method(self.method, self.registry, schema)
        other = json.loads((ROOT / "sources/registry.yaml").read_text())
        with self.assertRaises(ValueError):
            validate_method(self.method, other, self.schema)
        registry = copy.deepcopy(self.registry)
        registry["sources"][2]["permissions"]["replay"]["decision"] = "denied"
        with self.assertRaises(ValueError):
            validate_method(self.method, registry, self.schema)

    def test_unrelated_cwd_and_roster_without_schema_io(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            prior = os.getcwd()
            try:
                os.chdir(tmp)
                with patch("mad_index.config._read", side_effect=AssertionError("unexpected schema read")):
                    self.assertEqual(validate_roster(self.method), ("CYB-01", "FIN-01", "HAZ-KP-01"))
                load_method(self.method_path, self.registry_path, self.schema_path)
            finally:
                os.chdir(prior)

    def test_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "method.json"
            path.write_text('{"method_id":"a","method_id":"b"}')
            with self.assertRaises(ValueError):
                load_method(path, self.registry_path, self.schema_path)
