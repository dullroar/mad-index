"""Synthetic end-to-end normalization through Store and source adapters."""
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mad_index.collect import kev, ofr
from mad_index.normalize.records import changes, load_snapshot, select_snapshot
from mad_index.registry import load_registry
from mad_index.store import Store

UTC = timezone.utc
HASH = "a" * 64


def kev_data(rows, release):
    return json.dumps({"title": "synthetic", "catalogVersion": "1", "dateReleased": release.isoformat(), "count": len(rows), "vulnerabilities": [{"cveID": key, "dateAdded": day} for key, day in rows]}).encode()


def ofr_data(rows):
    return (",".join(ofr.HEADER) + "\n" + "".join(day + "," + value + ",0,0,0,0,0,0,0,0\n" for day, value in rows)).encode()


class NormalizeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.tmp.name) / "blobs", Path(self.tmp.name) / "history.sqlite")
        self.sources = {x["source_id"]: x for x in load_registry(ROOT / "sources/registry.yaml")["sources"]}

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def add(self, sid, data, seen, release, validator):
        return self.store.record(self.sources[sid], data, run_id="synthetic", source_version="v1", config_hash=HASH, retrieved_at=seen, source_release_at=release, schema="v1", validator=validator, request="https://example.org/")

    def test_kev_revisions_retractions_and_asof_selection(self):
        early = datetime(2025, 1, 10, 12, tzinfo=UTC)
        late = datetime(2025, 1, 17, 12, tzinfo=UTC)
        a = kev_data([("CVE-2025-0001", "2025-01-06"), ("CVE-2025-0002", "2025-01-07")], early)
        b = kev_data([("CVE-2025-0001", "2025-01-08"), ("CVE-2025-0003", "2025-01-09")], late)
        ia = self.add("cisa_kev", a, early, early, kev.valid_catalog)
        ib = self.add("cisa_kev", b, late, late, kev.valid_catalog)
        old = load_snapshot(self.store, self.sources["cisa_kev"], ia, vintage="as-of", cutoff=early)
        recent = load_snapshot(self.store, self.sources["cisa_kev"], ib, vintage="retrospective")
        result = select_snapshot([old, recent], source_id="cisa_kev", config_hash=HASH, vintage="as-of", cutoff=early)
        self.assertEqual(result.snapshot, old)
        self.assertEqual([o.source_key for o in old.observations], ["CVE-2025-0001", "CVE-2025-0002"])
        events = changes(old, recent)
        self.assertEqual([o.change for o in events], ["revised", "retracted", "added"])
        self.assertIsNone(events[1].value)
        self.assertEqual((events[1].quality, events[1].reason), ("missing", "retracted_from_snapshot"))
        self.assertEqual(events[1].previous_retrieval_id, ia)
        self.assertEqual(old.observations[0].observed_date.isoformat(), "2025-01-06")
        with self.assertRaises(ValueError):
            load_snapshot(self.store, self.sources["cisa_kev"], ib, vintage="as-of", cutoff=early)

    def test_ofr_exact_value_provisional_and_retro(self):
        seen = datetime(2025, 1, 10, 12, tzinfo=UTC)
        payload = ofr_data([("2025-01-06", "-1.234567890123456789")])
        rid = self.add("ofr_fsi", payload, seen, None, ofr.valid_schema)
        snap = load_snapshot(self.store, self.sources["ofr_fsi"], rid, vintage="retrospective", quality="provisional_valid", reason="source provisional")
        item = snap.observations[0]
        self.assertEqual(item.value, Decimal("-1.234567890123456789"))
        self.assertEqual((item.source_key, item.unit, item.first_seen_at), ("2025-01-06", "fsi-index", seen))
        self.assertIsNone(item.source_release_at)
        self.assertEqual(select_snapshot([snap], source_id="ofr_fsi", config_hash=HASH, vintage="retrospective").quality, "provisional_valid")
        with self.assertRaises(ValueError):
            load_snapshot(self.store, self.sources["ofr_fsi"], rid, vintage="retrospective", quality="provisional_valid")

    def test_missing_failed_and_wrong_link(self):
        seen = datetime(2025, 1, 10, 12, tzinfo=UTC)
        rid = self.add("ofr_fsi", b"invalid", seen, None, ofr.valid_schema)
        self.assertEqual(select_snapshot([], source_id="ofr_fsi", config_hash=HASH, vintage="as-of", cutoff=seen).reason, "no_eligible_snapshot")
        with self.assertRaises(ValueError):
            load_snapshot(self.store, self.sources["ofr_fsi"], rid, vintage="retrospective")
        payload = ofr_data([("2025-01-06", "0")])
        rid = self.add("ofr_fsi", payload, seen, None, ofr.valid_schema)
        with self.assertRaises(ValueError):
            load_snapshot(self.store, self.sources["cisa_kev"], rid, vintage="retrospective")
        record = self.store.records()[-1]
        path = self.store._path("ofr_fsi", record["sha256"])
        path.write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            load_snapshot(self.store, self.sources["ofr_fsi"], rid, vintage="retrospective")

    def test_whole_snapshot_latest_and_missing_version(self):
        a = datetime(2025, 1, 10, 12, tzinfo=UTC)
        b = datetime(2025, 1, 17, 12, tzinfo=UTC)
        old_id = self.add("ofr_fsi", ofr_data([("2025-01-06", "1")]), a, None, ofr.valid_schema)
        new_id = self.add("ofr_fsi", ofr_data([("2025-01-06", "2")]), b, None, ofr.valid_schema)
        old = load_snapshot(self.store, self.sources["ofr_fsi"], old_id, vintage="as-of", cutoff=b)
        new = load_snapshot(self.store, self.sources["ofr_fsi"], new_id, vintage="as-of", cutoff=b)
        chosen = select_snapshot([new, old], source_id="ofr_fsi", config_hash=HASH, vintage="as-of", cutoff=a)
        self.assertEqual(chosen.snapshot.observations[0].value, Decimal("1"))
        self.assertEqual(select_snapshot([old, new], source_id="ofr_fsi", config_hash=HASH, vintage="as-of", cutoff=b).snapshot, new)
        self.assertEqual(select_snapshot([old], source_id="ofr_fsi", config_hash="b" * 64, vintage="as-of", cutoff=b).quality, "missing")
        self.assertEqual(changes(old, new)[0].change, "revised")

    def test_kev_publisher_order_over_retrieval_order(self):
        current_release = datetime(2026, 12, 18, 19, tzinfo=UTC)
        old_release = datetime(2025, 1, 24, 15, tzinfo=UTC)
        first = datetime(2026, 12, 19, 16, 8, 42, tzinfo=UTC)
        second = datetime(2026, 12, 19, 16, 8, 43, tzinfo=UTC)
        current_id = self.add("cisa_kev", kev_data([("CVE-2025-0001", "2025-01-06"), ("CVE-2025-0002", "2025-01-07")], current_release), first, current_release, kev.valid_catalog)
        archive_id = self.add("cisa_kev", kev_data([("CVE-2025-0001", "2025-01-06")], old_release), second, old_release, kev.valid_catalog)
        current = load_snapshot(self.store, self.sources["cisa_kev"], current_id, vintage="retrospective", snapshot_mode="current")
        archive = load_snapshot(self.store, self.sources["cisa_kev"], archive_id, vintage="retrospective", snapshot_mode="archive")
        selected = select_snapshot([archive, current], source_id="cisa_kev", config_hash=HASH, vintage="retrospective")
        self.assertEqual(selected.snapshot, current)
        self.assertEqual((archive.snapshot_mode, archive.observations[0].snapshot_mode), ("archive", "archive"))
        self.assertEqual(changes(archive, current)[0].change, "added")
        with self.assertRaises(ValueError):
            changes(current, archive)
    def test_same_release_later_receipts_and_revision(self):
        release = datetime(2025, 1, 10, 12, tzinfo=UTC)
        first = datetime(2025, 1, 10, 13, tzinfo=UTC)
        second = datetime(2025, 1, 10, 14, tzinfo=UTC)
        third = datetime(2025, 1, 10, 15, tzinfo=UTC)
        data = kev_data([("CVE-2025-0001", "2025-01-06")], release)
        revised = kev_data([("CVE-2025-0001", "2025-01-07")], release)
        ids = [self.add("cisa_kev", payload, seen, release, kev.valid_catalog) for payload, seen in ((data, first), (data, second), (revised, third))]
        a, b, c = [load_snapshot(self.store, self.sources["cisa_kev"], rid, vintage="retrospective") for rid in ids]
        self.assertEqual(changes(a, b), ())
        self.assertEqual(changes(b, c)[0].change, "revised")
        with self.assertRaises(ValueError):
            changes(c, b)