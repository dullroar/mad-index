"""Synthetic GFZ schema and slot semantics."""
from datetime import datetime, timezone
from decimal import Decimal
import json
import unittest

from mad_index.collect.gfz_kp import parse_slots, valid_schema


def payload(times=None, values=None, statuses=None):
    return json.dumps({"meta": {"license": "CC BY 4.0", "source": "GFZ Potsdam"},
                       "datetime": times if times is not None else ["2025-01-06T00:00:00Z"],
                       "Kp": values if values is not None else [7],
                       "status": statuses if statuses is not None else ["def"]}).encode()


class GfzKpTests(unittest.TestCase):
    def test_exact_values_and_eligibility(self):
        data = payload(["2025-01-06T00:00:00Z", "2025-01-06T03:00:00Z", "2025-01-06T06:00:00Z", "2025-01-06T09:00:00Z", "2025-01-06T12:00:00Z"],
                       [6.667, 7, None, -1, 8], ["def", "def", "def", "def", "pre"])
        slots = list(parse_slots(data).values())
        self.assertEqual(slots[0].start, datetime(2025, 1, 6, tzinfo=timezone.utc))
        self.assertEqual(slots[0].value, Decimal("6.667"))
        self.assertLess(slots[0].value, 7)
        self.assertEqual(slots[1].value, Decimal(7))
        self.assertEqual([s.eligible for s in slots], [True, True, False, False, False])
        self.assertEqual(slots[3].value, Decimal(-1))
        self.assertTrue(valid_schema(data))
        self.assertEqual(parse_slots(payload([], [], [])), {})

    def test_rejects_invalid_envelopes_and_metadata(self):
        good = json.loads(payload())
        for bad in (b"", b"{", b"{}", b'{"meta":{},"meta":{}}',
                    json.dumps({**good, "extra": 1}).encode(),
                    json.dumps({**good, "meta": {"license": "other", "source": "GFZ Potsdam"}}).encode(),
                    json.dumps({**good, "meta": {"license": "CC BY 4.0"}}).encode(),
                    payload(statuses=[]), payload(values=[True]), payload(values=["7"]),
                    payload(values=[10]), payload(values=[6.5]), payload(values=[float("nan")]),
                    payload(statuses=["forecast"]), payload(statuses=[None])):
            with self.subTest(bad=bad):
                self.assertFalse(valid_schema(bad))
                with self.assertRaises(ValueError):
                    parse_slots(bad)

    def test_timestamp_canonical_grid_and_duplicates(self):
        for raw in ("2025-01-06T01:00:00Z", "2025-01-06T03:01:00Z", "2025-01-06T03:00:00+00:00", "2025-02-30T03:00:00Z", "2025-1-06T03:00:00Z"):
            with self.subTest(raw=raw):
                self.assertFalse(valid_schema(payload(times=[raw])))
        self.assertFalse(valid_schema(payload(times=["2025-01-06T00:00:00Z"] * 2, values=[0, 0], statuses=["def", "def"])))
        self.assertTrue(valid_schema(payload(times=["2025-01-06T21:00:00Z"], values=[9])))
