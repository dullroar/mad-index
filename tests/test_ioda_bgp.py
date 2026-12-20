"""Synthetic BGP bundle and arithmetic tests."""
import base64
from datetime import timedelta
from fractions import Fraction
import hashlib
import json
import unittest
from urllib.parse import urlencode

from mad_index.collect.ioda_bgp import COUNTRIES, ENDPOINT, FIRST, parse_weekly, valid_schema


def bundle(change=None):
    pages = []
    for i in range(-1, 39):
        a = int((FIRST + timedelta(weeks=4*i)).timestamp())
        b = a + 28*86400
        params = {"from": a, "until": b, "datasource": "bgp", "maxPoints": 8064}
        series = []
        for code in COUNTRIES:
            values = [100] * 8064
            if i == 0 and code == "CA":
                values[:12] = [90] * 12
                values[12] = None
            series.append({"entityCode": code, "entityType": "country", "datasource": "bgp", "from": a, "until": b, "step": 300, "nativeStep": 300, "values": values})
        if change:
            change(i, series)
        raw = json.dumps({"data": [series]}, separators=(",", ":")).encode()
        pages.append({"label": f"visibility-raw-{i:02}", "url": ENDPOINT + "?" + urlencode(params), "params": params,
                      "receipt_utc": "2026-01-01T00:00:00+00:00", "sha256": hashlib.sha256(raw).hexdigest(),
                      "data_base64": base64.b64encode(raw).decode()})
    return json.dumps({"version": 1, "source_id": "ioda_bgp", "pages": pages}).encode()


class IodaTests(unittest.TestCase):
    def test_weekly_threshold_and_missing(self):
        weeks, receipt = parse_weekly(bundle())
        self.assertEqual(len(weeks), 156)
        self.assertEqual(str(receipt), "2026-01-01 00:00:00+00:00")
        self.assertEqual((weeks[0].expected_count, weeks[0].valid_count, weeks[0].value), (840, 839, Fraction(1, 839)))
        self.assertEqual(dict(weeks[0].diagnostics)["CA_shortfall_hours"], 1)
        self.assertEqual(dict(weeks[0].diagnostics)["CA_eligible_hours"], 167)
        self.assertEqual(weeks[-1].coverage_end.isoformat(), "2025-12-29")

    def test_per_country_failure_and_zero_baseline(self):
        def alter(index, series):
            if index == 0:
                series[0]["values"][:34*12] = [None] * (34*12)
        weeks, _ = parse_weekly(bundle(alter))
        self.assertIsNone(weeks[0].value)
        self.assertEqual(weeks[0].reason, "insufficient_coverage")
        from mad_index.collect.ioda_bgp import _median_twice
        self.assertEqual(_median_twice([0, 1]), 1)

    def test_bad_grid_and_bundle(self):
        self.assertFalse(valid_schema(b"{}"))
        def alter(index, series):
            if index == 0:
                series[0]["nativeStep"] = 600
        self.assertFalse(valid_schema(bundle(alter)))

    def test_zero_baseline_is_ineligible(self):
        def alter(index, series):
            if index == -1:
                series[0]["values"] = [0] * 8064
        weeks, _ = parse_weekly(bundle(alter))
        self.assertLess(dict(weeks[0].diagnostics)["CA_eligible_hours"], 135)
        self.assertIsNone(weeks[0].value)
