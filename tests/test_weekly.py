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
        snap = selection("cisa_kev", [("a", date(2025, 1, 6), 1), ("b", date(2025, 1, 13), 1)])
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

    def test_duplicate_and_mixed_provenance_rejected(self):
        snap = selection("cisa_kev", [("a", date(2025, 1, 6), 1)])
        row = snap.snapshot.observations[0]
        args = dict(evaluated_at=self.evaluated, config_hash=CONFIG, coverage_start=date(2025, 1, 1), coverage_end=date(2025, 1, 19))
        for extra in (row, replace(row, source_version="2")):
            bad = replace(snap, snapshot=replace(snap.snapshot, observations=(row, extra)))
            with self.assertRaises(ValueError):
                aggregate(bad, "CYB-01", date(2025, 1, 6), **args)


if __name__ == "__main__":
    unittest.main()
