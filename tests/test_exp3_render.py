"""Synthetic three-domain rendering and mapping checks."""
from dataclasses import replace
import json
import unittest

from mad_index.render.report import render
import test_exp3_scoring


class ExperimentalThreeRender(unittest.TestCase):
    def setUp(self):
        self.fixture = test_exp3_scoring.ExperimentalThreeScoring()
        self.fixture.setUp()

    def test_complete_and_partial(self):
        f = self.fixture
        for values, coverage in (((12, 12, 12), 3), ((12, 12, None), 2)):
            with self.subTest(values=values):
                output = render(f.edition(6, values), f.refs, release_id="=test", manifest_ref="<script>|test")
                doc = json.loads(output["json"])
                self.assertEqual(doc["schema_version"], 2)
                self.assertEqual(doc["series"], "MAD-experimental-3")
                self.assertEqual(doc["coverage"], {"eligible": coverage, "target": 3})
                kp = doc["domains"][2]
                self.assertEqual((kp["metric"], kp["expected_count"]), ("HAZ-KP-01", 56))
                self.assertEqual(kp["valid_count"], 56 if coverage == 3 else 0)
                self.assertIn("10.5880/Kp.0001", kp["attribution"])
                self.assertIn("10.1029/2020SW002641", kp["attribution"])
                self.assertIn("CC BY 4.0", kp["attribution"])
                self.assertIn(b"# MAD\\-experimental\\-3", output["markdown"])
                self.assertIn(b"&lt;script&gt;", output["markdown"])
                self.assertIn(b"'=test", output["csv"])
                self.assertEqual(doc["score"] is None, coverage == 2)
                if coverage == 2:
                    self.assertEqual(doc["bounds"]["lower"], {"numerator": 60, "denominator": 1})
                    self.assertEqual(doc["bounds"]["upper"], {"numerator": 280, "denominator": 3})
                self.assertTrue(any("not observed PNT or power loss" in x for x in doc["limitations"]))

    def test_invalid_roster_and_correction(self):
        f = self.fixture
        edition = f.edition(6, (12, 12, 12))
        bad = replace(edition.domains[2], metric="UNKNOWN")
        with self.assertRaises(ValueError):
            render(replace(edition, domains=edition.domains[:2] + (bad,)), f.refs, release_id="x", manifest_ref="y")
        output = render(edition, f.refs, release_id="x", manifest_ref="y", correction={"supersedes": "old", "reason": "fix | <test>"})
        self.assertIn(b"Correction", output["markdown"])
        self.assertIn(b"&lt;test&gt;", output["markdown"])
