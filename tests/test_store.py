import hashlib
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from mad_index.collect.retrieve import retrieve
from mad_index.registry import load_registry
from mad_index.store import Store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.store = Store(root / "blobs", root / "history" / "records.db")
        self.addCleanup(self.store.close)
        self.source = load_registry("sources/registry.yaml")["sources"][0]
        self.meta = dict(run_id="run1", source_version="1", config_hash="abc",
                         retrieved_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
                         source_release_at=None, schema="synthetic", validator=lambda b: b == b"valid")
        self.url = "https://example.org/private-token?secret=hidden"

    def test_import_deduplicates_and_replay_verifies(self):
        for _ in range(2):
            self.store.record(self.source, b"valid", request=self.url, **self.meta)
        records = self.store.records()
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["sha256"], records[1]["sha256"])
        self.assertEqual(self.store.read(self.source, records[0]["sha256"]), b"valid")
        self.assertNotIn("secret", str(records))
        self.assertNotIn("private-token", str(records))
        with self.assertRaises(Exception):
            self.store.db.execute("DELETE FROM retrievals")

    def test_failures_have_no_blob(self):
        self.store.record(self.source, b"valid", request=self.url, expected_length=6, **self.meta)
        self.store.record(self.source, b"valid", request=self.url, expected_hash="0" * 64, **self.meta)
        self.store.record(self.source, b"bad", request=self.url, **self.meta)
        with patch("mad_index.store.os.link", side_effect=OSError("secret")):
            self.store.record(self.source, b"valid", request=self.url, **self.meta)
        records = self.store.records()
        self.assertEqual([r["failure"] for r in records], ["truncated", "corrupt", "schema", "storage"])
        self.assertTrue(all(r["sha256"] is None and r["status"] == "failed" for r in records))
        self.assertNotIn("secret", str(records))

    def test_replay_denial_and_corruption(self):
        self.store.record(self.source, b"valid", request=self.url, **self.meta)
        digest = hashlib.sha256(b"valid").hexdigest()
        (self.store.root / self.source["source_id"] / digest).write_bytes(b"bad")
        with self.assertRaises(ValueError):
            self.store.read(self.source, digest)
        self.source["permissions"]["replay"]["decision"] = "denied"
        with self.assertRaises(PermissionError):
            self.store.read(self.source, digest)

    def test_transport_denied_then_timeout_and_truncation(self):
        url = self.source["endpoint"]
        with self.assertRaises(PermissionError):
            retrieve(self.store, self.source, lambda *a, **k: None, url=url, max_bytes=100, timeout=1, **self.meta)
        self.source["permissions"]["retrieval"] = {"decision": "allowed", "evidence": "test authorization"}
        def timeout(*args, **kwargs):
            raise TimeoutError("secret")
        retrieve(self.store, self.source, timeout, url=url, max_bytes=100, timeout=1, **self.meta)
        retrieve(self.store, self.source, lambda *a, **k: (200, b"valid", 6), url=url, max_bytes=100, timeout=1, **self.meta)
        self.assertEqual([r["failure"] for r in self.store.records()], ["timeout", "truncated"])


if __name__ == "__main__":
    unittest.main()
