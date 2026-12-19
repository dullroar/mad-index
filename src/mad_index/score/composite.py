"""Exact experimental composite with fixed roster and explicit missingness."""
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import re
from statistics import median

from ..config import canonical_hash, validate_roster
from ..normalize.weekly import Weekly
from ..normalize.weeks import bounds
from datetime import date, datetime, time, timedelta, timezone
from .baseline import Reference, midrank, valid_kp


@dataclass(frozen=True)
class Domain:
    metric: str
    weekly: Weekly
    reference_hash: str | None
    percentile: Fraction | None
    reason: str | None
    baseline_count: int
    baseline_median: Fraction | None
    baseline_min: Fraction | None
    baseline_max: Fraction | None


@dataclass(frozen=True)
class Composite:
    method_id: str
    method_version: str
    config_hash: str
    start: object
    cutoff: object
    vintage: str
    domains: tuple[Domain, ...]
    value: Fraction | None
    lower: Fraction
    upper: Fraction
    coverage: int
    target: int
    max_domain: tuple
    max_percentile: Fraction | None
    breadth: int
    concurrence: str
    synthetic_test: bool


def _kp_reference(manifest):
    start = date.fromisoformat(manifest["start"])
    end = date.fromisoformat(manifest["end_exclusive"])
    if start.isoformat() != manifest["start"] or end.isoformat() != manifest["end_exclusive"] or start.weekday() != 0 or end.weekday() != 0 or start >= end:
        raise ValueError("invalid reference interval")
    expected = set()
    day = start
    while day < end:
        expected.add(day.isoformat())
        day += timedelta(days=7)
    rows = manifest["eligible"] + manifest["excluded"]
    weeks = [row["week"] for row in rows]
    if len(weeks) != len(expected) or set(weeks) != expected:
        raise ValueError("invalid reference week roster")
    hashes = manifest["source_hashes"]
    for row in manifest["eligible"]:
        if (type(row["expected_count"]) is not int or row["expected_count"] != 56
                or type(row["valid_count"]) is not int or row["valid_count"] != 56
                or type(row["retrieval_id"]) is not int or row["retrieval_id"] <= 0
                or not isinstance(row["source_sha256"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", row["source_sha256"])
                or row["source_sha256"] not in hashes):
            raise ValueError("invalid Kp reference provenance")
        seen = datetime.fromisoformat(row["first_seen_at"])
        if seen.utcoffset() is None or seen < datetime.combine(date.fromisoformat(row["week"]) + timedelta(days=7), time.min, timezone.utc):
            raise ValueError("invalid Kp receipt time")
        release = row["source_release_at"]
        if release is not None:
            release = datetime.fromisoformat(release)
            if release.utcoffset() is None or release > seen:
                raise ValueError("invalid Kp release time")


def _reference(ref, metric, cfg, version, unit, calendar, method_id):
    if not isinstance(ref, Reference):
        raise ValueError("reference required")
    if hashlib.sha256(ref.manifest_bytes).hexdigest() != ref.sha256:
        raise ValueError("reference hash mismatch")
    try:
        manifest = json.loads(ref.manifest_bytes)
        values = tuple(Fraction(x["numerator"], x["denominator"]) for x in manifest["eligible"])
        if metric == "HAZ-KP-01":
            _kp_reference(manifest)
        if metric == "HAZ-KP-01" and any(type(x["denominator"]) is not int or x["denominator"] != 1 or not valid_kp(x["numerator"]) for x in manifest["eligible"]):
            raise ValueError("invalid Kp reference values")
        if (ref.metric != metric or ref.config_hash != cfg or ref.method_version != version
                or manifest["metric"] != metric or manifest["config_hash"] != cfg
                or manifest["method_id"] != method_id or manifest["method_version"] != version
                or manifest["unit"] != unit or manifest["calendar_id"] != calendar
                or manifest["vintage"] != "retrospective" or manifest["synthetic_test"] != ref.synthetic_test
                or values != ref.values or ref.eligible != (not manifest["eligibility_reasons"])):
            raise ValueError("incompatible reference")
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid reference") from exc


def score(method, weeks, references, *, synthetic_test=False):
    """Score a reviewed method using matched references."""
    roster = validate_roster(method)
    cfg = canonical_hash(method)
    if type(synthetic_test) is not bool:
        raise ValueError("invalid test mode")
    if not isinstance(weeks, (tuple, list)) or len(weeks) != len(roster) or any(not isinstance(w, Weekly) for w in weeks):
        raise ValueError("weekly inputs required")
    if {w.metric for w in weeks} != set(roster) or not isinstance(references, dict) or set(references) != set(roster):
        raise ValueError("roster mismatch")
    ordered = sorted(weeks, key=lambda w: roster.index(w.metric))
    first = ordered[0]
    domains = []
    for w, spec in zip(ordered, method["metrics"]):
        calendar = method["calendar"]["id"] if w.metric == "FIN-01" else None
        _, expected_cutoff = bounds(w.start, datetime.combine(w.start + timedelta(days=7), time.min, timezone.utc))
        if (w.config_hash != cfg or w.unit != spec["unit"] or w.calendar_id != calendar
                or w.end != w.start + timedelta(days=7) or w.cutoff != expected_cutoff
                or (w.start, w.end, w.cutoff, w.vintage) != (first.start, first.end, first.cutoff, first.vintage)):
            raise ValueError("incompatible weekly input")
        ref = references[w.metric]
        if ref is not None:
            _reference(ref, w.metric, cfg, method["version"], w.unit, calendar, method["method_id"])
            manifest = json.loads(ref.manifest_bytes)
            if ref.synthetic_test != synthetic_test:
                raise ValueError("reference test mode mismatch")
            if not synthetic_test and (manifest["start"] != "2023-01-02" or manifest["end_exclusive"] != "2025-12-29"
                                       or (ref.eligible and (len(ref.values) < 104 or len(set(ref.values)) < 2))):
                raise ValueError("invalid production reference")
        if w.vintage not in ("as-of", "retrospective"):
            raise ValueError("invalid vintage")
        if w.value is None:
            if w.quality != "missing" or not w.reason:
                raise ValueError("missing input requires reason")
            p, reason = None, w.reason
        elif w.quality not in ("valid", "provisional_valid") or (w.quality == "provisional_valid" and not w.reason):
            raise ValueError("invalid input quality")
        elif (type(w.value) not in (int, Fraction) or (w.metric == "CYB-01" and (type(w.value) is not int or w.value < 0))
              or type(w.retrieval_id) is not int or w.retrieval_id <= 0
              or not isinstance(w.sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", w.sha256)
              or not isinstance(w.first_seen_at, datetime) or w.first_seen_at.utcoffset() is None
              or not isinstance(w.source_version, str) or not w.source_version
              or w.snapshot_mode not in ("current", "archive")
              or (w.metric == "CYB-01" and w.source_release_at is None)
              or (w.source_release_at is not None and (not isinstance(w.source_release_at, datetime) or w.source_release_at.utcoffset() is None or w.source_release_at > w.first_seen_at))
              or (w.vintage == "as-of" and w.first_seen_at > w.cutoff)):
            raise ValueError("invalid input provenance or value")
        elif w.metric == "HAZ-KP-01" and (w.vintage != "retrospective" or not valid_kp(w.value) or type(w.expected_count) is not int or w.expected_count != 56 or type(w.valid_count) is not int or w.valid_count != 56 or w.missing_dates or w.excluded or w.first_seen_at < datetime.combine(w.end, time.min, timezone.utc)):
            raise ValueError("invalid Kp week")
        elif ref is None or not ref.eligible:
            p, reason = None, "missing_reference" if ref is None else ref.reason or "ineligible_reference"
        else:
            p, reason = midrank(w.value, ref), w.reason
        values = ref.values if ref else ()
        domains.append(Domain(w.metric, w, ref.sha256 if ref else None, p, reason, len(values),
                              median(values) if values else None, min(values) if values else None, max(values) if values else None))
    scores = [d.percentile for d in domains if d.percentile is not None]
    target = len(roster)
    arithmetic = arithmetic_summary(scores, target)
    maximum = max(scores, default=None)
    return Composite(method["method_id"], method["version"], cfg, first.start, first.cutoff, first.vintage,
                     tuple(domains), arithmetic["value"], arithmetic["lower"], arithmetic["upper"],
                     len(scores), target, tuple(d.metric for d in domains if d.percentile is not None and d.percentile == maximum),
                     maximum, arithmetic["breadth"], "N/A" if target == 2 else arithmetic["concurrence"], synthetic_test)


def arithmetic_summary(scores, target):
    """Calculate equal-weight bounds and concurrence for a roster."""
    if type(target) is not int or target <= 0 or len(scores) > target or any(type(x) not in (int, Fraction) or not 0 <= x <= 100 for x in scores):
        raise ValueError("invalid scores")
    values = [Fraction(x) for x in scores]
    total = sum(values, Fraction())
    missing = target - len(values)
    breadth = sum(x >= 90 for x in values)
    return {"value": total / target if not missing else None, "lower": total / target,
            "upper": (total + 100 * missing) / target, "breadth": breadth,
            "concurrence": "true" if breadth >= 3 else "false" if not missing else "unknown",
            "concurrence_partial": bool(missing and breadth >= 3)}
