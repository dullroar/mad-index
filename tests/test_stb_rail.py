"""Synthetic STB page and weekly coverage tests."""
import base64
import hashlib
import json
import unittest
from datetime import date, timedelta
from fractions import Fraction
from urllib.parse import urlencode

from mad_index.collect.stb_rail import CARRIERS, ENDPOINT, FIELDS, WHERE, parse_weekly, valid_schema


def row(end, carrier, value="1.25"):
    return {"railroad_mark": carrier, "measure_name_analytics": "average_terminal_dwell_time", "sub_measure": "System", "sub_measure_analytics": "System", "fact_value": value, "fact_value_analytics": float(value), "report_period_start_date_analytics": (end - timedelta(days=6)).isoformat(), "report_period_end_date_analytics": end.isoformat(), "data_element_num": 2, "measure_confidentiality": "Public", "measure_scale": 1, "measure_units": "hours"}


def bundle(rows):
    pages = []
    for offset in range(0, 700, 100):
        params = {"select": FIELDS, "where": WHERE, "order_by": "report_period_end_date_analytics ASC,railroad_mark ASC", "limit": 100, "offset": offset}
        raw = json.dumps({"total_count": len(rows), "results": rows[offset:offset + 100]}).encode()
        pages.append({"label": f"reference-{offset}", "url": ENDPOINT + "?" + urlencode(params), "params": params, "receipt_utc": "2026-01-01T00:00:00+00:00", "sha256": hashlib.sha256(raw).hexdigest(), "data_base64": base64.b64encode(raw).decode()})
    return json.dumps({"version": 1, "source_id": "stb_rail", "pages": pages}).encode()


class StbRailTests(unittest.TestCase):
    def test_complete_and_missing_weeks(self):
        data = bundle([row(date(2023, 1, 6), carrier) for carrier in CARRIERS])
        weeks, receipt = parse_weekly(data)
        self.assertTrue(valid_schema(data))
        self.assertEqual(len(weeks), 156)
        self.assertEqual((weeks[0].start, weeks[0].coverage_start, weeks[0].coverage_end), (date(2023, 1, 2), date(2022, 12, 31), date(2023, 1, 7)))
        self.assertEqual((weeks[0].value, weeks[0].valid_count), (Fraction(5, 4), 4))
        self.assertEqual((weeks[1].value, weeks[1].reason), (None, "missing_carriers"))
        self.assertIsNotNone(receipt.utcoffset())

    def test_invalid_rows_and_pagination(self):
        original = [row(date(2023, 1, 6), c) for c in CARRIERS]
        for change in ({"fact_value": "-1"}, {"fact_value_analytics": 4}, {"measure_scale": 2}, {"report_period_start_date_analytics": "2023-01-01"}, {"measure_confidentiality": "Private"}):
            rows = [dict(x) for x in original]
            rows[0].update(change)
            self.assertFalse(valid_schema(bundle(rows)))
        self.assertFalse(valid_schema(bundle(original + [original[-1]])))
        data = json.loads(bundle(original))
        data["pages"].pop()
        self.assertFalse(valid_schema(json.dumps(data).encode()))

    def test_multi_page_and_missing_carrier(self):
        first = date(2023, 1, 6)
        rows = [row(first + timedelta(weeks=i), carrier) for i in range(156) for carrier in CARRIERS]
        rows.pop(101)
        weeks, _ = parse_weekly(bundle(rows))
        self.assertEqual(sum(w.value is None for w in weeks), 1)
        self.assertEqual(weeks[25].valid_count, 3)
        self.assertEqual(weeks[25].reason, "missing_carriers")
        data = json.loads(bundle(rows))
        data["pages"][0]["sha256"] = "0" * 64
        self.assertFalse(valid_schema(json.dumps(data).encode()))
