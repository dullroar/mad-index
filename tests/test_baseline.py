"""Synthetic reference and exact-rank cases."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mad_index.config import canonical_hash
from mad_index.normalize.weekly import Weekly
from mad_index.score.baseline import build_reference, midrank


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.method = json.loads((ROOT / "methodology/experimental-2.yaml").read_text(encoding="utf-8"))
        self.cfg = canonical_hash(self.method)
        self.start = date(2023, 1, 2)

    def week(self, i, value, **kwargs):
        start = self.start + timedelta(days=7 * i)
        fields = dict(metric="CYB-01", start=start, end=start + timedelta(days=7), cutoff=datetime.combine(start + timedelta(days=11), datetime.min.time(), timezone.utc) + timedelta(hours=18), vintage="retrospective", unit="cve-count", value=value, quality="missing" if value is None else "valid", reason="missing_input" if value is None else None, expected_count=None, valid_count=0, retrieval_id=1, sha256="a" * 64, config_hash=self.cfg, source_version="v1", calendar_id=None, excluded=(), first_seen_at=datetime(2026, 1, 1, tzinfo=timezone.utc), source_release_at=datetime(2025, 12, 31, tzinfo=timezone.utc), snapshot_mode="current", missing_dates=(), coverage_start=None, coverage_end=None)
        fields.update(kwargs)
        return Weekly(**fields)

    def short(self, values):
        return build_reference([self.week(i, value) for i, value in enumerate(values)], method=self.method, metric="CYB-01", synthetic_test=True, test_period=(self.start, self.start + timedelta(weeks=len(values))))

    def test_midrank_exact_ties_and_extremes(self):
        ref = self.short([0, 1, 1, 4])
        self.assertEqual(midrank(1, ref), Fraction(50))
        self.assertEqual(midrank(5, ref), Fraction(100))
        self.assertEqual(midrank(-1, ref), Fraction(0))
        self.assertEqual(midrank(Fraction(1, 2), ref), Fraction(25))
        with self.assertRaises(ValueError):
            midrank(1.0, ref)

    def test_full_eligibility_and_gap_runs(self):
        weeks = [self.week(i, None if i in (4, 5, 9) else i % 4) for i in range(156)]
        ref = build_reference(weeks, method=self.method, metric="CYB-01")
        self.assertTrue(ref.eligible)
        manifest = json.loads(ref.manifest_bytes)
        self.assertEqual(len(manifest["eligible"]), 153)
        self.assertEqual([x["weeks"] for x in manifest["missing_runs"]], [2, 1])
        self.assertEqual(manifest["source_hashes"], ["a" * 64])
        self.assertEqual(manifest["missingness"]["longest_run_weeks"], 2)
        self.assertEqual(manifest["missingness"]["stress_related"], "not established; later validation required")
        self.assertEqual(manifest["excluded"][0]["retrieval_id"], 1)
        self.assertEqual(manifest["excluded"][0]["source_sha256"], "a" * 64)
        self.assertEqual((ref.metric, ref.config_hash, ref.method_version), ("CYB-01", self.cfg, self.method["version"]))
        self.assertEqual(ref.sha256, build_reference(list(reversed(weeks)), method=self.method, metric="CYB-01").sha256)

    def test_insufficient_constant_and_synthetic_marker(self):
        short = [self.week(i, i % 2 if i < 103 else None) for i in range(156)]
        ref = build_reference(short, method=self.method, metric="CYB-01")
        self.assertFalse(ref.eligible)
        self.assertIn("insufficient_weeks", ref.reason)
        self.assertIsNone(midrank(1, ref))
        constant = build_reference([self.week(i, 0) for i in range(156)], method=self.method, metric="CYB-01")
        self.assertFalse(constant.eligible)
        self.assertIn("no_variation", constant.reason)
        self.assertTrue(self.short([0, 1]).synthetic_test)
        with self.assertRaises(ValueError):
            build_reference([self.week(0, 0)], method=self.method, metric="CYB-01", test_period=(self.start, self.start + timedelta(weeks=1)))

    def test_rejects_roster_and_metadata_mismatches(self):
        weeks = [self.week(i, i % 2) for i in range(156)]
        cases = [weeks[:-1], weeks + [weeks[0]], [replace(weeks[0], start=self.start-timedelta(weeks=1))] + weeks[1:]]
        for field, value in (("config_hash", "b" * 64), ("metric", "FIN-01"), ("vintage", "as-of"), ("calendar_id", "unexpected"), ("sha256", "bad"), ("cutoff", datetime(2026, 1, 1, tzinfo=timezone.utc)), ("retrieval_id", None), ("first_seen_at", None)):
            cases.append([replace(weeks[0], **{field: value})] + weeks[1:])
        for case in cases:
            with self.subTest(case=case[0]), self.assertRaises(ValueError):
                build_reference(case, method=self.method, metric="CYB-01")

    def test_fin_exact_fraction_and_calendar(self):
        items = [self.week(i, Fraction(i, 3), metric="FIN-01", unit="fsi-index", calendar_id=self.method["calendar"]["id"]) for i in range(4)]
        ref = build_reference(items, method=self.method, metric="FIN-01", synthetic_test=True, test_period=(self.start, self.start + timedelta(weeks=4)))
        self.assertEqual(midrank(Fraction(1, 3), ref), Fraction(75, 2))
        with self.assertRaises(ValueError):
            build_reference([replace(items[0], calendar_id="bad")] + items[1:], method=self.method, metric="FIN-01", synthetic_test=True, test_period=(self.start, self.start + timedelta(weeks=4)))
