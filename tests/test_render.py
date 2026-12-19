"""Golden synthetic reports and safe output encoding."""
from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mad_index.render.report import render, report, _round
import test_composite


def cases():
    fixture = test_composite.CompositeTests()
    fixture.setUp()
    complete = fixture.edition(6, 4, 4)
    partial = fixture.edition(6, 4, None)
    corrected = fixture.edition(6, 3, 4)
    common = {"release_id": "synthetic-edition", "manifest_ref": "synthetic-manifest"}
    return {"complete": render(complete, fixture.refs, **common),
            "partial": render(partial, fixture.refs, **common),
            "corrected": render(corrected, fixture.refs, correction={"supersedes": "synthetic-edition", "reason": "synthetic correction"}, **dict(common, release_id="synthetic-revision"))}


class RenderTests(unittest.TestCase):
    def test_golden_bytes(self):
        for name, outputs in cases().items():
            for kind, actual in outputs.items():
                with self.subTest(case=name, kind=kind):
                    self.assertEqual(actual, (ROOT / "tests/golden/render" / f"{name}.{kind}").read_bytes())
                    self.assertEqual(actual, cases()[name][kind])

    def test_complete_partial_and_correction(self):
        outputs = cases()
        full = json.loads(outputs["complete"]["json"])
        partial = json.loads(outputs["partial"]["json"])
        revised = json.loads(outputs["corrected"]["json"])
        self.assertEqual(full["series"], "MAD-experimental-2")
        self.assertTrue(full["synthetic_test"])
        self.assertEqual(full["score_display"], 90)
        self.assertIsNone(partial["score"])
        self.assertEqual(partial["coverage"], {"eligible": 1, "target": 2})
        self.assertEqual(partial["domains"][1]["reason"], "missing_input")
        self.assertEqual(revised["correction"]["supersedes"], "synthetic-edition")
        self.assertIn("not a probability", full["limitations"][1])
        self.assertEqual(full["concurrence"], "N/A")
        self.assertIn("financialresearch.gov", full["domains"][1]["source_url"])
        self.assertIn("excluded_weeks", full["domains"][0]["reference"])
        self.assertIn(b"## Domains", outputs["complete"]["markdown"])

    def test_safe_text_and_rounding_independent_of_breadth(self):
        f = test_composite.CompositeTests(); f.setUp()
        edition = f.edition(6, 4, None)
        domain = replace(edition.domains[0], percentile=Fraction(179, 2))
        edition = replace(edition, domains=(domain, edition.domains[1]), breadth=0)
        doc = report(edition, f.refs, release_id="=1+1", manifest_ref="<script>|test")
        self.assertEqual(doc["domains"][0]["percentile_display"], 90)
        self.assertEqual(doc["breadth"], 0)
        self.assertEqual(_round(Fraction(-1, 2)), -1)
        from mad_index.render.report import csv_bytes, markdown_bytes
        self.assertIn(b"'=1+1", csv_bytes(doc))
        md = markdown_bytes(doc)
        self.assertNotIn(b"<script>", md)
        self.assertIn(b"&lt;script&gt;", md)
        self.assertIn(b"\\|", md)

    def test_reference_mismatch_fails(self):
        f = test_composite.CompositeTests(); f.setUp()
        with self.assertRaises(ValueError):
            render(f.edition(6, 4, 4), {"CYB-01": f.refs["FIN-01"], "FIN-01": f.refs["FIN-01"]}, release_id="x", manifest_ref="y")

    def test_asof_with_retrospective_reference_warns(self):
        f = test_composite.CompositeTests(); f.setUp()
        edition = replace(f.edition(6, 4, 4), vintage="as-of")
        doc = report(edition, f.refs, release_id="synthetic", manifest_ref="manifest")
        self.assertIn("retrospective reference", doc["mixed_vintage_warning"])