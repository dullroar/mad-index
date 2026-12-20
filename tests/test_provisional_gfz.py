"""Synthetic GFZ WDC parsing and weekly aggregation tests."""
from datetime import date, timedelta
import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "provisional_gfz.py"
spec = importlib.util.spec_from_file_location("provisional_gfz", SCRIPT)
gfz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gfz)


def record(day, values):
    return f"{day.year % 100:2d}{day.month:2d}{day.day:2d}{1:4d}{1:2d}" + "".join(f"{v:2d}" for v in values) + " " * 34


def data(rows):
    return ("".join("# synthetic\n" for _ in range(10)) + "\n".join(rows) + "\n").encode("ascii")


class ProvisionalTests(unittest.TestCase):
    def test_threshold_and_monday_boundaries(self):
        start = date(2023, 1, 2)
        rows = [record(start + timedelta(days=i), [67, 70, 73, 0, 3, 7, 87, 90]) for i in range(7)]
        parsed = gfz.parse_wdc(data(rows), 2023)
        week, = gfz.weekly(parsed, start, start + timedelta(days=7))
        self.assertEqual((week["value"], week["valid_count"], week["reason"]), (84, 56, None))
        self.assertEqual(len(gfz.weekly({}, *gfz.REFERENCE)), 156)
        self.assertEqual(len(gfz.weekly({}, *gfz.HOLDOUT)), 49)

    def test_missing_slot_and_missing_day(self):
        start = date(2023, 1, 2)
        rows = [record(start + timedelta(days=i), [-1] + [0] * 7) for i in range(6)]
        week, = gfz.weekly(gfz.parse_wdc(data(rows), 2023), start, start + timedelta(days=7))
        self.assertIsNone(week["value"])
        self.assertEqual((week["valid_count"], len(week["missing_dates"])), (42, 7))

    def test_reject_malformed_and_duplicates(self):
        day = date(2023, 1, 2)
        good = record(day, [0] * 8)
        for payload in (b"# short\n", data([good[:20]]), data([good, good]), data([record(day, [1] * 8)]), data([record(date(2024, 1, 2), [0] * 8)])):
            with self.subTest(payload=payload[:30]), self.assertRaises(ValueError):
                gfz.parse_wdc(payload, 2023)
        with self.assertRaises(ValueError):
            gfz.weekly({}, day + timedelta(days=1), day + timedelta(days=7))

    def test_live_bounds_and_conflicts(self):
        day = date(2026, 12, 1)
        raw = (record(day, [0] * 8) + "\n").encode("ascii")
        live = gfz.parse_wdc(raw, 2026, mode="live", start=day, end=day + timedelta(days=1), as_of=day + timedelta(days=1))
        merged, provenance = gfz.merge_days(live, live)
        self.assertEqual(merged, live)
        self.assertEqual(provenance[day], ("archive", "live"))
        with self.assertRaises(ValueError):
            gfz.merge_days(live, {day: (3,) * 8})
        with self.assertRaises(ValueError):
            gfz.parse_wdc(raw, 2026, mode="live", start=day + timedelta(days=1), end=day + timedelta(days=2), as_of=day + timedelta(days=2))

    def test_receipt_day_is_excluded_at_either_record_width(self):
        day = date(2026, 12, 19)
        for width in (55, 62):
            raw = (record(day, [0] * 8) + "\n" + record(day + timedelta(days=1), [0] * 8)[:width] + "\n").encode("ascii")
            result = gfz.parse_wdc(raw, 2026, mode="live", start=day, end=day + timedelta(days=2), as_of=day + timedelta(days=1))
            self.assertEqual(set(result), {day})
        raw = (record(day, [0] * 8) + "\n" + record(day + timedelta(days=1), [0] * 8)[:55] + "\n").encode("ascii")
        with self.assertRaises(ValueError):
            gfz.parse_wdc(raw, 2026, mode="live", start=day, end=day + timedelta(days=2), as_of=day + timedelta(days=2))
