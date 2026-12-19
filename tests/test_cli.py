import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
TEST_ENV = dict(os.environ, PYTHONPATH=str(ROOT / "src"))

from mad_index.collect.kev import valid_catalog
from mad_index.collect.ofr import HEADER, valid_schema
from mad_index.config import load_method
from mad_index.registry import load_registry
from mad_index.store import Store


def run_process(*args, **kwargs):
    return subprocess.run(*args, env=TEST_ENV, **kwargs)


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
            failed_id = store.record(sources["ofr_fsi"], None, run_id="failed", source_version="1", config_hash=cfg, retrieved_at=seen, source_release_at=None, schema="test", validator=valid_schema, request=sources["ofr_fsi"]["endpoint"], status="failed", failure="timeout")
            store.close()
            manifest = {"version": 1, "config_sha256": cfg, "week_start": "2026-12-07", "cutoff": "2026-12-18T18:00:00Z", "vintage": "retrospective", "evaluated_at": "2026-12-20T00:00:00Z", "inputs": pins, "reference_inputs": json.loads(json.dumps(pins)), "kev_coverage_start": "2023-01-02", "kev_coverage_end": "2026-12-18", "reference_coverage_start": "2023-01-02", "reference_coverage_end": "2026-12-18", "history_weeks": 13, "correction": None}
            path = root / "manifest.json"
            path.write_text(json.dumps(manifest))
            base = [sys.executable, "-m", "mad_index", "render", "--manifest", str(path), "--blobs", str(root / "blobs"), "--history", str(root / "history.db"), "--output", str(root / "out"), "--status", str(root / "status.json")]
            for stage in ("normalize", "build-baseline", "score"):
                command = base.copy()
                command[3] = stage
                completed = run_process(command, capture_output=True, text=True)
                self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
            self.assertEqual(len(list((root / "out").glob("*/report.json"))), 0)
            first = run_process(base, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            replay = base.copy()
            replay[3] = "replay"
            replay.append("--offline")
            second = run_process(replay, capture_output=True, text=True)
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
            self.assertEqual(json.loads(first.stdout)["hashes"], json.loads(second.stdout)["hashes"])
            self.assertEqual(run_process(base, capture_output=True).returncode, 0)
            release_id = json.loads(first.stdout)["release_id"]
            report = json.loads((root / "out" / release_id / "report.json").read_text())
            self.assertEqual(len(report["trends"]["history"]), 13)
            manifest["inputs"] = json.loads(json.dumps(pins))
            manifest["inputs"]["ofr_fsi"] = None
            path.write_text(json.dumps(manifest))
            missing = run_process(base, capture_output=True, text=True)
            self.assertEqual(missing.returncode, 2, missing.stdout + missing.stderr)
            new_id = json.loads(missing.stdout)["release_id"]
            new_report = json.loads((root / "out" / new_id / "report.json").read_text())
            self.assertEqual(report["domains"][1]["reference"]["hash"], new_report["domains"][1]["reference"]["hash"])
            manifest["inputs"]["ofr_fsi"] = {"retrieval_id": failed_id, "sha256": None, "snapshot_mode": "current"}
            path.write_text(json.dumps(manifest))
            self.assertEqual(run_process(base, capture_output=True).returncode, 2)
            failed = run_process(base, capture_output=True, text=True)
            failed_report = json.loads((root / "out" / json.loads(failed.stdout)["release_id"] / "report.json").read_text())
            self.assertEqual(failed_report["domains"][1]["reason"], "retrieval_failed_timeout")
            manifest["inputs"] = json.loads(json.dumps(pins))
            manifest["correction"] = {"supersedes": "0" * 64, "reason": "test"}
            path.write_text(json.dumps(manifest))
            self.assertEqual(run_process(base, capture_output=True).returncode, 3)
            manifest["correction"] = {"supersedes": release_id, "reason": "test correction"}
            path.write_text(json.dumps(manifest))
            corrected = run_process(base, capture_output=True, text=True)
            self.assertEqual(corrected.returncode, 0, corrected.stdout + corrected.stderr)
            self.assertNotEqual(json.loads(corrected.stdout)["release_id"], release_id)
            manifest["reference_coverage_start"] = "2023-01-09"
            path.write_text(json.dumps(manifest))
            self.assertEqual(run_process(base, capture_output=True).returncode, 3)
            manifest["reference_coverage_start"] = "2023-01-02"
            manifest["correction"] = None
            report_path = root / "out" / release_id / "report.md"
            original_report = report_path.read_bytes()
            report_path.write_bytes(b"tampered")
            path.write_text(json.dumps(manifest))
            self.assertEqual(run_process(replay, capture_output=True).returncode, 3)
            report_path.write_bytes(original_report)
            protected = base.copy()
            protected[-1] = str(report_path)
            before = report_path.read_bytes()
            self.assertEqual(run_process(protected, capture_output=True).returncode, 3)
            self.assertEqual(report_path.read_bytes(), before)
            protected[-1] = str(path)
            before = path.read_bytes()
            self.assertEqual(run_process(protected, capture_output=True).returncode, 3)
            self.assertEqual(path.read_bytes(), before)
            manifest["vintage"] = "as-of"
            path.write_text(json.dumps(manifest))
            incomplete = run_process(base, capture_output=True, text=True)
            self.assertEqual(incomplete.returncode, 2, incomplete.stdout + incomplete.stderr)
            self.assertEqual(json.loads((root / "status.json").read_text())["status"], "incomplete")
            manifest["inputs"]["cisa_kev"]["sha256"] = "0" * 64
            path.write_text(json.dumps(manifest))
            self.assertEqual(run_process(replay, capture_output=True).returncode, 3)

    def test_collection_denied_and_storage_failure(self):
        denied = run_process([sys.executable, "-m", "mad_index", "collect", "--source", "cisa_kev"], capture_output=True)
        self.assertEqual(denied.returncode, 3)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "status.json"
            command = [sys.executable, "-m", "mad_index", "score", "--manifest", "missing", "--blobs", "missing", "--history", "missing", "--output", tmp, "--status", str(path)]
            self.assertEqual(run_process(command, capture_output=True).returncode, 4)
            self.assertEqual(json.loads(path.read_text())["status"], "operational_failure")
            (Path(tmp) / "bad.db").write_bytes(b"not sqlite")
            (Path(tmp) / "blobs").mkdir()
            (Path(tmp) / "manifest.json").write_text("{}")
            command = [sys.executable, "-m", "mad_index", "score", "--manifest", str(Path(tmp) / "manifest.json"), "--blobs", str(Path(tmp) / "blobs"), "--history", str(Path(tmp) / "bad.db"), "--output", tmp, "--status", str(path)]
            self.assertEqual(run_process(command, capture_output=True).returncode, 4)


if __name__ == "__main__":
    unittest.main()
