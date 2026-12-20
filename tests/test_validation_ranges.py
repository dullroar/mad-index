"""Synthetic period, warmup and pagination checks."""
import base64
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import unittest
from urllib.parse import urlencode

from mad_index.collect import ioda_bgp, stb_rail
from test_stb_rail import row


def page(label, endpoint, params, payload):
    raw = json.dumps(payload, separators=(",", ":")).encode()
    return {"label": label, "url": endpoint + "?" + urlencode(params), "params": params,
            "receipt_utc": "2028-01-01T00:00:00+00:00", "sha256": hashlib.sha256(raw).hexdigest(),
            "data_base64": base64.b64encode(raw).decode()}


def bundle(sid, pages):
    return json.dumps({"version": 1, "source_id": sid, "pages": pages}).encode()


def bgp(start, end, prefix):
    pages = []
    current = datetime.combine(start - timedelta(weeks=4), datetime.min.time(), timezone.utc)
    final = datetime.combine(end, datetime.min.time(), timezone.utc)
    while current < final:
        stop = min(current + timedelta(weeks=4), final)
        a, b = int(current.timestamp()), int(stop.timestamp())
        points = (b-a) // 300
        params = {"from": a, "until": b, "datasource": "bgp", "maxPoints": points}
        series = [{"entityCode": c, "entityType": "country", "datasource": "bgp", "from": a, "until": b,
                   "step": 300, "nativeStep": 300, "values": [100] * points} for c in ioda_bgp.COUNTRIES]
        pages.append(page(f"{prefix}-{len(pages):02}", ioda_bgp.ENDPOINT, params, {"data": [series]}))
        current = stop
    return pages


def rail(start, end, prefix):
    first, last = start + timedelta(days=4), end - timedelta(days=2)
    fixed = stb_rail.WHERE.split(" AND report_period_end_date_analytics>=date'")[0]
    where = fixed + f" AND report_period_end_date_analytics>=date'{first}' AND report_period_end_date_analytics<date'{last}'"
    rows = [row(first + timedelta(weeks=i), c) for i in range((end-start).days // 7) for c in stb_rail.CARRIERS]
    return [page(f"{prefix}-{offset}", stb_rail.ENDPOINT,
                 {"select": stb_rail.FIELDS, "where": where, "order_by": "report_period_end_date_analytics ASC,railroad_mark ASC", "limit": 100, "offset": offset},
                 {"total_count": len(rows), "results": rows[offset:offset+100]}) for offset in range(0, len(rows), 100)]


class ValidationRanges(unittest.TestCase):
    def test_bgp_holdout_and_shadow(self):
        for start, end, prefix, pages_expected in ((date(2026, 1, 5), date(2026, 12, 14), "holdout-raw", 14), (date(2026, 12, 21), date(2026, 12, 28), "shadow-raw", 2)):
            pages = bgp(start, end, prefix)
            self.assertEqual(len(pages), pages_expected)
            weeks, _ = ioda_bgp.parse_period(bundle("ioda_bgp", pages), start, end, label_prefix=prefix)
            self.assertEqual((len(weeks), weeks[0].start, weeks[-1].start), ((end-start).days // 7, start, end - timedelta(weeks=1)))
            self.assertTrue(all(w.value == 0 and w.valid_count == 840 for w in weeks))
            with self.assertRaises(ValueError):
                ioda_bgp.parse_period(bundle("ioda_bgp", pages[:-1]), start, end, label_prefix=prefix)
            damaged = list(pages)
            payload = json.loads(base64.b64decode(damaged[-1]["data_base64"]))
            payload["data"][0][0]["values"].pop()
            damaged[-1] = page(damaged[-1]["label"], ioda_bgp.ENDPOINT, damaged[-1]["params"], payload)
            with self.assertRaises(ValueError):
                ioda_bgp.parse_period(bundle("ioda_bgp", damaged), start, end, label_prefix=prefix)

    def test_rail_holdout_and_shadow(self):
        for start, end, prefix, count in ((date(2026, 1, 5), date(2026, 12, 14), "holdout", 2), (date(2026, 12, 21), date(2026, 12, 28), "shadow", 1)):
            pages = rail(start, end, prefix)
            self.assertEqual(len(pages), count)
            weeks, _ = stb_rail.parse_period(bundle("stb_rail", pages), start, end, label_prefix=prefix)
            self.assertEqual((weeks[0].start, weeks[-1].start), (start, end - timedelta(weeks=1)))
            self.assertEqual(weeks[-1].coverage_end, end - timedelta(days=2))
            with self.assertRaises(ValueError):
                stb_rail.parse_period(bundle("stb_rail", pages[:-1]), start, end, label_prefix=prefix)
            damaged = list(pages)
            payload = json.loads(base64.b64decode(damaged[-1]["data_base64"]))
            payload["results"].pop()
            damaged[-1] = page(damaged[-1]["label"], stb_rail.ENDPOINT, damaged[-1]["params"], payload)
            with self.assertRaises(ValueError):
                stb_rail.parse_period(bundle("stb_rail", damaged), start, end, label_prefix=prefix)

    def test_reject_bad_period(self):
        for parser in (ioda_bgp.parse_period, stb_rail.parse_period):
            with self.assertRaises(ValueError):
                parser(b"{}", date(2026, 1, 6), date(2026, 1, 12), label_prefix="x")
