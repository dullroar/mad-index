"""Synthetic checks for provisional Candidate placement and coverage."""
import csv
from datetime import date
import io
import unittest

from mad_index.collect.ucdp_ged import FIELDS
from scripts.provisional_ucdp import weekly, REFERENCE, HOLDOUT


def row(ident, start, end=None, precision="1"):
    data = dict.fromkeys(FIELDS, "")
    data.update(id=str(ident), year=start[:4], code_status="Clear", type_of_violence="1",
                date_prec=precision, date_start=start + " 00:00:00.000",
                date_end=(end or start) + " 00:00:00.000")
    return data


def csv_bytes(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


class ProvisionalTests(unittest.TestCase):
    def test_placement_threshold_zero_and_missing(self):
        rows = [row(i, "2023-01-03") for i in range(1, 5)] + [row(5, "2023-01-08", "2023-01-09", "2")]
        snapshots = dict.fromkeys(REFERENCE)
        snapshots["23.01.23.12"] = csv_bytes(rows)
        weeks = weekly(snapshots, start=date(2023, 1, 2), end=date(2023, 1, 23), period="reference")
        self.assertEqual((weeks[0]["value"], weeks[0]["cross_week_overlap_count"]), (4, 1))
        self.assertEqual(weeks[1]["reason"], "temporal_coverage_below_80_percent")
        self.assertEqual(weeks[2]["value"], 0)
        self.assertTrue(weeks[2]["provisional"])
        missing = weekly(dict.fromkeys(HOLDOUT), start=date(2026, 10, 19), end=date(2026, 11, 2), period="holdout")
        self.assertEqual([w["reason"] for w in missing], ["source_period_unavailable"] * 2)

    def test_overlapping_release_ids_dedup_or_reject_conflict(self):
        event = row(1, "2026-09-30", "2026-10-01", "2")
        sources = {"26.01.26.09": csv_bytes([event]), "26.0.10": csv_bytes([event])}
        weeks = weekly(sources, start=date(2026, 9, 28), end=date(2026, 10, 5), period="holdout")
        self.assertEqual(weeks[0]["value"], 1)
        changed = dict(event, type_of_violence="2", date_end="2026-10-05 00:00:00.000")
        sources["26.0.10"] = csv_bytes([changed])
        weeks = weekly(sources, start=date(2026, 9, 28), end=date(2026, 10, 12), period="holdout")
        self.assertEqual([w["revision_count"] for w in weeks], [1, 1])
        self.assertEqual(weeks[0]["revisions"][0]["changed_fields"], ("date_end", "type_of_violence"))
        self.assertEqual(weeks[1]["cross_week_overlap_count"], 1)
        sources["26.0.10"] = csv_bytes([changed, changed])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            weekly(sources, start=date(2026, 9, 28), end=date(2026, 10, 5), period="holdout")

    def test_unknown_precision_and_status(self):
        uncertain = row(2, "2024-01-07", "2024-01-08", "0")
        check = dict(row(3, "2024-01-03"), code_status="Check dyad")
        sources = dict.fromkeys(REFERENCE)
        sources["24.01.24.12"] = csv_bytes([uncertain, check])
        weeks = weekly(sources, start=date(2024, 1, 1), end=date(2024, 1, 15), period="reference")
        self.assertEqual([w["reason"] for w in weeks], ["undocumented_date_precision"] * 2)
        self.assertEqual([w["unknown_precision_count"] for w in weeks], [1, 1])
        self.assertEqual(weeks[0]["check_status_count"], 1)
        self.assertEqual(weeks[0]["contained"], 1)
        sources["24.01.24.12"] = csv_bytes([dict(check, code_status="unknown")])
        with self.assertRaises(ValueError):
            weekly(sources, start=date(2024, 1, 1), end=date(2024, 1, 8), period="reference")

    def test_cutoff_and_schema(self):
        sources = {key: csv_bytes([]) for key in HOLDOUT}
        weeks = weekly(sources, start=date(2026, 10, 19), end=date(2026, 11, 2), period="holdout")
        self.assertEqual(weeks[0]["value"], 0)
        self.assertTrue(weeks[0]["provisional"])
        self.assertIsNone(weeks[1]["value"])
        sources["26.0.10"] = b"id\n1\n"
        with self.assertRaisesRegex(ValueError, "schema"):
            weekly(sources, start=date(2026, 10, 19), end=date(2026, 10, 26), period="holdout")


if __name__ == "__main__":
    unittest.main()
