"""Synthetic finite shadow capture and deadline tests."""
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("provisional_shadow", ROOT / "scripts/provisional_shadow.py")
shadow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shadow)


def record(day, values):
    return (f"{day.year % 100:2d}{day.month:2d}{day.day:2d}{1:4d}{1:2d}" + "".join(f"{v:2d}" for v in values) + " " * 34).encode()


class ShadowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cutoff = shadow.FIRST
        self.now = self.cutoff - timedelta(minutes=10)
        self.identity = self.root / "identity.json"
        values = {name: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for name, path in shadow.IDENTITY_FILES.items()}
        raw = json.dumps(values, sort_keys=True).encode()
        self.identity.write_bytes(raw)
        self.sha = hashlib.sha256(raw).hexdigest()
        self.slots = self.root / "slots"
        self.slots.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def reader(self, url, destination, limit, timeout):
        if url == shadow.INPUTS[0][1]:
            return b"\n".join(record(date(2026, 12, 21) + timedelta(days=i), [70] * 8) for i in range(7)) + b"\n"
        if url == shadow.INPUTS[1][1]:
            return record(date(2027, 1, 1), [0] * 8)[:55] + b"\n"
        return b"synthetic workbook"

    def test_complete_and_single_claim(self):
        days = {date(2026, 12, 21) + timedelta(days=i): Fraction(i + 1) for i in range(7)}
        with patch.object(shadow.gpr, "parse_xls", return_value=days):
            result = shadow.capture(self.slots, self.cutoff, self.identity, self.sha, clock=lambda: self.now, reader=self.reader)
        self.assertEqual(result, "captured")
        status = json.loads((self.slots / "2027-01-01" / "status.json").read_bytes())
        self.assertEqual(status["sources"]["gfz_nowcast"]["value"], 168)
        self.assertEqual(status["sources"]["gfz_nowcast"]["origin"]["2026-12-21"], ["live_previous_month"])
        self.assertEqual(status["sources"]["gpr"]["value"], {"numerator": 4, "denominator": 1})
        self.assertEqual(len(status["attempts"]), 3)
        self.assertEqual(shadow.capture(self.slots, self.cutoff, self.identity, self.sha, clock=lambda: self.now, reader=self.reader), "already_claimed")

    def test_unneeded_month_failure_does_not_remove_complete_week(self):
        def reader(url, destination, limit, timeout):
            if url == shadow.INPUTS[1][1]:
                raise ValueError("source unavailable")
            return self.reader(url, destination, limit, timeout)
        days = {date(2026, 12, 21) + timedelta(days=i): Fraction(1) for i in range(7)}
        with patch.object(shadow.gpr, "parse_xls", return_value=days):
            shadow.capture(self.slots, self.cutoff, self.identity, self.sha, clock=lambda: self.now, reader=reader)
        status = json.loads((self.slots / "2027-01-01" / "status.json").read_bytes())
        self.assertEqual(status["attempts"][1]["status"], "failed")
        self.assertTrue(status["sources"]["gfz_nowcast"]["eligible"])

    def test_early_missed_and_invalid_identity(self):
        self.assertEqual(shadow.capture(self.slots, self.cutoff, self.identity, self.sha, clock=lambda: self.cutoff-timedelta(minutes=31), reader=self.reader), "not_started")
        self.assertEqual(shadow.capture(self.slots, self.cutoff, self.identity, self.sha, clock=lambda: self.cutoff, reader=self.reader), "missed")
        later = shadow.SLOTS[1]
        self.assertEqual(shadow.capture(self.slots, later, self.identity, "0" * 64, clock=lambda: later-timedelta(minutes=1), reader=self.reader), "interrupted")

    def test_late_receipt_and_size_withheld(self):
        calls = iter([self.now, self.now, self.now] + [self.cutoff] * 100)
        result = shadow.capture(self.slots, self.cutoff, self.identity, self.sha, clock=lambda: next(calls), reader=self.reader)
        self.assertEqual(result, "captured")
        status = json.loads((self.slots / "2027-01-01" / "status.json").read_bytes())
        self.assertFalse(status["sources"]["gfz_nowcast"]["eligible"])
        self.assertTrue(all(x["status"] == "failed" for x in status["attempts"]))

    def test_unknown_slot_and_partial_month(self):
        self.assertEqual((len(shadow.SLOTS), shadow.SLOTS[-1].isoformat()), (8, "2027-02-19T18:00:00+00:00"))
        with self.assertRaises(ValueError):
            shadow.capture(self.slots, self.cutoff + timedelta(days=1), self.identity, self.sha, clock=lambda: self.now, reader=self.reader)
        day = date(2027, 1, 1)
        for width in (55, 62):
            self.assertEqual(shadow.gfz.parse_wdc(record(day, [0] * 8)[:width] + b"\n", 2027, mode="live", start=day, end=day+timedelta(days=1), as_of=day), {})
        with self.assertRaises(ValueError):
            shadow.gfz.parse_wdc(record(day, [0] * 8)[:55] + b"\n", 2027, mode="live", start=day, end=day+timedelta(days=2), as_of=day+timedelta(days=1))

    def test_oversized_response_is_not_eligible(self):
        result = shadow.capture(self.slots, self.cutoff, self.identity, self.sha, clock=lambda: self.now,
                                reader=lambda url, path, limit, timeout: b"x" * (limit + 1))
        self.assertEqual(result, "captured")
        status = json.loads((self.slots / "2027-01-01" / "status.json").read_bytes())
        self.assertTrue(all(a["status"] == "failed" for a in status["attempts"]))
        self.assertFalse(status["sources"]["gpr"]["eligible"])
