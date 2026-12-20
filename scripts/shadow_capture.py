"""Finite private cutoff-time source captures. No scoring or publication.

Run me when: an authorized finite private shadow slot is due.

Only --scheduled performs network requests. --dry-run prints the finite plan.
Run with an absolute --root outside the repository. Slot claims are immutable;
an interrupted claim is never retried or backdated.
"""
import argparse
import base64
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from mad_index.collect import gfz_kp, ioda_bgp, kev, ofr, stb_rail
from mad_index.score.composite import arithmetic_summary

UTC = timezone.utc
FIRST = datetime(2027, 1, 1, 18, tzinfo=UTC)
SLOTS = tuple(FIRST + timedelta(weeks=i) for i in range(8))
MAX_BYTES = 12_000_000
MAX_REQUESTS = 8
PROTOCOL_SHA256 = "058e54e84e0f5287ba8d150f533245bee441c1338b7d25647ab64676b3ab197c"
CALENDAR_SHA256 = "d347c178ef318d4b8a895c170b7b120cffc9f975467942b765f7c097b06141f8"
CANONICAL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
MIRROR = "https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json"
OFR = "https://www.financialresearch.gov/financial-stress-index/data/fsi.csv"
GFZ = "https://kp.gfz.de/app/json/"


def plan(cutoff):
    if cutoff not in SLOTS:
        raise ValueError("unknown slot")
    start = (cutoff - timedelta(days=11)).date()
    end = start + timedelta(days=7)
    first = datetime.combine(start, datetime.min.time(), UTC)
    last = datetime.combine(end, datetime.min.time(), UTC)
    gfz = {"start": first.strftime("%Y-%m-%dT%H:%M:%SZ"), "end": (last-timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ"), "index": "Kp", "status": "def"}
    chunks = [(first-timedelta(weeks=4), first), (first, last)]
    ioda = [{"from": int(a.timestamp()), "until": int(b.timestamp()), "datasource": "bgp", "maxPoints": int((b-a).total_seconds())//300} for a, b in chunks]
    fixed = stb_rail.WHERE.split(" AND report_period_end_date_analytics>=date'")[0]
    where = fixed + f" AND report_period_end_date_analytics>=date'{start+timedelta(days=4)}' AND report_period_end_date_analytics<date'{end-timedelta(days=2)}'"
    rail = {"select": stb_rail.FIELDS, "where": where, "order_by": "report_period_end_date_analytics ASC,railroad_mark ASC", "limit": 100, "offset": 0}
    return start, end, [("kev", CANONICAL, {}), ("ofr", OFR, {}), ("gfz", GFZ, gfz), ("ioda-0", ioda_bgp.ENDPOINT, ioda[0]), ("ioda-1", ioda_bgp.ENDPOINT, ioda[1]), ("stb-0", stb_rail.ENDPOINT, rail), ("stb-repeat", stb_rail.ENDPOINT, rail)]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def now_utc():
    return datetime.now(UTC)


def transport(url, timeout):
    return urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url, headers={"User-Agent": "MAD-private-shadow/1"}), timeout=timeout)


def _write(path, obj):
    temporary = path.with_suffix(".tmp")
    with temporary.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(obj, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def _save(path, data):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def _claim(root, cutoff, status, references=None):
    directory = root / cutoff.date().isoformat()
    try:
        directory.mkdir()
    except FileExistsError:
        return None
    initial = {"slot": cutoff.isoformat(), "status": status}
    if references is not None:
        initial.update(reference_sha256=references[1], reference_release_id=references[2], identity=references[3])
    _write(directory / "status.json", initial)
    return directory


def _bundle(source, entries):
    return json.dumps({"version": 1, "source_id": source, "pages": entries}, separators=(",", ":")).encode()


def _entry(label, attempt, raw):
    return {"label": label, "url": attempt["url"], "params": attempt["params"], "receipt_utc": attempt["receipt_utc"], "sha256": attempt["sha256"], "data_base64": base64.b64encode(raw).decode("ascii")}


def _exact(value):
    if value is None:
        return None
    value = Fraction(value)
    return {"numerator": value.numerator, "denominator": value.denominator}


def load_references(directory):
    protocol_bytes = (REPO / "plans/validation-shadow/protocol.json").read_bytes()
    calendar_bytes = (REPO / "methodology/shadow-calendar-2027.json").read_bytes()
    if hashlib.sha256(protocol_bytes).hexdigest() != PROTOCOL_SHA256 or hashlib.sha256(calendar_bytes).hexdigest() != CALENDAR_SHA256:
        raise ValueError("protocol or calendar digest mismatch")
    protocol = json.loads(protocol_bytes)
    identity_raw = (directory / "identity.json").read_bytes()
    if hashlib.sha256(identity_raw).hexdigest() != protocol["reference_release_id"]:
        raise ValueError("reference release identity mismatch")
    identity = json.loads(identity_raw)
    if identity.get("references") != protocol["reference_sha256"]:
        raise ValueError("reference identity mismatch")
    values = {}
    for metric, digest in protocol["reference_sha256"].items():
        raw = (directory / ("reference_" + metric + ".json")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("reference digest mismatch")
        manifest = json.loads(raw)
        if (manifest.get("metric") != metric or manifest.get("method_id") != "MAD-experimental-6"
                or manifest.get("config_hash") != protocol["method_sha256"] or manifest.get("synthetic_test") is not False
                or manifest.get("start") != protocol["reference_start"] or manifest.get("end_exclusive") != protocol["reference_end_exclusive"]):
            raise ValueError("reference identity mismatch")
        rows = manifest["eligible"]
        nums = tuple(Fraction(x["numerator"], x["denominator"]) for x in rows)
        if len(nums) < 104 or len(set(nums)) < 2:
            raise ValueError("invalid reference")
        values[metric] = nums
    if len(values) != 6:
        raise ValueError("incomplete references")
    package = REPO / "src/mad_index"
    files = {str(p.relative_to(package)).replace("\\", "/"): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in sorted(package.rglob("*.py"))}
    package_hash = hashlib.sha256(json.dumps(files, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    identities = {"protocol_sha256": PROTOCOL_SHA256, "calendar_sha256": CALENDAR_SHA256, "runner_sha256": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(), "package_sha256": package_hash}
    return values, protocol["reference_sha256"], protocol["reference_release_id"], identities


def _diagnostic(sources, references):
    mapping = {"cisa_kev": "CYB-01", "ofr_fsi": "FIN-01", "gfz_kp": "HAZ-KP-01", "ioda_bgp": "NET-BGP-VIS-01", "stb_rail": "LOG-STB-01", "ucdp_ged": "GEO-UCDP-WEEK-01"}
    scores = []
    ranks = {}
    for sid, metric in mapping.items():
        source = sources[sid]
        if not source["eligible"]:
            ranks[metric] = None
            continue
        value = source.get("value", source.get("event_count"))
        if isinstance(value, dict):
            value = Fraction(value["numerator"], value["denominator"])
        ref = references[metric]
        rank = Fraction(100 * (2 * sum(x < value for x in ref) + sum(x == value for x in ref)), 2 * len(ref))
        ranks[metric] = _exact(rank)
        scores.append(rank)
    result = arithmetic_summary(scores, 6)
    return {"percentiles": ranks, "coverage": {"eligible": len(scores), "target": 6}, "score": None, "bounds": {"lower": _exact(result["lower"]), "upper": _exact(result["upper"])}, "breadth": result["breadth"], "concurrence": result["concurrence"], "concurrence_partial": bool(result["concurrence_partial"]), "label": "private diagnostic; source cutoff qualification pending"}


def _quality(start, end, cutoff, captured, calendar):
    result = {s: {"eligible": False, "reason": "missing"} for s in ("cisa_kev", "ofr_fsi", "gfz_kp", "ioda_bgp", "stb_rail", "ucdp_ged")}
    result["ucdp_ged"]["reason"] = "annual_release_unavailable"
    def record(sid, function):
        try:
            result[sid] = function()
        except (ValueError, KeyError, TypeError, OverflowError):
            result[sid] = {"eligible": False, "reason": "invalid_or_incomplete"}
    def source(label):
        attempt, raw = captured[label]
        if attempt["status"] != "ok":
            raise ValueError("request failed")
        return attempt, raw
    def check_kev():
        attempt, raw = source("kev")
        catalog = kev.parse_catalog(raw)
        if not datetime.combine(end, datetime.min.time(), UTC) <= catalog.released_at <= datetime.fromisoformat(attempt["receipt_utc"]):
            raise ValueError("stale or future release")
        return {"eligible": True, "reason": None, "event_count": sum(start <= date.fromisoformat(x["dateAdded"]) < end for x in catalog.entries), "source_release_at": catalog.released_at.isoformat()}
    def check_ofr():
        attempt, raw = source("ofr")
        values = ofr.parse(raw)
        receipt = datetime.fromisoformat(attempt["receipt_utc"])
        if any(day > receipt.date() for day in values):
            raise ValueError("future observation")
        snapshot = {"observations": values, "retrieval_id": 1, "first_seen_at": receipt}
        weekly = ofr.weekly(snapshot, calendar, start, cutoff=cutoff, vintage="as-of")
        return {"eligible": weekly["eligible"], "reason": weekly["reason"], "value": _exact(weekly["mean"]), "expected_count": len(weekly["expected"]), "valid_count": len(weekly["expected"])-len(weekly["missing"])}
    def check_gfz():
        _, raw = source("gfz")
        slots = gfz_kp.parse_slots(raw)
        first = datetime.combine(start, datetime.min.time(), UTC)
        expected = {first+timedelta(hours=3*i) for i in range(56)}
        valid = sum(1 for x in expected if x in slots and slots[x].eligible)
        if set(slots) - expected:
            raise ValueError("unexpected slot")
        return {"eligible": valid == 56, "reason": None if valid == 56 else "missing_slots", "value": 3 * sum(slots[x].value >= 7 for x in expected) if valid == 56 else None, "expected_count": 56, "valid_count": valid}
    def check_ioda():
        pages = [_entry("shadow-raw-00", *source("ioda-0")), _entry("shadow-raw-01", *source("ioda-1"))]
        weeks, _ = ioda_bgp.parse_period(_bundle("ioda_bgp", pages), start, end, label_prefix="shadow-raw")
        w = weeks[0]
        return {"eligible": w.value is not None, "reason": w.reason, "value": _exact(w.value), "expected_count": w.expected_count, "valid_count": w.valid_count, "diagnostics": list(w.diagnostics)}
    def check_stb():
        a, raw = source("stb-0")
        _, repeat = source("stb-repeat")
        if raw != repeat:
            raise ValueError("unstable response")
        weeks, _ = stb_rail.parse_period(_bundle("stb_rail", [_entry("shadow-0", a, raw)]), start, end, label_prefix="shadow")
        w = weeks[0]
        return {"eligible": w.value is not None, "reason": w.reason, "value": _exact(w.value), "expected_count": w.expected_count, "valid_count": w.valid_count, "coverage_start": w.coverage_start.isoformat(), "coverage_end": w.coverage_end.isoformat(), "diagnostics": list(w.diagnostics)}
    for sid, fn in (("cisa_kev", check_kev), ("ofr_fsi", check_ofr), ("gfz_kp", check_gfz), ("ioda_bgp", check_ioda), ("stb_rail", check_stb)):
        record(sid, fn)
    return result


def capture(root, cutoff, clock=now_utc, opener=transport, references=None):
    """Claim once and capture within a fixed slot. Returns a status string."""
    start, end, requests = plan(cutoff)
    current = clock()
    if current < cutoff-timedelta(minutes=30):
        return "not_started"
    if current >= cutoff:
        directory = _claim(root, cutoff, "missed", references)
        return "missed" if directory else "already_claimed"
    directory = _claim(root, cutoff, "in_progress", references)
    if directory is None:
        return "already_claimed"
    attempts, captured, transferred = [], {}, 0
    blocked = set()
    summary = {"slot": cutoff.isoformat(), "observation_start": start.isoformat(), "observation_end_exclusive": end.isoformat(), "status": "in_progress", "attempts": attempts}
    if references is not None:
        summary.update(reference_sha256=references[1], reference_release_id=references[2], identity=references[3])
    try:
        queue = list(requests)
        while queue and len(attempts) < MAX_REQUESTS:
            label, endpoint, params = queue.pop(0)
            group = label.split("-")[0]
            if group in blocked:
                continue
            url = endpoint + ("?" + urllib.parse.urlencode(params) if params else "")
            started = clock()
            deadline = min(cutoff, started + timedelta(seconds=30))
            monotonic_deadline = time.monotonic() + 30
            attempt = {"label": label, "url": url, "params": params, "started_utc": started.isoformat(), "receipt_utc": None, "failure_utc": None, "http_status": None, "declared_length": None, "transfer_complete": False, "bytes": 0, "sha256": None, "status": "failed", "reason": None}
            attempts.append(attempt)
            _write(directory / "status.json", summary)
            raw = bytearray()
            stop = False
            try:
                remaining = min((deadline-clock()).total_seconds(), monotonic_deadline-time.monotonic())
                if remaining <= 0 or transferred >= MAX_BYTES:
                    raise ValueError("deadline_or_byte_cap")
                with opener(url, min(30, remaining)) as response:
                    attempt["http_status"] = response.status
                    if response.geturl() != url:
                        raise ValueError("http_or_redirect")
                    if response.status != 200:
                        raise urllib.error.HTTPError(url, response.status, "HTTP failure", response.headers, None)
                    declared = response.headers.get("Content-Length")
                    if declared is not None:
                        if not declared.isascii() or not declared.isdecimal():
                            raise ValueError("invalid_content_length")
                        attempt["declared_length"] = int(declared)
                    while True:
                        if clock() >= deadline or time.monotonic() >= monotonic_deadline:
                            raise ValueError("request_deadline_reached")
                        if transferred >= MAX_BYTES:
                            raise ValueError("byte_cap")
                        sock = getattr(getattr(getattr(response, "fp", None), "raw", None), "_sock", None)
                        if sock is not None:
                            sock.settimeout(max(0.001, min((deadline-clock()).total_seconds(), monotonic_deadline-time.monotonic())))
                        chunk = response.read(min(65536, MAX_BYTES-transferred))
                        transferred += len(chunk)
                        raw.extend(chunk)
                        if transferred > MAX_BYTES:
                            raise ValueError("byte_cap")
                        if not chunk:
                            break
                attempt["receipt_utc"] = clock().isoformat()
                if clock() >= deadline or time.monotonic() >= monotonic_deadline:
                    raise ValueError("late_receipt")
                if declared is not None and len(raw) != int(declared):
                    raise ValueError("content_length_mismatch")
                attempt["transfer_complete"] = True
                attempt["bytes"] = len(raw)
                attempt["sha256"] = hashlib.sha256(raw).hexdigest()
                _save(directory / (label + ".bin"), raw)
                attempt["status"] = "ok"
                if label in ("kev", "kev-fallback"):
                    try:
                        catalog = kev.parse_catalog(bytes(raw))
                        if catalog.released_at > datetime.fromisoformat(attempt["receipt_utc"]):
                            raise ValueError("future release")
                    except ValueError:
                        attempt["status"], attempt["reason"] = "failed", "invalid_catalog"
                        stop = True
                elif label == "ofr":
                    ofr.parse(bytes(raw))
                elif label == "gfz":
                    gfz_kp.parse_slots(bytes(raw))
                elif label in ("ioda-0", "ioda-1"):
                    payload = json.loads(raw)
                    groups = payload["data"]
                    if not isinstance(groups, list) or any(not isinstance(g, list) for g in groups):
                        raise ValueError("invalid IODA groups")
                    series = [s for group in groups for s in group]
                    if len(series) != 5 or {s["entityCode"] for s in series} != set(ioda_bgp.COUNTRIES):
                        raise ValueError("invalid IODA roster")
                    for s in series:
                        if (s["entityType"] != "country" or s["datasource"] != "bgp" or
                                any(type(s[k]) is not int for k in ("from", "until", "step", "nativeStep")) or
                                (s["from"], s["until"], s["step"], s["nativeStep"]) != (params["from"], params["until"], 300, 300) or
                                not isinstance(s["values"], list) or len(s["values"]) != params["maxPoints"]):
                            raise ValueError("invalid IODA grid")
                elif label in ("stb-0", "stb-repeat"):
                    stb_rail.parse_period(_bundle("stb_rail", [_entry("shadow-0", attempt, bytes(raw))]), start, end, label_prefix="shadow")
            except Exception as exc:
                attempt["status"] = "failed"
                attempt["bytes"] = len(raw)
                attempt["failure_utc"] = clock().isoformat()
                attempt["reason"] = type(exc).__name__ + ": " + str(exc)[:160]
                if raw and attempt["sha256"] is None:
                    attempt["sha256"] = hashlib.sha256(raw).hexdigest()
                    _save(directory / (label + ".partial.bin"), raw)
                if isinstance(exc, urllib.error.HTTPError):
                    attempt["http_status"] = exc.code
                    stop = exc.code in (401, 403, 429) or 300 <= exc.code < 400
                stop = stop or isinstance(exc, (ValueError, KeyError, TypeError))
            captured[label] = (attempt, bytes(raw))
            if label == "kev" and attempt["status"] != "ok" and not stop and clock() < cutoff:
                queue.insert(0, ("kev-fallback", MIRROR, {}))
            if label == "kev-fallback":
                captured["kev"] = (attempt, bytes(raw))
            _write(directory / "status.json", summary)
            if stop:
                blocked.add(group)
            if clock() >= cutoff or transferred >= MAX_BYTES:
                break
        calendar = json.loads((REPO / "methodology/shadow-calendar-2027.json").read_text(encoding="utf-8"))
        summary["sources"] = _quality(start, end, cutoff, captured, calendar)
        if references is not None:
            values, digests, release, identities = references
            summary["reference_sha256"] = digests
            summary["reference_release_id"] = release
            summary["identity"] = identities
            summary["diagnostic"] = _diagnostic(summary["sources"], values)
        summary["status"] = "captured"
        summary["vintage"] = "as-of captured; source qualification and full basket remain pending"
        summary["finished_utc"] = clock().isoformat()
        summary["total_bytes"] = transferred
        _write(directory / "status.json", summary)
        return "captured"
    except Exception as exc:
        summary["status"] = "interrupted"
        summary["error"] = type(exc).__name__ + ": " + str(exc)[:160]
        _write(directory / "status.json", summary)
        return "interrupted"


def run_scheduled(root, clock=now_utc, opener=transport, references=None):
    now = clock()
    for cutoff in SLOTS:
        if now >= cutoff:
            directory = _claim(root, cutoff, "missed", references)
            if directory is None:
                directory = root / cutoff.date().isoformat()
                try:
                    state = json.loads((directory / "status.json").read_text(encoding="utf-8"))
                    if state.get("status") == "in_progress":
                        with (directory / "reconciliation.json").open("x", encoding="utf-8") as stream:
                            json.dump({"status": "unresolved_in_progress", "observed_utc": now.isoformat()}, stream)
                            stream.write("\n")
                            stream.flush()
                            os.fsync(stream.fileno())
                except (FileExistsError, FileNotFoundError, json.JSONDecodeError):
                    pass
    current = next((cutoff for cutoff in SLOTS if cutoff-timedelta(minutes=30) <= now < cutoff), None)
    return capture(root, current, clock, opener, references) if current else "no_active_slot"


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--reference-dir", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--scheduled", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    root = Path(args.root)
    reference_dir = Path(args.reference_dir)
    if any(not path.is_absolute() or path.resolve() == REPO or REPO in path.resolve().parents for path in (root, reference_dir)):
        parser.error("root and reference directory must be absolute paths outside the repository")
    if args.dry_run:
        print(json.dumps([{"cutoff": cutoff.isoformat(), "observation_start": plan(cutoff)[0].isoformat()} for cutoff in SLOTS]))
        return 0
    root.mkdir(parents=True, exist_ok=True)
    try:
        references = load_references(reference_dir)
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        now = now_utc()
        for cutoff in SLOTS:
            if now >= cutoff:
                _claim(root, cutoff, "missed")
        current = next((cutoff for cutoff in SLOTS if cutoff-timedelta(minutes=30) <= now < cutoff), None)
        if current:
            directory = _claim(root, current, "reference_invalid")
            if directory:
                _write(directory / "status.json", {"slot": current.isoformat(), "status": "reference_invalid", "error": type(exc).__name__})
        return 1
    run_scheduled(root, references=references)
    return 0


if __name__ == "__main__":
    sys.exit(main())
