"""Offline pinned-input edition pipeline. No source retrieval occurs here."""
import hashlib
import json
import re
from datetime import date, datetime, timedelta, timezone

from .config import canonical_hash, validate_roster
from .registry import validate_registry, permits_use
from .normalize.records import load_snapshot, select_snapshot, Selection, SCOPED
from .normalize.weekly import aggregate
from .normalize.weeks import bounds
from .score.baseline import build_reference
from .score.composite import score
from .render.report import render, _encode
from dataclasses import replace, asdict
from pathlib import Path


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def instant(value):
    if not isinstance(value, str):
        raise ValueError("UTC time required")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() != timedelta(0):
        raise ValueError("UTC time required")
    return result.astimezone(timezone.utc)


def canonical_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("canonical date required")
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("canonical date required")
    return result


def validate_manifest(manifest, method):
    validate_roster(method)
    fields = {"version", "config_sha256", "week_start", "cutoff", "vintage", "evaluated_at", "inputs", "reference_inputs", "kev_coverage_start", "kev_coverage_end", "reference_coverage_start", "reference_coverage_end", "history_weeks", "correction"}
    versions = {"MAD-experimental-2": 1, "MAD-experimental-3": 2, "MAD-experimental-6": 3}
    if not isinstance(manifest, dict) or set(manifest) != fields or type(manifest["version"]) is not int or manifest["version"] != versions[method["method_id"]]:
        raise ValueError("invalid manifest fields")
    if manifest["config_sha256"] != canonical_hash(method) or manifest["vintage"] not in ("as-of", "retrospective"):
        raise ValueError("method or vintage mismatch")
    start = canonical_date(manifest["week_start"])
    evaluation = instant(manifest["evaluated_at"])
    _, cutoff = bounds(start, evaluation)
    if instant(manifest["cutoff"]) != cutoff:
        raise ValueError("cutoff mismatch")
    coverage_start, coverage_end = canonical_date(manifest["kev_coverage_start"]), canonical_date(manifest["kev_coverage_end"])
    if coverage_start >= coverage_end:
        raise ValueError("invalid coverage")
    for field in ("inputs", "reference_inputs"):
      inputs = manifest[field]
      if not isinstance(inputs, dict) or set(inputs) != {m["source_id"] for m in method["metrics"]}:
          raise ValueError("invalid input roster")
      for sid, pin in inputs.items():
        if pin is None:
            continue
        if (not isinstance(pin, dict) or set(pin) != {"retrieval_id", "sha256", "snapshot_mode"}
                or type(pin["retrieval_id"]) is not int or pin["retrieval_id"] <= 0
                or (pin["sha256"] is not None and (not isinstance(pin["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", pin["sha256"])))
                or pin["snapshot_mode"] not in ("current", "archive")):
            raise ValueError("invalid input pin")
        if sid in SCOPED and pin["snapshot_mode"] != "archive":
            raise ValueError("scoped inputs require archive mode")
    if type(manifest["history_weeks"]) is not int or not 1 <= manifest["history_weeks"] <= 13:
        raise ValueError("invalid history length")
    if canonical_date(manifest["reference_coverage_start"]) >= canonical_date(manifest["reference_coverage_end"]):
        raise ValueError("invalid reference coverage")
    correction = manifest["correction"]
    if correction is not None and (not isinstance(correction, dict) or set(correction) != {"supersedes", "reason"} or not all(isinstance(v, str) and v.strip() for v in correction.values())):
        raise ValueError("invalid correction")
    return start, cutoff, evaluation, coverage_start, coverage_end


def run(store, registry, method, manifest):
    """Return deterministic release artifacts and status from exact pinned records."""
    start, cutoff, evaluation, coverage_start, coverage_end = validate_manifest(manifest, method)
    validate_registry(registry)
    sources = {s["source_id"]: s for s in registry["sources"]}
    required = {m["source_id"] for m in method["metrics"]}
    allowed = ({"cisa_kev", "ofr_fsi", "ioda", "gdacs", "imf_portwatch", "acled"}
               if method["method_id"] == "MAD-experimental-2" else required)
    if set(sources) != allowed or any(not all(permits_use(sources[sid], use) for use in ("retention", "transformation", "replay")) for sid in required):
        raise ValueError("invalid registry pairing or permissions")
    cfg = manifest["config_sha256"]
    records = {r["retrieval_id"]: r for r in store.records()}
    cache = {}
    def load(sid, pin):
        if pin is None:
            return None
        record = records.get(pin["retrieval_id"])
        if not record or record.get("sha256") != pin["sha256"] or record.get("source_id") != sid or record.get("config_hash") != cfg:
            raise ValueError("input pin mismatch")
        if instant(record.get("first_seen_at")) > evaluation:
            raise ValueError("evaluation predates receipt")
        if record.get("status") != "ok":
            if pin["sha256"] is not None:
                raise ValueError("failed receipt has hash")
            return None
        if pin["sha256"] is None:
            raise ValueError("successful receipt needs hash")
        key = (sid, pin["retrieval_id"], pin["sha256"], pin["snapshot_mode"])
        if key in cache:
            return cache[key]
        item = load_snapshot(store, sources[sid], pin["retrieval_id"], vintage="retrospective", snapshot_mode=pin["snapshot_mode"])
        if item.first_seen_at > evaluation:
            raise ValueError("evaluation predates retrieval")
        cache[key] = item
        return item
    snapshots = {sid: load(sid, pin) for sid, pin in manifest["inputs"].items()}
    ref_snapshots = {sid: load(sid, pin) for sid, pin in manifest["reference_inputs"].items()}
    ref_start = date.fromisoformat(method["reference"]["start"])
    ref_end = date.fromisoformat(method["reference"]["end_exclusive"])
    references = {}
    for metric, sid in ((m["id"], m["source_id"]) for m in method["metrics"]):
        selected = select_snapshot([ref_snapshots[sid]] if ref_snapshots[sid] else [], source_id=sid, config_hash=cfg, vintage="retrospective")
        weeks = []
        current = ref_start
        while current < ref_end:
            weeks.append(aggregate(selected, metric, current, evaluated_at=evaluation, config_hash=cfg,
                                   calendar=method["calendar"], coverage_start=date.fromisoformat(manifest["reference_coverage_start"]), coverage_end=date.fromisoformat(manifest["reference_coverage_end"])))
            current += timedelta(days=7)
        references[metric] = build_reference(weeks, method=method, metric=metric)
    def edition(day):
      _, week_cutoff = bounds(day, evaluation)
      weekly = []
      for metric, sid in ((m["id"], m["source_id"]) for m in method["metrics"]):
        original = snapshots[sid]
        if (sid == "gfz_kp" or sid in SCOPED) and manifest["vintage"] == "as-of":
            selected = Selection(None, "missing", "gfz_as_of_unqualified" if sid == "gfz_kp" else sid + "_as_of_unqualified", "as-of", week_cutoff)
        elif original is None or (manifest["vintage"] == "as-of" and original.first_seen_at > week_cutoff):
            pin = manifest["inputs"][sid]
            failed_reason = records[pin["retrieval_id"]].get("failure") if pin else None
            allowed_reasons = {"timeout", "transport", "http", "truncated", "schema", "corrupt", "storage", "invalid_release_time"}
            reason = ("input_not_supplied" if pin is None else "retrieval_failed_" + (failed_reason if failed_reason in allowed_reasons else "unknown")) if original is None else "not_available_at_cutoff"
            selected = Selection(None, "missing", reason, manifest["vintage"], week_cutoff if manifest["vintage"] == "as-of" else None)
        else:
            item = replace(original, vintage=manifest["vintage"])
            selected = select_snapshot([item], source_id=sid, config_hash=cfg, vintage=manifest["vintage"], cutoff=week_cutoff if manifest["vintage"] == "as-of" else None)
        weekly.append(aggregate(selected, metric, day, evaluated_at=evaluation, config_hash=cfg,
                                calendar=method["calendar"], coverage_start=coverage_start, coverage_end=coverage_end))
      return score(method, weekly, references)
    history = [edition(start - timedelta(weeks=i)) for i in reversed(range(manifest["history_weeks"]))]
    result = history[-1]
    package = Path(__file__).resolve().parent
    code_files = sorted(package.rglob("*.py"))
    code_hash = hashlib.sha256(canonical({str(p.relative_to(package)).replace("\\", "/"): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in code_files})).hexdigest()
    identity = {"manifest": manifest, "references": {k: v.sha256 for k, v in references.items()}, "registry_sha256": hashlib.sha256(canonical(registry)).hexdigest(), "code_sha256": code_hash, "schema_version": manifest["version"]}
    release_id = hashlib.sha256(canonical(identity)).hexdigest()
    artifacts = render(result, references, release_id=release_id, manifest_ref=hashlib.sha256(canonical(manifest)).hexdigest(), correction=manifest["correction"], history=history)
    artifacts.update({"reference_" + key: value.manifest_bytes for key, value in references.items()})
    artifacts["identity"] = canonical(identity)
    artifacts["normalized"] = canonical(_encode({"inputs": manifest["inputs"], "reference_inputs": manifest["reference_inputs"], "receipts": [records[group[m["source_id"]]["retrieval_id"]] for group in (manifest["inputs"], manifest["reference_inputs"]) for m in method["metrics"] if group[m["source_id"]] is not None], "edition_snapshots": {sid: asdict(item) if item else None for sid, item in snapshots.items()}, "reference_snapshots": {sid: asdict(item) if item else None for sid, item in ref_snapshots.items()}}))
    report_data = json.loads(artifacts["json"])
    artifacts["score"] = canonical({"release_id": release_id, "status": "complete" if result.value is not None else "incomplete", "score": report_data["score"], "domains": report_data["domains"], "bounds": report_data["bounds"], "coverage": report_data["coverage"], "report_sha256": hashlib.sha256(artifacts["json"]).hexdigest()})
    return release_id, artifacts, "complete" if result.value is not None else "incomplete"
