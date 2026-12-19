import hashlib
import json
import tempfile
import unittest
from datetime import date, datetime, timezone
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from mad_index.collect.ofr import HEADER, compare_revisions, linked_snapshot, parse, valid_schema, weekly
from mad_index.registry import load_registry
from mad_index.store import Store


def csv_data(rows):
    return (",".join(HEADER) + "\n" + "".join(day + "," + value + "," + ",".join(["0"] * 8) + "\n" for day, value in rows)).encode()


def snapshot(data, seen="2025-01-20T12:00:00+00:00", identifier=1):
    return linked_snapshot(data, {"source_id": "ofr_fsi", "status": "ok", "retrieval_id": identifier,
                                  "sha256": hashlib.sha256(data).hexdigest(), "length": len(data),
                                  "first_seen_at": seen, "source_release_at": None})


class OFRTests(unittest.TestCase):
    def setUp(self):
        self.calendar = json.loads(Path("methodology/experimental-2.yaml").read_text())["calendar"]
        self.rows = [("2024-01-08", "-1.000000000000000001"), ("2024-01-09", "0"),
                     ("2024-01-10", "1"), ("2024-01-11", "2"), ("2024-01-12", "3")]

    def test_signed_exact_mean_and_outside_week(self):
        data = csv_data(self.rows + [("2024-01-16", "5")])
        result = weekly(snapshot(data), self.calendar, date(2024, 1, 8))
        self.assertTrue(result["eligible"])
        self.assertEqual(result["mean"], sum(map(lambda row: Fraction(Decimal(row[1])), self.rows), Fraction()) / 5)
        self.assertEqual(len(result["expected"]), 5)
        self.assertTrue(valid_schema(data))

    def test_holiday_and_extra_closure_rows(self):
        data = csv_data([("2025-01-06", "1"), ("2025-01-07", "2"), ("2025-01-08", "3"),
                         ("2025-01-09", "99"), ("2025-01-10", "4")])
        result = weekly(snapshot(data), self.calendar, date(2025, 1, 6))
        self.assertEqual(result["mean"], Fraction(5, 2))
        self.assertEqual(result["excluded"], {date(2025, 1, 9): Decimal(99)})

    def test_missing_and_no_sessions(self):
        result = weekly(snapshot(csv_data(self.rows[:-1])), self.calendar, date(2024, 1, 8))
        self.assertEqual(result["missing"], [date(2024, 1, 12)])
        calendar = dict(self.calendar, full_closures=[f"2024-01-{n:02}" for n in range(8, 13)])
        self.assertEqual(weekly(snapshot(csv_data(self.rows)), calendar, date(2024, 1, 8))["reason"], "no_sessions")

    def test_calendar_range_and_validation(self):
        snap = snapshot(csv_data(self.rows))
        with self.assertRaises(ValueError):
            weekly(snap, self.calendar, date(2026, 12, 28))
        with self.assertRaises(ValueError):
            weekly(snap, dict(self.calendar, full_closures=["2024-01-13"]), date(2024, 1, 8))

    def test_late_revision_and_first_seen_cutoff(self):
        old = snapshot(csv_data(self.rows), "2024-01-15T12:00:00+00:00")
        new = snapshot(csv_data(self.rows[:-1] + [("2024-01-12", "9")]), "2024-01-20T12:00:00+00:00", 2)
        self.assertEqual(compare_revisions(old, new)["changed"], [date(2024, 1, 12)])
        cutoff = datetime(2024, 1, 19, 18, tzinfo=timezone.utc)
        self.assertEqual(weekly(new, self.calendar, date(2024, 1, 8), cutoff=cutoff, vintage="as-of")["reason"], "not_available_at_cutoff")
        self.assertTrue(weekly(old, self.calendar, date(2024, 1, 8), cutoff=cutoff, vintage="as-of")["eligible"])

    def test_future_observations_and_incomplete_week(self):
        data = csv_data(self.rows)
        with self.assertRaises(ValueError):
            snapshot(data, "2024-01-11T12:00:00+00:00")
        partial = snapshot(data, "2024-01-12T12:00:00+00:00")
        result = weekly(partial, self.calendar, date(2024, 1, 8))
        self.assertEqual(result["reason"], "week_not_complete")
        late = weekly(partial, self.calendar, date(2024, 1, 8),
                      cutoff=datetime(2024, 1, 11, tzinfo=timezone.utc), vintage="as-of")
        self.assertEqual(late["reason"], "not_available_at_cutoff")
        self.assertEqual(late["excluded"], {})
        self.assertEqual(late["missing"], [])
        self.assertEqual(late["retrieval_id"], 1)

    def test_actual_store_record(self):
        source = next(s for s in load_registry("sources/registry.yaml")["sources"] if s["source_id"] == "ofr_fsi")
        data = csv_data(self.rows)
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "blobs", Path(tmp) / "history" / "records.db")
            try:
                identifier = store.record(source, data, run_id="test", source_version="1", config_hash="a" * 64,
                                          retrieved_at=datetime(2024, 1, 15, tzinfo=timezone.utc),
                                          source_release_at=None, schema="synthetic", validator=valid_schema,
                                          request=source["endpoint"])
                record = store.records()[0]
                parsed = linked_snapshot(store.read(source, record["sha256"]), record)
                self.assertEqual(parsed["retrieval_id"], identifier)
                self.assertTrue(weekly(parsed, self.calendar, date(2024, 1, 8))["eligible"])
            finally:
                store.close()

    def test_invalid_inputs_and_failed_retrieval(self):
        for data in [b"", csv_data([]), csv_data(self.rows).replace(b"OFR FSI", b"OtherFSI"),
                     csv_data(self.rows).replace(b",0,0,", b",NaN,0,", 1), csv_data(self.rows + self.rows[:1])]:
            self.assertFalse(valid_schema(data))
        with self.assertRaises(ValueError):
            parse(csv_data(self.rows), unit="percent")
        data = csv_data(self.rows)
        with self.assertRaises(ValueError):
            linked_snapshot(data, {"status": "failed"})


if __name__ == "__main__":
    unittest.main()
