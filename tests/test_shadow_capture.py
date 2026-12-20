"""Private shadow capture tests; all transports and clocks are synthetic."""
from datetime import datetime, timedelta, timezone
import io
import json
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import shadow_capture as shadow
from mad_index.collect import ioda_bgp, ofr, stb_rail
import test_stb_rail

UTC = timezone.utc


class Response(io.BytesIO):
    status = 200

    def __init__(self, url, data):
        super().__init__(data)
        self.url = url
        self.headers = {}

    def geturl(self):
        return self.url


def payload(url):
    parsed = urlsplit(url)
    query = parse_qs(parsed.query)
    if url.startswith(shadow.CANONICAL) or url.startswith(shadow.MIRROR):
        return json.dumps({"title": "synthetic", "catalogVersion": "1", "dateReleased": "2026-12-29T00:00:00Z", "count": 1, "vulnerabilities": [{"cveID": "CVE-2026-1000", "dateAdded": "2026-12-22"}]}).encode()
    if url == shadow.OFR:
        rows = [f"2026-12-{day:02},1,0,0,0,0,0,0,0,0" for day in (21, 22, 23, 24)]
        return (",".join(ofr.HEADER) + "\n" + "\n".join(rows) + "\n").encode()
    if url.startswith(shadow.GFZ):
        first = datetime(2026, 12, 21, tzinfo=UTC)
        times = [(first+timedelta(hours=3*i)).strftime("%Y-%m-%dT%H:%M:%SZ") for i in range(56)]
        return json.dumps({"meta": {"license": "CC BY 4.0", "source": "GFZ Potsdam"}, "datetime": times, "Kp": [0]*56, "status": ["def"]*56}).encode()
    if url.startswith(ioda_bgp.ENDPOINT):
        a, b, points = (int(query[k][0]) for k in ("from", "until", "maxPoints"))
        series = [{"entityCode": c, "entityType": "country", "datasource": "bgp", "from": a, "until": b, "step": 300, "nativeStep": 300, "values": [100]*points} for c in ioda_bgp.COUNTRIES]
        return json.dumps({"data": [series]}).encode()
    if url.startswith(stb_rail.ENDPOINT):
        friday = datetime(2026, 12, 25).date()
        rows = [test_stb_rail.row(friday, c) for c in stb_rail.CARRIERS]
        return json.dumps({"total_count": 4, "results": rows}).encode()
    raise AssertionError("unexpected URL")


class ShadowCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.cutoff = shadow.SLOTS[0]
        self.current = self.cutoff - timedelta(minutes=20)
        self.requests = []

    def tearDown(self):
        self.temp.cleanup()

    def clock(self):
        return self.current

    def opener(self, url, timeout):
        self.requests.append((url, timeout))
        return Response(url, payload(url))

    def status(self):
        return json.loads((self.root / "2027-01-01" / "status.json").read_text())

    def test_schedule_and_calendar(self):
        self.assertEqual([x.date().isoformat() for x in shadow.SLOTS], ["2027-01-01", "2027-01-08", "2027-01-15", "2027-01-22", "2027-01-29", "2027-02-05", "2027-02-12", "2027-02-19"])
        start, end, requests = shadow.plan(self.cutoff)
        self.assertEqual((start.isoformat(), end.isoformat(), len(requests)), ("2026-12-21", "2026-12-28", 7))
        self.assertEqual([r[2]["maxPoints"] for r in requests if r[0].startswith("ioda")], [8064, 2016])
        calendar = json.loads((shadow.REPO / "methodology/shadow-calendar-2027.json").read_text())
        self.assertEqual([d for d in calendar["full_closures"] if d.startswith("2027")], ["2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"])

    def test_success_and_immutable_duplicate(self):
        self.assertEqual(shadow.capture(self.root, self.cutoff, self.clock, self.opener), "captured")
        status = self.status()
        self.assertEqual(len(self.requests), 7)
        self.assertEqual(status["sources"]["ucdp_ged"]["reason"], "annual_release_unavailable")
        for name in ("cisa_kev", "ofr_fsi", "gfz_kp", "ioda_bgp", "stb_rail"):
            self.assertTrue(status["sources"][name]["eligible"], name)
        self.assertEqual(status["sources"]["gfz_kp"]["value"], 0)
        original = (self.root / "2027-01-01" / "status.json").read_bytes()
        self.assertEqual(shadow.capture(self.root, self.cutoff, self.clock, self.opener), "already_claimed")
        self.assertEqual((self.root / "2027-01-01" / "status.json").read_bytes(), original)

    def test_late_and_missed_reconciliation(self):
        self.current = shadow.SLOTS[2] + timedelta(minutes=1)
        self.assertEqual(shadow.run_scheduled(self.root, self.clock, self.opener), "no_active_slot")
        self.assertFalse(self.requests)
        for cutoff in shadow.SLOTS[:3]:
            self.assertEqual(json.loads((self.root / cutoff.date().isoformat() / "status.json").read_text())["status"], "missed")

    def test_fallback_and_invalid_schema_stop(self):
        def opener(url, timeout):
            self.requests.append((url, timeout))
            if url == shadow.CANONICAL:
                raise OSError("synthetic failure")
            if url == shadow.OFR:
                return Response(url, b"bad")
            return Response(url, payload(url))
        shadow.capture(self.root, self.cutoff, self.clock, opener)
        status = self.status()
        self.assertEqual(len(self.requests), 8)
        self.assertEqual(status["sources"]["ofr_fsi"]["reason"], "invalid_or_incomplete")
        self.assertTrue(status["sources"]["gfz_kp"]["eligible"])

    def test_cutoff_crossing_and_reference_integrity(self):
        def late(url, timeout):
            self.current = self.cutoff
            return Response(url, payload(url))
        shadow.capture(self.root, self.cutoff, self.clock, late)
        self.assertFalse(self.status()["sources"]["cisa_kev"]["eligible"])
        self.assertEqual(len(self.status()["attempts"]), 1)
        with self.assertRaises((OSError, ValueError)):
            shadow.load_references(self.root)

    def test_caps_redirect_and_interrupted_claim(self):
        with patch.object(shadow, "MAX_BYTES", 50):
            shadow.capture(self.root, self.cutoff, self.clock, self.opener)
        status = self.status()
        self.assertEqual(len(status["attempts"]), 1)
        self.assertEqual(status["attempts"][0]["bytes"], 50)
        self.assertEqual((self.root / "2027-01-01" / "kev.partial.bin").stat().st_size, 50)
        self.assertEqual(status["attempts"][0]["sha256"], hashlib.sha256((self.root / "2027-01-01" / "kev.partial.bin").read_bytes()).hexdigest())
        self.assertEqual(shadow.capture(self.root, self.cutoff, self.clock, self.opener), "already_claimed")

    def test_reference_pin_validation_and_diagnostic(self):
        root = self.root / "repo"
        protocol_dir = root / "plans/validation-shadow"
        protocol_dir.mkdir(parents=True)
        reference_dir = self.root / "references"
        reference_dir.mkdir()
        metrics = ("CYB-01", "FIN-01", "HAZ-KP-01", "NET-BGP-VIS-01", "LOG-STB-01", "GEO-UCDP-WEEK-01")
        hashes = {}
        for metric in metrics:
            manifest = {"metric": metric, "method_id": "MAD-experimental-6", "config_hash": "x", "synthetic_test": False, "start": "2023-01-02", "end_exclusive": "2025-12-29", "eligible": [{"numerator": i%2, "denominator": 1} for i in range(104)]}
            raw = json.dumps(manifest).encode()
            (reference_dir / ("reference_" + metric + ".json")).write_bytes(raw)
            hashes[metric] = hashlib.sha256(raw).hexdigest()
        identity = json.dumps({"references": hashes}).encode()
        (reference_dir / "identity.json").write_bytes(identity)
        protocol = json.dumps({"reference_sha256": hashes, "reference_release_id": hashlib.sha256(identity).hexdigest(), "method_sha256": "x", "reference_start": "2023-01-02", "reference_end_exclusive": "2025-12-29"}).encode()
        (protocol_dir / "protocol.json").write_bytes(protocol)
        (root / "methodology").mkdir()
        (root / "methodology/shadow-calendar-2027.json").write_bytes(b"{}")
        with patch.object(shadow, "REPO", root), patch.object(shadow, "PROTOCOL_SHA256", hashlib.sha256(protocol).hexdigest()), patch.object(shadow, "CALENDAR_SHA256", hashlib.sha256(b"{}").hexdigest()):
            refs = shadow.load_references(reference_dir)
            sources = {s: {"eligible": False} for s in ("cisa_kev", "ofr_fsi", "gfz_kp", "ioda_bgp", "stb_rail", "ucdp_ged")}
            sources["cisa_kev"] = {"eligible": True, "event_count": 0}
            result = shadow._diagnostic(sources, refs[0])
            self.assertIsNone(result["score"])
            self.assertEqual(result["percentiles"]["CYB-01"], {"numerator": 25, "denominator": 1})
            (reference_dir / "reference_CYB-01.json").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                shadow.load_references(reference_dir)

    def test_truncated_length_and_request_deadline(self):
        def opener(url, timeout):
            response = Response(url, payload(url))
            if url == shadow.CANONICAL:
                response.headers["Content-Length"] = str(len(response.getvalue()) + 1)
            return response
        shadow.capture(self.root, self.cutoff, self.clock, opener)
        first = self.status()["attempts"][0]
        self.assertFalse(first["transfer_complete"])
        self.assertIn("content_length_mismatch", first["reason"])
        self.assertIsNotNone(first["receipt_utc"])
        self.assertIsNotNone(first["failure_utc"])
        self.assertTrue(self.status()["sources"]["ofr_fsi"]["eligible"])

    def test_request_total_deadline_and_interrupted_reconciliation(self):
        def slow(url, timeout):
            self.current += timedelta(seconds=31)
            return Response(url, payload(url))
        shadow.capture(self.root, self.cutoff, self.clock, slow)
        self.assertFalse(self.status()["attempts"][0]["transfer_complete"])
        self.assertIn("request_deadline", self.status()["attempts"][0]["reason"])
        other = self.root / shadow.SLOTS[1].date().isoformat()
        other.mkdir()
        (other / "status.json").write_text('{"status":"in_progress"}')
        self.current = shadow.SLOTS[1] + timedelta(minutes=1)
        shadow.run_scheduled(self.root, self.clock, self.opener)
        self.assertEqual(json.loads((other / "status.json").read_text())["status"], "in_progress")
        self.assertEqual(json.loads((other / "reconciliation.json").read_text())["status"], "unresolved_in_progress")
