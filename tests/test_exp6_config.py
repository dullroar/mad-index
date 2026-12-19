"""Fixed six-domain method, schema and local source-use permissions."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from mad_index.config import load_method, validate_method, validate_roster
from mad_index.registry import permits_use


ROOT = Path(__file__).resolve().parents[1]
METHOD = ROOT / "methodology/experimental-6.yaml"
SCHEMA = ROOT / "methodology/experimental-6.schema.json"
REGISTRY = ROOT / "sources/experimental-6.yaml"


class ExperimentalSixConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.method, cls.digest = load_method(METHOD, REGISTRY, SCHEMA)
        cls.registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_fixed_method_and_local_use(self):
        self.assertEqual(validate_roster(self.method), (
            "CYB-01", "FIN-01", "HAZ-KP-01", "NET-BGP-VIS-01",
            "LOG-STB-01", "GEO-UCDP-WEEK-01"))
        self.assertEqual({m["weight"] for m in self.method["metrics"]}, {"1/6"})
        for source in self.registry["sources"]:
            for use in ("retention", "transformation", "replay"):
                self.assertTrue(permits_use(source, use))
            for use in ("retrieval", "aggregate_publication", "examples", "redistribution"):
                self.assertFalse(permits_use(source, use))

    def test_rule_mutations_fail_closed(self):
        for rule, field, value in (
            ("net_rule", "minimum_hours_per_country", 134),
            ("net_rule", "shortfall_ratio", "4/5"),
            ("log_rule", "carriers", ["BNSF", "UP"]),
            ("geo_rule", "minimum_containment_fraction", "3/4"),
            ("geo_rule", "qualified_rows", 1),
        ):
            candidate = deepcopy(self.method)
            candidate[rule][field] = value
            with self.subTest(rule=rule, field=field), self.assertRaises(ValueError):
                validate_method(candidate, self.registry, self.schema)
        candidate = deepcopy(self.method)
        candidate["metrics"][5]["weight"] = "1/3"
        with self.assertRaises(ValueError):
            validate_method(candidate, self.registry, self.schema)

    def test_pairing_schema_and_permissions(self):
        registry = deepcopy(self.registry)
        registry["sources"].pop()
        with self.assertRaises(ValueError):
            validate_method(self.method, registry, self.schema)
        registry = deepcopy(self.registry)
        registry["sources"][-1]["permissions"]["replay"]["decision"] = "denied"
        with self.assertRaises(ValueError):
            validate_method(self.method, registry, self.schema)
        schema = deepcopy(self.schema)
        schema["properties"]["geo_rule"]["const"]["qualified_rows"] = 1
        with self.assertRaises(ValueError):
            validate_method(self.method, self.registry, schema)
        with self.assertRaises(ValueError):
            validate_method(self.method, self.registry,
                            json.loads((ROOT / "methodology/experimental-3.schema.json").read_text()))
