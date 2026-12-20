"""The separate three-domain registry preserves approved use boundaries."""
from pathlib import Path
import unittest

from mad_index.registry import load_registry, permits_routine_fetch, permits_use

ROOT = Path(__file__).resolve().parents[1]


class ExperimentalRegistryTests(unittest.TestCase):
    def test_roster_contracts_and_permissions(self):
        registry = load_registry(ROOT / "sources/experimental-3.yaml")
        sources = {source["source_id"]: source for source in registry["sources"]}
        self.assertEqual(set(sources), {"cisa_kev", "ofr_fsi", "gfz_kp"})
        self.assertEqual(len(registry["sources"]), 3)
        original = {s["source_id"]: s for s in load_registry(ROOT / "sources/registry.yaml")["sources"]}
        for name, source in sources.items():
            with self.subTest(source=name):
                self.assertEqual(source["status"], "approved")
                contract = ROOT / source["documentation"]
                self.assertTrue(contract.is_file())
                self.assertIn(name, contract.read_text(encoding="utf-8"))
                self.assertIn("0003-third-domain.md", source["transition"]["evidence"])
                for use in ("retention", "transformation", "replay"):
                    self.assertTrue(permits_use(source, use), use)
                for use in ("retrieval", "aggregate_publication", "examples", "redistribution", "unknown"):
                    self.assertFalse(permits_use(source, use), use)
                self.assertFalse(permits_routine_fetch(source))
                if name in original:
                    self.assertEqual(source["documentation"], original[name]["documentation"])
                    self.assertEqual(source["endpoint"], original[name]["endpoint"])

    def test_gfz_contract_links_and_scope(self):
        source = next(s for s in load_registry(ROOT / "sources/experimental-3.yaml")["sources"] if s["source_id"] == "gfz_kp")
        self.assertTrue((ROOT / source["terms"]).is_file())
        text = (ROOT / source["documentation"]).read_text(encoding="utf-8")
        for term in ("56", "2023-01-02", "2025-12-29", "retrospective", "CC BY 4.0", "first-seen"):
            self.assertIn(term, text)
