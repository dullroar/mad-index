"""Offline end-to-end CLI checks with isolated synthetic production-period data."""
from contextlib import redirect_stdout
from datetime import date, datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path
import socket
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mad_index.cli import main
from mad_index.collect.kev import valid_catalog
from mad_index.collect.ofr import HEADER, valid_schema
from mad_index.config import load_method
from mad_index.registry import load_registry
from mad_index.store import Store
from test_release_identity import BASELINE_CODE_SHA256, canonical, expected


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        method, self.cfg = load_method(ROOT / "methodology/experimental-2.yaml", ROOT / "sources/registry.yaml", ROOT / "methodology/method.schema.json")
        self.sources = {x["source_id"]: x for x in load_registry(ROOT / "sources/registry.yaml")["sources"]}
        self.seen = datetime(2026, 12, 19, tzinfo=timezone.utc)
        release = datetime(2026, 12, 18, tzinfo=timezone.utc)
        start = date(2023, 1, 2)
        entries = []
        for i in range(205):
            day = start + timedelta(weeks=i)
            for _ in range(1 + i % 2):
                entries.append({"cveID": f"CVE-2023-{1000 + len(entries)}", "dateAdded": day.isoformat()})
        kev = json.dumps({"title": "synthetic", "catalogVersion": "1", "dateReleased": release.isoformat(), "count": len(entries), "vulnerabilities": entries}).encode()
        rows = []
        day = start
        while day < date(2026, 12, 19):
            if day.weekday() < 5:
                week = (day - start).days // 7
                rows.append(day.isoformat() + "," + str(week % 2) + "," + ",".join(["0"] * 8))
            day += timedelta(days=1)
        fsi = (",".join(HEADER) + "\n" + "\n".join(rows) + "\n").encode()
        store = Store(self.root / "blobs", self.root / "history.db")
        pins = {}
        for sid, data, validator, released in (("cisa_kev", kev, valid_catalog, release), ("ofr_fsi", fsi, valid_schema, None)):
            rid = store.record(self.sources[sid], data, run_id="synthetic", source_version="1", config_hash=self.cfg, retrieved_at=self.seen, source_release_at=released, schema="test", validator=validator, request=self.sources[sid]["endpoint"])
            pins[sid] = {"retrieval_id": rid, "sha256": hashlib.sha256(data).hexdigest(), "snapshot_mode": "current"}
        store.close()
        self.manifest = {"version": 1, "config_sha256": self.cfg, "week_start": "2026-12-07", "cutoff": "2026-12-18T18:00:00Z", "vintage": "retrospective", "evaluated_at": "2026-12-20T00:00:00Z", "inputs": pins, "reference_inputs": json.loads(json.dumps(pins)), "kev_coverage_start": "2023-01-02", "kev_coverage_end": "2026-12-18", "reference_coverage_start": "2023-01-02", "reference_coverage_end": "2026-12-18", "history_weeks": 1, "correction": None}
        self.path = self.root / "manifest.json"
        self.output = self.root / "output"
        self.status = self.root / "status.json"

    def tearDown(self):
        self.tmp.cleanup()

    def invoke(self, command, manifest=None):
        if manifest is not None:
            self.path.write_text(json.dumps(manifest), encoding="utf-8")
        args = [command, "--manifest", str(self.path), "--blobs", str(self.root / "blobs"), "--history", str(self.root / "history.db"), "--output", str(self.output), "--status", str(self.status)]
        if command == "replay":
            args.append("--offline")
        stdout = io.StringIO()
        with patch.object(socket, "socket", side_effect=AssertionError("network forbidden")), redirect_stdout(stdout):
            code = main(args)
        return code, json.loads(stdout.getvalue())

    def test_complete_partial_corrected_replay_and_denial(self):
        code, status = self.invoke("render", self.manifest)
        self.assertEqual(code, 0)
        release = status["release_id"]
        complete = json.loads((self.output / release / "report.json").read_bytes())
        self.assertEqual(complete["coverage"], {"eligible": 2, "target": 2})
        # 156 baseline weeks: 78 each of the alternating raw values.
        # Target week is index 205: the synthetic KEV fixture stops at 204,
        # so its quiet week ranks 0; OFR=1 has midrank 75.
        self.assertEqual(complete["domains"][0]["percentile"], {"numerator": 0, "denominator": 1})
        self.assertEqual(complete["domains"][1]["percentile"], {"numerator": 75, "denominator": 1})
        self.assertEqual(complete["score"], {"numerator": 75, "denominator": 2})
        for _ in range(2):
            replay_code, replay = self.invoke("replay")
            self.assertEqual((replay_code, replay["hashes"]), (0, status["hashes"]))
        self.assertNotIn(str(self.root), json.dumps(status))
        self.assertEqual(json.loads(self.status.read_text())["status"], "complete")
        partial = json.loads(json.dumps(self.manifest)); partial["inputs"]["ofr_fsi"] = None
        code, missing = self.invoke("render", partial)
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(self.status.read_text())["status"], "incomplete")
        part_doc = json.loads((self.output / missing["release_id"] / "report.json").read_bytes())
        self.assertIsNone(part_doc["score"])
        revised = json.loads(json.dumps(self.manifest)); revised["correction"] = {"supersedes": json.loads(expected("complete", self.manifest, ROOT / "src/mad_index"))["release_id"], "reason": "synthetic correction"}
        code, corrected = self.invoke("render", revised)
        self.assertEqual(code, 0)
        self.assertNotEqual(corrected["release_id"], release)
        self.assertEqual(json.loads((self.output / corrected["release_id"] / "report.json").read_bytes())["correction"]["supersedes"], release)
        with patch.object(socket, "socket", side_effect=AssertionError("network forbidden")), redirect_stdout(io.StringIO()):
            self.assertEqual(main(["collect", "--source", "cisa_kev"]), 3)
        for name, ident in (("complete", release), ("partial", missing["release_id"]), ("corrected", corrected["release_id"])):
            actual = (self.output / ident / "report.json").read_bytes()
            manifest = {"complete": self.manifest, "partial": partial, "corrected": revised}[name]
            baseline = json.loads(json.dumps(manifest))
            if name == "corrected":
                baseline["correction"]["supersedes"] = json.loads(expected("complete", self.manifest, ROOT / "src/mad_index", BASELINE_CODE_SHA256))["release_id"]
            self.assertEqual(expected(name, baseline, ROOT / "src/mad_index", BASELINE_CODE_SHA256), (ROOT / "tests/golden/pipeline" / (name + ".json")).read_bytes())
            self.assertEqual(actual, expected(name, manifest, ROOT / "src/mad_index"))
            self.assertEqual(hashlib.sha256(actual).hexdigest(), json.loads((self.output / ident / "hashes.json").read_bytes())["report.json"])

    def test_identity_changes_in_isolated_package(self):
        package = self.root / "src" / "mad_index"
        shutil.copytree(ROOT / "src/mad_index", package, ignore=shutil.ignore_patterns("__pycache__"))
        (package / "extra.py").write_text("# identity change\n", encoding="utf-8")
        env = dict(os.environ, PYTHONPATH=str(package.parent))
        def run(manifest):
            self.path.write_text(json.dumps(manifest), encoding="utf-8")
            args = [sys.executable, "-m", "mad_index", "render", "--manifest", str(self.path),
                    "--blobs", str(self.root / "blobs"), "--history", str(self.root / "history.db"),
                    "--output", str(self.output), "--status", str(self.status)]
            result = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertIn(result.returncode, (0, 2), result.stderr + result.stdout)
            return json.loads(result.stdout)
        complete = run(self.manifest)
        original = json.loads(expected("complete", self.manifest, ROOT / "src/mad_index"))
        self.assertNotEqual(complete["release_id"], original["release_id"])
        partial = json.loads(json.dumps(self.manifest)); partial["inputs"]["ofr_fsi"] = None
        missing = run(partial)
        revised = json.loads(json.dumps(self.manifest))
        revised["correction"] = {"supersedes": json.loads(expected("complete", self.manifest, package))["release_id"], "reason": "synthetic correction"}
        corrected = run(revised)
        for name, manifest, status in (("complete", self.manifest, complete), ("partial", partial, missing), ("corrected", revised, corrected)):
            actual = (self.output / status["release_id"] / "report.json").read_bytes()
            oracle = expected(name, manifest, package)
            self.assertEqual(actual, oracle)
            if name == "corrected":
                self.assertEqual(canonical(json.loads(actual)) + b"\n", oracle)
                for field in ("release_id", "manifest_ref"):
                    altered = json.loads(actual); altered[field] = "0" * 64
                    self.assertNotEqual(canonical(altered) + b"\n", oracle)
                altered = json.loads(actual); altered["correction"]["supersedes"] = "0" * 64
                self.assertNotEqual(canonical(altered) + b"\n", oracle)
                altered = json.loads(actual); altered["score"]["numerator"] += 1
                self.assertNotEqual(canonical(altered) + b"\n", oracle)
