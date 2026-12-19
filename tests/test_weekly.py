import json
import unittest
from dataclasses import replace
from datetime import date, datetime, timezone
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from mad_index.normalize.records import Observation, Selection, Snapshot
from mad_index.normalize.weekly import aggregate
from mad_index.normalize.weeks import bounds

UTC = timezone.utc
CONFIG = "a" * 64
SEEN = datetime(2025, 1, 20, tzinfo=UTC)


def selection(source, rows, *, quality="valid", reason=None):
    release = datetime(2025, 1, 19, tzinfo=UTC)
    common = dict(source_id=source, retrieval_id=1, sha256="b" * 64, config_hash=CONFIG,
                  source_version="1", snapshot_mode="current", source_release_at=release,
                  first_seen_at=SEEN, quality=quality, reason=reason)
    unit = "cve-count" if source == "cisa_kev" else "fsi-index"
    observations = tuple(Observation(source_key=k, observed_date=d, value=v, unit=unit, **common) for k, d, v in rows)
    snap = Snapshot(vintage="retrospective", observations=observations, **common)
    return Selection(snap, quality, reason, "retrospective", None)


class WeeklyTests(unittest.TestCase):
    def setUp(self):
        self.calendar = json.loads(Path("methodology/experimental-2.yaml").read_text())["calendar"]
        self.evaluated = datetime(2025, 1, 21, tzinfo=UTC)

    def test_iso_rollover_and_partial(self):
        end, cutoff = bounds(date(2024, 12, 30), self.evaluated)
        self.assertEqual(end, date(2025, 1, 6))
        self.assertEqual(cutoff, datetime(2025, 1, 10, 18, tzinfo=UTC))
        with self.assertRaises(ValueError):
            bounds(date(2025, 1, 20), self.evaluated)

    def test_kev_boundaries_zero_and_missing(self):
        snap = selection("cisa_kev", [("CVE-2025-1000", date(2025, 1, 6), 1), ("CVE-2025-1001", date(2025, 1, 13), 1)])
        args = dict(evaluated_at=self.evaluated, config_hash=CONFIG, coverage_start=date(2025, 1, 1), coverage_end=date(2025, 1, 19))
        value = aggregate(snap, "CYB-01", date(2025, 1, 6), **args)
        self.assertEqual(value.value, 1)
        self.assertEqual(aggregate(snap, "CYB-01", date(2024, 12, 23), **args).reason, "coverage_unverified")
        quiet = aggregate(snap, "CYB-01", date(2024, 12, 30), **dict(args, coverage_start=date(2024, 12, 1)))
        self.assertEqual(quiet.value, 0)
        missing = Selection(None, "missing", "failed_retrieval", "retrospective", None)
        self.assertIsNone(aggregate(missing, "CYB-01", date(2025, 1, 6), **args).value)

    def test_fin_holiday_missing_and_provisional(self):
        rows = [(d.isoformat(), d, Decimal(v)) for d, v in [(date(2025, 1, 6), "-1"), (date(2025, 1, 7), "0"), (date(2025, 1, 8), "1"), (date(2025, 1, 9), "9"), (date(2025, 1, 10), "2")]]
        snap = selection("ofr_fsi", rows, quality="provisional_valid", reason="review")
        args = dict(evaluated_at=self.evaluated, config_hash=CONFIG, calendar=self.calendar)
        result = aggregate(snap, "FIN-01", date(2025, 1, 6), **args)
        self.assertEqual(result.value, Fraction(1, 2))
        self.assertEqual(result.quality, "provisional_valid")
        self.assertEqual(result.excluded, ((date(2025, 1, 9), Decimal(9)),))
        incomplete = selection("ofr_fsi", rows[:-1])
        result = aggregate(incomplete, "FIN-01", date(2025, 1, 6), **args)
        self.assertEqual((result.value, result.reason, result.valid_count), (None, "missing_sessions", 3))
        self.assertEqual(result.missing_dates, (date(2025, 1, 10),))

    def test_duplicate_and_mixed_provenance_rejected(self):
        snap = selection("cisa_kev", [("CVE-2025-1000", date(2025, 1, 6), 1)])
        row = snap.snapshot.observations[0]
        args = dict(evaluated_at=self.evaluated, config_hash=CONFIG, coverage_start=date(2025, 1, 1), coverage_end=date(2025, 1, 19))
        for extra in (row, replace(row, source_version="2")):
            bad = replace(snap, snapshot=replace(snap.snapshot, observations=(row, extra)))
            with self.assertRaises(ValueError):
                aggregate(bad, "CYB-01", date(2025, 1, 6), **args)

    def test_asof_cutoff_and_provenance(self):
        cutoff = datetime(2025, 1, 17, 18, tzinfo=UTC)
        source = selection("cisa_kev", [("CVE-2025-1000", date(2025, 1, 6), 1)])
        snapshot = replace(source.snapshot, vintage="as-of", first_seen_at=datetime(2025, 1, 16, tzinfo=UTC),
                           source_release_at=datetime(2025, 1, 15, tzinfo=UTC))
        row = replace(snapshot.observations[0], first_seen_at=snapshot.first_seen_at, source_release_at=snapshot.source_release_at)
        selected = Selection(replace(snapshot, observations=(row,)), "valid", None, "as-of", cutoff)
        args = dict(config_hash=CONFIG, coverage_start=date(2025, 1, 1), coverage_end=date(2025, 1, 15))
        early = aggregate(selected, "CYB-01", date(2025, 1, 6), evaluated_at=datetime(2025, 1, 17, 17, tzinfo=UTC), **args)
        self.assertEqual(early.reason, "cutoff_not_reached")
        result = aggregate(selected, "CYB-01", date(2025, 1, 6), evaluated_at=cutoff, **args)
        self.assertEqual(result.value, 1)
        self.assertEqual(result.first_seen_at, snapshot.first_seen_at)
        self.assertEqual(result.coverage_end, date(2025, 1, 15))
        with self.assertRaises(ValueError):
            aggregate(Selection(None, "missing", "missing", "retrospective", None), "CYB-01", date(2025, 1, 6), evaluated_at=self.evaluated, config_hash="bad")


if __name__ == "__main__":
    unittest.main()
