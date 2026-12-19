"""Synthetic six-domain scoring and reporting integration."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import json
from pathlib import Path
import unittest

from mad_index.config import canonical_hash
from mad_index.normalize.weekly import ScopedWeekly, Weekly, validate_scoped_week
from mad_index.render.report import render
from mad_index.score.baseline import build_reference
from mad_index.score.composite import score

UTC = timezone.utc
START = date(2023, 1, 2)


class ExperimentalSixRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.method = json.loads(Path("methodology/experimental-6.yaml").read_text())
        cls.cfg = canonical_hash(cls.method)
        cls.metrics = [m["id"] for m in cls.method["metrics"]]
        cls.refs = {m: build_reference([cls.week(m, i, i) for i in range(5)], method=cls.method, metric=m,
                    synthetic_test=True, test_period=(START, START + timedelta(weeks=5))) for m in cls.metrics}

    @classmethod
    def week(cls, metric, index, n, missing=False):
        start = START + timedelta(weeks=index)
        end = start + timedelta(days=7)
        cutoff = datetime.combine(start + timedelta(days=11), datetime.min.time(), UTC) + timedelta(hours=18)
        spec = next(m for m in cls.method["metrics"] if m["id"] == metric)
        scoped = metric in cls.metrics[3:]
        value = n*3 if metric == "HAZ-KP-01" else n
        diagnostics, cov_start, cov_end = (), None, None
        expected, valid = (56, 56) if metric == "HAZ-KP-01" else (None, 0)
        version, mode = "v1", "current"
        if scoped:
            mode = "archive"
            if metric == "NET-BGP-VIS-01":
                version = "IODA-BGP-visibility-v1"
                diagnostics = tuple((f"{c}_{kind}_hours", 168 if kind == "eligible" else n) for c in ("CA", "DE", "JP", "KE", "BR") for kind in ("eligible", "shortfall"))
                expected, valid, value, cov_start, cov_end = 840, 840, Fraction(n, 168), start, end
            elif metric == "LOG-STB-01":
                version = "STB-EP724-system-dwell-v1"
                diagnostics = tuple((c, 1) for c in ("BNSF", "CSXT", "NS", "UP"))
                expected, valid, cov_start, cov_end = 4, 4, start-timedelta(days=2), start+timedelta(days=5)
            else:
                version = "UCDP-GED-26.1"
                diagnostics = (("contained", n), ("cross_week_overlap_count", 0))
                expected, valid, cov_start, cov_end = n, n, START, date(2025, 12, 29)
        if missing:
            value, diagnostics, cov_start, cov_end = None, (), None, None
            expected, valid = {"NET-BGP-VIS-01": 840, "LOG-STB-01": 4, "GEO-UCDP-WEEK-01": 0}.get(metric, expected), 0
        args = (metric, start, end, cutoff, "retrospective", spec["unit"], value, "missing" if missing else "valid", "missing_input" if missing else None,
                expected, valid, 1, "b"*64, cls.cfg, version, cls.method["calendar"]["id"] if metric == "FIN-01" else None,
                (), datetime(2026, 1, 1, tzinfo=UTC), datetime(2025, 12, 31, tzinfo=UTC) if metric == "CYB-01" else None,
                mode, (), cov_start, cov_end)
        week = ScopedWeekly(*args, diagnostics) if scoped else Weekly(*args)
        if scoped:
            validate_scoped_week(week)
        return week

    def test_complete_partial_and_scope(self):
        for missing in (False, True):
            weeks = [self.week(m, 6, 4, missing=missing and m == "GEO-UCDP-WEEK-01") for m in self.metrics]
            composite = score(self.method, weeks, self.refs, synthetic_test=True)
            outputs = render(composite, self.refs, release_id="=id", manifest_ref="<test>|x")
            doc = json.loads(outputs["json"])
            self.assertEqual((doc["schema_version"], doc["coverage"]["target"]), (3, 6))
            self.assertEqual(doc["coverage"]["eligible"], 5 if missing else 6)
            self.assertEqual(doc["concurrence_partial"], missing)
            self.assertEqual(doc["score"] is None, missing)
            self.assertIsNotNone(doc["bounds"]["lower"])
            self.assertIsNotNone(doc["bounds"]["upper"])
            self.assertEqual(doc["domains"][4]["provenance"]["coverage_start"], "2023-02-11")
            self.assertEqual(doc["domains"][4]["provenance"]["coverage_end"], "2023-02-18")
            self.assertIn("CC BY 4.0", doc["domains"][5]["attribution"])
            self.assertIn("Inspect reference ties", " ".join(doc["limitations"]))
            self.assertIn("2021-00162", doc["domains"][5]["attribution"])
            self.assertIn(b"Source diagnostics", outputs["markdown"])
            self.assertIn(b"&lt;test&gt;", outputs["markdown"])
            self.assertIn(b"'=id", outputs["csv"])

    def test_wrong_roster_fails(self):
        weeks = [self.week(m, 6, 4) for m in self.metrics]
        composite = score(self.method, weeks, self.refs, synthetic_test=True)
        bad = replace(composite.domains[-1], metric="UNKNOWN")
        with self.assertRaises(ValueError):
            render(replace(composite, domains=composite.domains[:-1] + (bad,)), self.refs, release_id="x", manifest_ref="y")
        scoped = composite.domains[-1]
        plain = Weekly(*(getattr(scoped.weekly, name) for name in Weekly.__dataclass_fields__))
        with self.assertRaises(ValueError):
            render(replace(composite, domains=composite.domains[:-1] + (replace(scoped, weekly=plain),)), self.refs, release_id="x", manifest_ref="y")
