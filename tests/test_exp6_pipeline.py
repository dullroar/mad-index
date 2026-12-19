"""Offline six-source CLI with synthetic, fully validated source snapshots."""
from contextlib import redirect_stdout
from datetime import date, datetime, timedelta, timezone
import csv
import hashlib
import io
import json
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from mad_index.cli import main
from mad_index.collect import gfz_kp, ioda_bgp, kev, ofr, stb_rail, ucdp_ged
from mad_index.config import load_method
from mad_index.registry import load_registry
from mad_index.store import Store
import test_ioda_bgp
import test_stb_rail

ROOT = Path(__file__).resolve().parents[1]
UTC = timezone.utc


class ExperimentalSixPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # A full-size synthetic archive exercises the public parser without
        # weakening its count, year, schema or integrity checks.
        content = io.StringIO(newline="")
        writer = csv.DictWriter(content, fieldnames=ucdp_ged.FIELDS, lineterminator="\n")
        writer.writeheader()
        for i in range(417968):
            if i < 37:
                day = date(1989 + i, 1, 2)
            elif i < 193:
                day = date(2023, 1, 2) + timedelta(weeks=i-37)
            else:
                day = date(2000, 1, 2)
            row = dict.fromkeys(ucdp_ged.FIELDS, "")
            stamp = day.isoformat() + " 00:00:00.000"
            row.update(id=str(i+1), year=str(day.year), type_of_violence="1", date_prec="1", date_start=stamp, date_end=stamp)
            writer.writerow(row)
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(ucdp_ged.MEMBER, content.getvalue().encode())
        cls.ged = raw.getvalue()
        cls.ioda = test_ioda_bgp.bundle()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.method_path = ROOT / "methodology/experimental-6.yaml"
        self.schema_path = ROOT / "methodology/experimental-6.schema.json"
        self.registry_path = ROOT / "sources/experimental-6.yaml"
        self.method, cfg = load_method(self.method_path, self.registry_path, self.schema_path)
        self.sources = {s["source_id"]: s for s in load_registry(self.registry_path)["sources"]}
        seen = datetime(2026, 12, 19, tzinfo=UTC)
        release = datetime(2026, 12, 18, tzinfo=UTC)
        start = date(2023, 1, 2)
        entries = []
        for i in range(156):
            for _ in range(1 + i % 2):
                entries.append({"cveID": f"CVE-2023-{1000+len(entries)}", "dateAdded": (start+timedelta(weeks=i)).isoformat()})
        catalog = json.dumps({"title": "synthetic", "catalogVersion": "1", "dateReleased": release.isoformat(), "count": len(entries), "vulnerabilities": entries}).encode()
        rows = []
        day = start
        while day < date(2025, 12, 29):
            if day.weekday() < 5:
                rows.append(day.isoformat() + "," + str(((day-start).days//7)%2) + "," + ",".join(["0"]*8))
            day += timedelta(days=1)
        fsi = (",".join(ofr.HEADER) + "\n" + "\n".join(rows) + "\n").encode()
        times = [datetime(2023, 1, 2, tzinfo=UTC) + timedelta(hours=3*i) for i in range(156*56)]
        kp = json.dumps({"meta": {"license": "CC BY 4.0", "source": "GFZ Potsdam"}, "datetime": [x.strftime("%Y-%m-%dT%H:%M:%SZ") for x in times], "Kp": [7 if (i//56)%2 else 0 for i in range(len(times))], "status": ["def"]*len(times)}).encode()
        rail_rows = [test_stb_rail.row(start + timedelta(weeks=i, days=4), c, str(1 + i%2)) for i in range(156) for c in stb_rail.CARRIERS]
        rail = test_stb_rail.bundle(rail_rows)
        inputs = [("cisa_kev", catalog, kev.valid_catalog, "1", "current", release),
                  ("ofr_fsi", fsi, ofr.valid_schema, "1", "current", None),
                  ("gfz_kp", kp, gfz_kp.valid_schema, "1", "current", None),
                  ("ioda_bgp", self.ioda, ioda_bgp.valid_schema, "IODA-BGP-visibility-v1", "archive", None),
                  ("stb_rail", rail, stb_rail.valid_schema, "STB-EP724-system-dwell-v1", "archive", None),
                  ("ucdp_ged", self.ged, ucdp_ged.valid_schema, "UCDP-GED-26.1", "archive", None)]
        store = Store(self.root / "blobs", self.root / "history.db")
        pins = {}
        for sid, data, validator, version, mode, released in inputs:
            rid = store.record(self.sources[sid], data, run_id="synthetic", source_version=version, config_hash=cfg, retrieved_at=seen, source_release_at=released, schema="test", validator=validator, request=self.sources[sid]["endpoint"])
            pins[sid] = {"retrieval_id": rid, "sha256": hashlib.sha256(data).hexdigest(), "snapshot_mode": mode}
        store.close()
        self.manifest = {"version": 3, "config_sha256": cfg, "week_start": "2025-11-03", "cutoff": "2025-11-14T18:00:00Z", "vintage": "retrospective", "evaluated_at": "2026-12-20T00:00:00Z", "inputs": pins, "reference_inputs": json.loads(json.dumps(pins)), "kev_coverage_start": "2023-01-02", "kev_coverage_end": "2025-12-29", "reference_coverage_start": "2023-01-02", "reference_coverage_end": "2025-12-29", "history_weeks": 1, "correction": None}
        self.path, self.output = self.root / "manifest.json", self.root / "output"

    def tearDown(self):
        self.tmp.cleanup()

    def invoke(self, command, manifest):
        self.path.write_text(json.dumps(manifest), encoding="utf-8")
        args = [command, "--method", str(self.method_path), "--schema", str(self.schema_path), "--registry", str(self.registry_path), "--manifest", str(self.path), "--blobs", str(self.root / "blobs"), "--history", str(self.root / "history.db"), "--output", str(self.output), "--status", str(self.root / "status.json")]
        if command == "replay":
            args.append("--offline")
        stdout = io.StringIO()
        with patch.object(socket, "socket", side_effect=AssertionError("network forbidden")), redirect_stdout(stdout):
            code = main(args)
        return code, json.loads(stdout.getvalue())

    def test_cli_complete_partial_asof_and_replay(self):
        code, result = self.invoke("render", self.manifest)
        self.assertEqual(code, 0)
        doc = json.loads((self.output / result["release_id"] / "report.json").read_bytes())
        self.assertEqual((doc["schema_version"], doc["coverage"]), (3, {"eligible": 6, "target": 6}))
        self.assertEqual(doc["score"], {"numerator": 3875, "denominator": 117})
        self.assertEqual(doc["domains"][3]["valid_count"], 840)
        self.assertEqual(doc["domains"][4]["provenance"]["coverage_start"], "2025-11-01")
        self.assertEqual(doc["domains"][5]["diagnostics"][0][0], "contained")
        replay_code, replay = self.invoke("replay", self.manifest)
        self.assertEqual((replay_code, replay["release_id"], replay["hashes"]), (0, result["release_id"], result["hashes"]))
        partial = json.loads(json.dumps(self.manifest)); partial["inputs"]["stb_rail"] = None
        code, p = self.invoke("render", partial)
        self.assertEqual(code, 2)
        self.assertEqual(json.loads((self.output / p["release_id"] / "report.json").read_bytes())["coverage"], {"eligible": 5, "target": 6})
        asof = json.loads(json.dumps(self.manifest)); asof["vintage"] = "as-of"
        code, a = self.invoke("render", asof)
        self.assertEqual(code, 2)
        doc = json.loads((self.output / a["release_id"] / "report.json").read_bytes())
        self.assertEqual([d["reason"] for d in doc["domains"][3:]], ["ioda_bgp_as_of_unqualified", "stb_rail_as_of_unqualified", "ucdp_ged_as_of_unqualified"])
        early = json.loads(json.dumps(asof))
        early.update(week_start="2026-12-14", cutoff="2026-12-25T18:00:00Z", evaluated_at="2026-12-26T00:00:00Z")
        code, result = self.invoke("render", early)
        self.assertEqual(code, 2)
        doc = json.loads((self.output / result["release_id"] / "report.json").read_bytes())
        self.assertEqual([d["reason"] for d in doc["domains"][3:]], ["ioda_bgp_as_of_unqualified", "stb_rail_as_of_unqualified", "ucdp_ged_as_of_unqualified"])

    def test_manifest_rejects_invalid_scoped_pins(self):
        for change in (lambda m: m.update(version=2), lambda m: m["inputs"]["stb_rail"].update(snapshot_mode="current"), lambda m: m["reference_inputs"].pop("ioda_bgp"), lambda m: m["inputs"]["stb_rail"].update(retrieval_id=m["inputs"]["ioda_bgp"]["retrieval_id"])):
            manifest = json.loads(json.dumps(self.manifest)); change(manifest)
            self.assertEqual(self.invoke("render", manifest)[0], 3)
