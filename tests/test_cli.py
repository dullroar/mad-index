import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from mad_index.collect.kev import valid_catalog
from mad_index.collect.ofr import HEADER, valid_schema
from mad_index.config import load_method
from mad_index.registry import load_registry
from mad_index.store import Store


class CLITests(unittest.TestCase):
    def test_offline_production_period_and_tamper(self):
        method, cfg = load_method("methodology/experimental-2.yaml", "sources/registry.yaml", "methodology/method.schema.json")
        sources = {s["source_id"]: s for s in load_registry("sources/registry.yaml")["sources"]}
        seen = datetime(2026, 12, 19, tzinfo=timezone.utc)
        release = datetime(2026, 12, 18, tzinfo=timezone.utc)
        entries = []
        start = date(2023, 1, 2)
        for i in range(205):
            day = start + timedelta(weeks=i)
            for j in range(1 + i % 2):
                entries.append({"cveID": f"CVE-2023-{1000 + len(entries)}", "dateAdded": day.isoformat()})
        kev = json.dumps({"title": "synthetic", "catalogVersion": "1", "dateReleased": release.isoformat(), "count": len(entries), "vulnerabilities": entries}).encode()
        dates = []
        day = start
        while day < date(2026, 12, 19):
            if day.weekday() < 5:
                dates.append(day.isoformat() + "," + str(day.toordinal() % 7) + "," + ",".join(["0"] * 8))
            day += timedelta(days=1)
        fsi = (",".join(HEADER) + "\n" + "\n".join(dates) + "\n").encode()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = Store(root / "blobs", root / "history.db")
            pins = {}
            for sid, data, validator, released in (("cisa_kev", kev, valid_catalog, release), ("ofr_fsi", fsi, valid_schema, None)):
                rid = store.record(sources[sid], data, run_id="test", source_version="1", config_hash=cfg, retrieved_at=seen, source_release_at=released, schema="test", validator=validator, request=sources[sid]["endpoint"])
                pins[sid] = {"retrieval_id": rid, "sha256": hashlib.sha256(data).hexdigest(), "snapshot_mode": "current"}
            store.close()
            manifest = {"version": 1, "config_sha256": cfg, "week_start": "2026-12-07", "cutoff": "2026-12-18T18:00:00Z", "vintage": "retrospective", "evaluated_at": "2026-12-20T00:00:00Z", "inputs": pins, "kev_coverage_start": "2023-01-02", "kev_coverage_end": "2026-12-18", "correction": None}
            path = root / "manifest.json"
            path.write_text(json.dumps(manifest))
            base = [sys.executable, "-m", "mad_index", "score", "--manifest", str(path), "--blobs", str(root / "blobs"), "--history", str(root / "history.db"), "--output", str(root / "out"), "--status", str(root / "status.json")]
            first = subprocess.run(base, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            replay = base.copy()
            replay[3] = "replay"
            replay.append("--offline")
            second = subprocess.run(replay, capture_output=True, text=True)
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
            self.assertEqual(json.loads(first.stdout)["hashes"], json.loads(second.stdout)["hashes"])
            manifest["vintage"] = "as-of"
            path.write_text(json.dumps(manifest))
            incomplete = subprocess.run(base, capture_output=True, text=True)
            self.assertEqual(incomplete.returncode, 2, incomplete.stdout + incomplete.stderr)
            self.assertEqual(json.loads((root / "status.json").read_text())["status"], "incomplete")
            manifest["inputs"]["cisa_kev"]["sha256"] = "0" * 64
            path.write_text(json.dumps(manifest))
            self.assertEqual(subprocess.run(replay, capture_output=True).returncode, 3)

    def test_collection_denied_and_storage_failure(self):
        denied = subprocess.run([sys.executable, "-m", "mad_index", "collect", "--source", "cisa_kev"], capture_output=True)
        self.assertEqual(denied.returncode, 3)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "status.json"
            command = [sys.executable, "-m", "mad_index", "score", "--manifest", "missing", "--blobs", "missing", "--history", "missing", "--output", tmp, "--status", str(path)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 4)
            self.assertEqual(json.loads(path.read_text())["status"], "operational_failure")


if __name__ == "__main__":
    unittest.main()
