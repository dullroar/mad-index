"""Synthetic scoped normalization and evidence checks."""
from dataclasses import replace
from datetime import date, datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mad_index.collect import ioda_bgp, stb_rail, ucdp_ged
from mad_index.collect.weekly_evidence import WeeklyMeasurement
from mad_index.normalize.records import load_snapshot, select_snapshot, changes
from mad_index.normalize.weekly import aggregate, validate_scoped_week
from mad_index.registry import load_registry
from mad_index.store import Store
from test_ioda_bgp import bundle as bgp_bundle
from test_stb_rail import bundle as rail_bundle, row
from test_ucdp_ged import archive as ged_archive, row as ged_row

ROOT = Path(__file__).resolve().parents[1]
HASH = "a" * 64
SEEN = datetime(2026, 1, 2, tzinfo=timezone.utc)


class ScopedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.tmp.name) / "blobs", Path(self.tmp.name) / "history")
        self.sources = {x["source_id"]: x for x in load_registry(ROOT / "sources/experimental-6.yaml")["sources"]}

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def load(self, sid, payload, version, validator):
        source = self.sources[sid]
        rid = self.store.record(source, payload, run_id="synthetic", source_version=version, config_hash=HASH, retrieved_at=SEEN, source_release_at=None, schema="test", validator=validator, request="https://example.org")
        return load_snapshot(self.store, source, rid, vintage="retrospective", snapshot_mode="archive")

    def week(self, sid, metric, snap):
        selected = select_snapshot([snap], source_id=sid, config_hash=HASH, vintage="retrospective")
        return aggregate(selected, metric, date(2023, 1, 2), evaluated_at=SEEN, config_hash=HASH)

    def test_rail_store_and_revision(self):
        data = rail_bundle([row(date(2023, 1, 6), c) for c in stb_rail.CARRIERS])
        snap = self.load("stb_rail", data, "STB-EP724-system-dwell-v1", stb_rail.valid_schema)
        w = self.week("stb_rail", "LOG-STB-01", snap)
        with self.assertRaises(ValueError):
            self.week("stb_rail", "LOG-STB-01", replace(snap, latest_page_receipt=datetime(2025, 12, 26, tzinfo=timezone.utc)))
        self.assertEqual((w.valid_count, w.coverage_start), (4, date(2022, 12, 31)))
        validate_scoped_week(w)
        with self.assertRaises(ValueError):
            validate_scoped_week(replace(w, valid_count=3))
        for altered in (replace(w, source_version="wrong"), replace(w, coverage_start=w.start), replace(w, value=True), replace(w, first_seen_at=datetime(2025, 12, 26, tzinfo=timezone.utc)), replace(w, reason="unexpected")):
            with self.assertRaises(ValueError):
                validate_scoped_week(altered)
        late = datetime(2026, 1, 3, tzinfo=timezone.utc)
        rid = self.store.record(self.sources["stb_rail"], rail_bundle([row(date(2023, 1, 6), c, "2") for c in stb_rail.CARRIERS]), run_id="synthetic", source_version="STB-EP724-system-dwell-v1", config_hash=HASH, retrieved_at=late, source_release_at=None, schema="test", validator=stb_rail.valid_schema, request="https://example.org")
        newer = load_snapshot(self.store, self.sources["stb_rail"], rid, vintage="retrospective", snapshot_mode="archive")
        self.assertEqual(changes(snap, newer)[0].change, "revised")
        cutoff = datetime(2023, 1, 13, 18, tzinfo=timezone.utc)
        selection = select_snapshot([snap], source_id="stb_rail", config_hash=HASH, vintage="as-of", cutoff=cutoff)
        self.assertEqual(selection.reason, "stb_rail_as_of_unqualified")
        self.assertIsNone(aggregate(selection, "LOG-STB-01", date(2023, 1, 2), evaluated_at=SEEN, config_hash=HASH).value)

    def test_network_store(self):
        snap = self.load("ioda_bgp", bgp_bundle(), "IODA-BGP-visibility-v1", ioda_bgp.valid_schema)
        w = self.week("ioda_bgp", "NET-BGP-VIS-01", snap)
        self.assertEqual(w.valid_count, 839)
        validate_scoped_week(w)
        with self.assertRaises(ValueError):
            validate_scoped_week(replace(w, diagnostics=()))
        with self.assertRaises(ValueError):
            validate_scoped_week(replace(w, value=float(w.value)))

    def test_ucdp_boundary(self):
        data = ged_archive([ged_row(1, "2023-01-02")])
        self.assertFalse(ucdp_ged.valid_schema(data))
        with patch.object(ucdp_ged, "parse_weekly", side_effect=lambda blob: ucdp_ged._parse(blob, expected_rows=1, expected_years={2023})):
            snap = self.load("ucdp_ged", data, "UCDP-GED-26.1", lambda _: True)
        w = self.week("ucdp_ged", "GEO-UCDP-WEEK-01", snap)
        self.assertEqual(w.value, 1)
        with self.assertRaises(ValueError):
            self.week("ucdp_ged", "GEO-UCDP-WEEK-01", replace(snap, latest_page_receipt=SEEN))
        with self.assertRaises(ValueError):
            validate_scoped_week(replace(w, first_seen_at=datetime(2025, 12, 31, tzinfo=timezone.utc)))
