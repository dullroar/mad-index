"""Synthetic page bundle checks."""
import base64
import hashlib
import json
import unittest

from mad_index.collect.weekly_evidence import read_pages


def bundle_page(raw=b'{"data": [1.25]}'):
    return {"label": "page-0", "url": "https://example.org/data?offset=0",
            "params": {"offset": 0}, "receipt_utc": "2026-01-01T00:00:00+00:00",
            "sha256": hashlib.sha256(raw).hexdigest(),
            "data_base64": base64.b64encode(raw).decode("ascii")}


def bundle_bytes(pages):
    return json.dumps({"version": 1, "source_id": "synthetic", "pages": pages}).encode()


class PageBundleTests(unittest.TestCase):
    def read(self, pages):
        return read_pages(bundle_bytes(pages), "synthetic", byte_cap=1000, page_cap=5)

    def test_original_bytes_and_exact_json(self):
        page = self.read([bundle_page()])["page-0"]
        self.assertEqual(page.endpoint, "https://example.org/data")
        self.assertEqual(str(page.data["data"][0]), "1.25")

    def test_identity_digest_and_duplicate_checks(self):
        for field, value in (("url", "https://example.org/data?offset=1"),
                             ("receipt_utc", "2026-01-01T00:00:00"),
                             ("sha256", "0" * 64)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.read([dict(bundle_page(), **{field: value})])
        with self.assertRaises(ValueError):
            self.read([bundle_page(), bundle_page()])
        with self.assertRaises(ValueError):
            self.read([bundle_page(b'{"x":1,"x":2}')])
        with self.assertRaises(ValueError):
            self.read([bundle_page(b'{"data":NaN}')])
