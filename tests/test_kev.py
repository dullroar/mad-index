"""Synthetic KEV parsing, provenance and cutoff cases."""
import copy
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mad_index.collect.kev import compare_catalogs, observations, parse_catalog, valid_catalog, weekly_count
from mad_index.registry import load_registry
from mad_index.store import Store


def data(entries, release="2025-01-24T12:00:00Z"):
    return json.dumps({"title": "synthetic", "catalogVersion": "1", "dateReleased": release, "count": len(entries), "vulnerabilities": entries}).encode()


def entry(n, day, **extra):
    return {"cveID": f"CVE-2025-{n:04d}", "dateAdded": day, **extra}


def record(payload, first="2025-01-24T13:00:00+00:00"):
    return {"retrieval_id": 1, "source_id": "cisa_kev", "status": "ok", "sha256": hashlib.sha256(payload).hexdigest(), "length": len(payload), "first_seen_at": first, "source_release_at": "2025-01-24T12:00:00+00:00"}


class KevTests(unittest.TestCase):
    def setUp(self):
        self.payload = data([entry(1, "2025-01-06"), entry(2, "2025-01-08", forensicTriage="synthetic"), entry(3, "2025-01-20")])
        self.record = record(self.payload)

    def test_two_additions_outside_and_quiet_week(self):
        obs = observations(self.payload, self.record, snapshot_mode="current", vintage="as-of", cutoff="2025-01-24T18:00:00Z")
        kw = dict(coverage_start=date(2025, 1, 1), coverage_end=date(2025, 1, 24))
        self.assertEqual(weekly_count(obs, date(2025, 1, 6), date(2025, 1, 13), **kw), 2)
        self.assertEqual(weekly_count(obs, date(2025, 1, 13), date(2025, 1, 20), **kw), 0)
        with self.assertRaises(ValueError):
            weekly_count(obs, date(2024, 12, 30), date(2025, 1, 6), **kw)
        with self.assertRaises(ValueError):
            weekly_count(obs, date(2025, 1, 20), date(2025, 1, 27), coverage_start=date(2025, 1, 1), coverage_end=date(2025, 2, 1))
        with self.assertRaises(ValueError):
            weekly_count(obs, date(2025, 1, 7), date(2025, 1, 14), **kw)

    def test_schema_drift_and_partial_rejected(self):
        for bad in (b"", b"{}", b"{", data([]), data([entry(1, "2025-1-06")]), data([entry(1, "2025-02-30")]), data([entry(1, "2025-01-25")]), data([entry(1, "2025-01-06"), entry(1, "2025-01-06")]), data([{"cveID": "invalid", "dateAdded": "2025-01-06"}]), data([entry(1, "2025-01-06")], "2025-01-24T12:00:00")):
            with self.subTest(bad=bad):
                self.assertFalse(valid_catalog(bad))
                with self.assertRaises(ValueError):
                    parse_catalog(bad)
        doc = json.loads(self.payload)
        doc["count"] += 1
        self.assertFalse(valid_catalog(json.dumps(doc).encode()))
        self.assertFalse(valid_catalog(b'{"count":1,"count":1}'))

    def test_archive_comparison_and_correction(self):
        old = parse_catalog(data([entry(1, "2025-01-06", note="old"), entry(4, "2025-01-07")]))
        new = parse_catalog(data([entry(1, "2025-01-08", note="new"), entry(2, "2025-01-08")]))
        changes = compare_catalogs(old, new)
        self.assertEqual(changes, {"added": ["CVE-2025-0002"], "removed": ["CVE-2025-0004"], "revised": ["CVE-2025-0001"], "date_corrected": ["CVE-2025-0001"]})
        obs = observations(self.payload, self.record, snapshot_mode="archive", vintage="retrospective")
        self.assertEqual(len(observations(self.payload, self.record, snapshot_mode="archive", vintage="as-of", cutoff=datetime(2025, 1, 24, 18, tzinfo=timezone.utc))), 3)
        self.assertEqual(obs[0].snapshot_mode, "archive")
        self.assertEqual(obs[0].retrieval_id, 1)
        self.assertEqual(obs[0].sha256, self.record["sha256"])

    def test_no_false_as_of_or_failed_retrieval(self):
        late = record(self.payload, "2025-01-25T00:00:00Z")
        with self.assertRaises(ValueError):
            observations(self.payload, late, snapshot_mode="current", vintage="as-of", cutoff="2025-01-24T18:00:00Z")
        self.assertEqual(observations(self.payload, late, snapshot_mode="current", vintage="retrospective")[0].vintage, "retrospective")
        for patch in ({"status": "failed"}, {"length": 1}, {"sha256": "0" * 64}, {"source_release_at": "2025-01-23T12:00:00Z"}):
            bad = dict(self.record, **patch)
            with self.assertRaises(ValueError):
                observations(self.payload, bad, snapshot_mode="current", vintage="retrospective")

    def test_store_validator_and_failed_records(self):
        source = next(x for x in load_registry(ROOT / "sources/registry.yaml")["sources"] if x["source_id"] == "cisa_kev")
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "blobs", Path(tmp) / "history.sqlite")
            args = dict(run_id="test", source_version="v1", config_hash="a" * 64, retrieved_at=datetime(2025, 1, 24, 13, tzinfo=timezone.utc), source_release_at=datetime(2025, 1, 24, 12, tzinfo=timezone.utc), schema="kev1", validator=valid_catalog, request="https://example.org/test")
            store.record(source, self.payload, **args)
            store.record(source, b"{}", **args)
            ok, failed = store.records()
            self.assertEqual(ok["status"], "ok")
            self.assertEqual(failed["status"], "failed")
            self.assertIsNone(failed["sha256"])
            self.assertEqual(len(observations(store.read(source, ok["sha256"]), ok, snapshot_mode="current", vintage="retrospective")), 3)
            store.close()
