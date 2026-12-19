"""Offline pinned-input edition pipeline. No source retrieval occurs here."""
import hashlib
import json
import re
from datetime import date, datetime, timedelta, timezone

from .config import canonical_hash
from .normalize.records import load_snapshot, select_snapshot, Selection
from .normalize.weekly import aggregate
from .normalize.weeks import bounds
from .score.baseline import build_reference
from .score.composite import score
from .render.report import render


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def instant(value):
    if not isinstance(value, str):
        raise ValueError("UTC time required")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() != timedelta(0):
        raise ValueError("UTC time required")
    return result.astimezone(timezone.utc)


def validate_manifest(manifest, method):
    fields = {"version", "config_sha256", "week_start", "cutoff", "vintage", "evaluated_at", "inputs", "kev_coverage_start", "kev_coverage_end", "correction"}
    if not isinstance(manifest, dict) or set(manifest) != fields or type(manifest["version"]) is not int or manifest["version"] != 1:
        raise ValueError("invalid manifest fields")
    if manifest["config_sha256"] != canonical_hash(method) or manifest["vintage"] not in ("as-of", "retrospective"):
        raise ValueError("method or vintage mismatch")
    start = date.fromisoformat(manifest["week_start"])
    evaluation = instant(manifest["evaluated_at"])
    _, cutoff = bounds(start, evaluation)
    if instant(manifest["cutoff"]) != cutoff:
        raise ValueError("cutoff mismatch")
    coverage_start, coverage_end = date.fromisoformat(manifest["kev_coverage_start"]), date.fromisoformat(manifest["kev_coverage_end"])
    if coverage_start >= coverage_end:
        raise ValueError("invalid coverage")
    inputs = manifest["inputs"]
    if not isinstance(inputs, dict) or set(inputs) != {"cisa_kev", "ofr_fsi"}:
        raise ValueError("invalid input roster")
    for pin in inputs.values():
        if (not isinstance(pin, dict) or set(pin) != {"retrieval_id", "sha256", "snapshot_mode"}
                or type(pin["retrieval_id"]) is not int or pin["retrieval_id"] <= 0
                or not isinstance(pin["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", pin["sha256"])
                or pin["snapshot_mode"] not in ("current", "archive")):
            raise ValueError("invalid input pin")
    correction = manifest["correction"]
    if correction is not None and (not isinstance(correction, dict) or set(correction) != {"supersedes", "reason"} or not all(isinstance(v, str) and v.strip() for v in correction.values())):
        raise ValueError("invalid correction")
    return start, cutoff, evaluation, coverage_start, coverage_end


def run(store, registry, method, manifest):
    """Return deterministic release artifacts and status from exact pinned records."""
    start, cutoff, evaluation, coverage_start, coverage_end = validate_manifest(manifest, method)
    sources = {s["source_id"]: s for s in registry["sources"]}
    cfg = manifest["config_sha256"]
    snapshots = {}
    records = {r["retrieval_id"]: r for r in store.records()}
    for sid, pin in manifest["inputs"].items():
        record = records.get(pin["retrieval_id"])
        if not record or record.get("sha256") != pin["sha256"] or record.get("source_id") != sid or record.get("config_hash") != cfg:
            raise ValueError("input pin mismatch")
        snapshots[sid] = load_snapshot(store, sources[sid], pin["retrieval_id"], vintage="retrospective", snapshot_mode=pin["snapshot_mode"])
        if snapshots[sid].first_seen_at > evaluation:
            raise ValueError("evaluation predates retrieval")
    ref_start = date.fromisoformat(method["reference"]["start"])
    ref_end = date.fromisoformat(method["reference"]["end_exclusive"])
    references = {}
    for metric, sid in (("CYB-01", "cisa_kev"), ("FIN-01", "ofr_fsi")):
        selected = select_snapshot([snapshots[sid]], source_id=sid, config_hash=cfg, vintage="retrospective")
        weeks = []
        current = ref_start
        while current < ref_end:
            weeks.append(aggregate(selected, metric, current, evaluated_at=evaluation, config_hash=cfg,
                                   calendar=method["calendar"], coverage_start=coverage_start, coverage_end=coverage_end))
            current += timedelta(days=7)
        references[metric] = build_reference(weeks, method=method, metric=metric)
    weekly = []
    for metric, sid in (("CYB-01", "cisa_kev"), ("FIN-01", "ofr_fsi")):
        original = snapshots[sid]
        if manifest["vintage"] == "as-of" and original.first_seen_at > cutoff:
            selected = Selection(None, "missing", "not_available_at_cutoff", "as-of", cutoff)
        else:
            from dataclasses import replace
            item = replace(original, vintage=manifest["vintage"])
            selected = select_snapshot([item], source_id=sid, config_hash=cfg, vintage=manifest["vintage"], cutoff=cutoff if manifest["vintage"] == "as-of" else None)
        weekly.append(aggregate(selected, metric, start, evaluated_at=evaluation, config_hash=cfg,
                                calendar=method["calendar"], coverage_start=coverage_start, coverage_end=coverage_end))
    result = score(method, weekly, references)
    identity = {"manifest": manifest, "references": {k: v.sha256 for k, v in references.items()}}
    release_id = hashlib.sha256(canonical(identity)).hexdigest()
    artifacts = render(result, references, release_id=release_id, manifest_ref=hashlib.sha256(canonical(manifest)).hexdigest(), correction=manifest["correction"])
    artifacts.update({"reference_" + key: value.manifest_bytes for key, value in references.items()})
    return release_id, artifacts, "complete" if result.value is not None else "incomplete"
