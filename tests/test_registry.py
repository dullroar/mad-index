"""Registry validation and fail-closed permission tests."""
import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mad_index.registry import load_registry, permits_routine_fetch, permits_use, validate_registry


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry = load_registry(ROOT / "sources/registry.yaml")
        self.source = copy.deepcopy(next(s for s in self.registry["sources"] if s["status"] == "candidate"))

    def test_named_sources_exist(self):
        ids = {s["source_id"] for s in self.registry["sources"]}
        self.assertTrue({"cisa_kev", "ofr_fsi", "ioda", "gdacs", "imf_portwatch", "acled"} <= ids)

    def test_missing_duplicate_and_unknown_state_rejected(self):
        for mutate in (lambda s: s.pop("sample"), lambda s: s.update(status="other")):
            s = copy.deepcopy(self.source)
            mutate(s)
            with self.assertRaises(ValueError):
                validate_registry({"version": 1, "sources": [s]})
        with self.assertRaises(ValueError):
            validate_registry({"version": 1, "sources": [self.source, self.source]})

    def test_unresolved_permissions_and_candidates_deny(self):
        self.assertFalse(permits_routine_fetch(self.source))
        self.assertFalse(permits_use(self.source, "unknown"))
        self.source["permissions"]["retrieval"] = {"decision": "allowed", "evidence": "reviewed terms"}
        self.assertFalse(permits_routine_fetch(self.source))

    def test_reviewed_transition_and_permission(self):
        self.source["status"] = "approved"
        self.source["review_date"] = "2026-01-01"
        self.assertFalse(permits_routine_fetch(self.source))
        self.source["transition"] = {"from": "candidate", "reviewer": "reviewer", "date": "2026-01-01", "evidence": "decision record"}
        self.assertFalse(permits_routine_fetch(self.source))
        self.source["permissions"]["retrieval"] = {"decision": "allowed", "evidence": "terms record"}
        self.assertTrue(permits_routine_fetch(self.source))
        self.assertFalse(permits_use(self.source, "redistribution"))
        self.source["status"] = "suspended"
        self.source["transition"]["from"] = "approved"
        self.assertFalse(permits_routine_fetch(self.source))
        self.source["status"] = "retired"
        self.assertFalse(permits_routine_fetch(self.source))

    def test_allowed_use_requires_evidence(self):
        self.source["permissions"]["retrieval"] = {"decision": "allowed", "evidence": "unresolved"}
        with self.assertRaises(ValueError):
            validate_registry({"version": 1, "sources": [self.source]})

    def test_malformed_and_placeholder_evidence_fail_closed(self):
        for bad in ([], {}, None, 1):
            source = copy.deepcopy(self.source)
            source["permissions"]["retrieval"]["decision"] = bad
            with self.assertRaises(ValueError):
                validate_registry({"version": 1, "sources": [source]})
        for bad in (" UnReSoLvEd ", " NONE "):
            source = copy.deepcopy(self.source)
            source["permissions"]["retrieval"] = {"decision": "allowed", "evidence": bad}
            with self.assertRaises(ValueError):
                validate_registry({"version": 1, "sources": [source]})
            source = copy.deepcopy(self.source)
            source["status"] = "approved"
            source["review_date"] = "2026-01-01"
            source["transition"] = {"from": "candidate", "reviewer": bad, "date": "2026-01-01", "evidence": "record"}
            with self.assertRaises(ValueError):
                validate_registry({"version": 1, "sources": [source]})

    def test_approval_requires_review_date(self):
        self.source["status"] = "approved"
        self.source["transition"] = {"from": "candidate", "reviewer": "reviewer", "date": "2026-01-01", "evidence": "record"}
        with self.assertRaises(ValueError):
            validate_registry({"version": 1, "sources": [self.source]})

    def test_schema_names_match_contract(self):
        import json
        from mad_index.registry import FIELDS, USES
        schema = json.loads((ROOT / "sources/registry.schema.json").read_text(encoding="utf-8"))
        item = schema["properties"]["sources"]["items"]
        self.assertEqual(set(item["required"]), FIELDS)
        self.assertEqual(set(item["properties"]["permissions"]["required"]), USES)