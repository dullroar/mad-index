"""Exact experimental composite with fixed roster and explicit missingness."""
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import re
from statistics import median

from ..config import canonical_hash, validate_roster
from ..normalize.weekly import Weekly, ScopedWeekly, SCOPED_METRICS
from ..normalize.weeks import bounds
from datetime import date, datetime, time, timedelta, timezone
from .baseline import Reference, midrank, valid_kp, validate_scoped_evidence, build_reference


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


def _unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate reference key")
        result[key] = value
    return result


def _scoped_reference(ref, manifest, method):
    """Rebuild scoped evidence to validate every derived and serialized field."""
    start = date.fromisoformat(manifest["start"])
    end = date.fromisoformat(manifest["end_exclusive"])
    if (start.isoformat() != manifest["start"] or end.isoformat() != manifest["end_exclusive"]
            or start.weekday() != 0 or end.weekday() != 0 or not date(2023, 1, 2) <= start < end <= date(2025, 12, 29)
            or end - start > timedelta(weeks=156)):
        raise ValueError("invalid scoped reference bounds")
    if type(manifest["synthetic_test"]) is not bool:
        raise ValueError("invalid reference mode")
    if not manifest["synthetic_test"] and (start, end) != (date(2023, 1, 2), date(2025, 12, 29)):
        raise ValueError("invalid production reference bounds")
    def day(value):
        if value is None:
            return None
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError("noncanonical date")
        return parsed
    def timestamp(value):
        if value is None:
            return None
        parsed = datetime.fromisoformat(value)
        if parsed.utcoffset() != timedelta(0) or parsed.isoformat() != value:
            raise ValueError("noncanonical receipt")
        return parsed
    if not isinstance(manifest["eligible"], list) or not isinstance(manifest["excluded"], list):
        raise ValueError("invalid reference rows")
    weeks = []
    for eligible, rows in ((True, manifest["eligible"]), (False, manifest["excluded"])):
        for row in rows:
            week = day(row["week"])
            if type(row["expected_count"]) is not int or type(row["valid_count"]) is not int:
                raise ValueError("invalid reference counts")
            if eligible:
                if type(row["numerator"]) is not int or type(row["denominator"]) is not int or row["denominator"] <= 0:
                    raise ValueError("invalid reference value")
                value = Fraction(row["numerator"], row["denominator"])
                if manifest["metric"] == "GEO-UCDP-WEEK-01":
                    if value.denominator != 1:
                        raise ValueError("invalid conflict count")
                    value = value.numerator
                missing = ()
            else:
                value = None
                if not isinstance(row["missing_dates"], list):
                    raise ValueError("invalid missing dates")
                missing = tuple(day(x) for x in row["missing_dates"])
            if not isinstance(row["diagnostics"], list) or any(not isinstance(x, list) or len(x) != 2 for x in row["diagnostics"]):
                raise ValueError("invalid reference diagnostics")
            diagnostics = tuple(tuple(item) for item in row["diagnostics"])
            w = ScopedWeekly(manifest["metric"], week, week + timedelta(days=7), timestamp(row["cutoff"]),
                             manifest["vintage"], manifest["unit"], value, row["quality"], row["reason"],
                             row["expected_count"], row["valid_count"], row["retrieval_id"], row["source_sha256"],
                             manifest["config_hash"], row["source_version"], manifest["calendar_id"], (),
                             timestamp(row["first_seen_at"]), timestamp(row["source_release_at"]), row["snapshot_mode"],
                             missing, day(row["coverage_start"]), day(row["coverage_end"]), diagnostics)
            weeks.append(w)
    rebuilt = build_reference(weeks, method=method, metric=manifest["metric"],
                              synthetic_test=manifest["synthetic_test"],
                              test_period=(start, end) if manifest["synthetic_test"] else None)
    if (rebuilt.manifest_bytes != ref.manifest_bytes or rebuilt.sha256 != ref.sha256
            or rebuilt.values != ref.values or rebuilt.eligible != ref.eligible or rebuilt.reason != ref.reason
            or rebuilt.synthetic_test != ref.synthetic_test or rebuilt.metric != ref.metric
            or rebuilt.config_hash != ref.config_hash or rebuilt.method_version != ref.method_version):
        raise ValueError("scoped reference differs from rebuilt evidence")


def _reference(ref, metric, cfg, version, unit, calendar, method_id, method):
    if not isinstance(ref, Reference):
        raise ValueError("reference required")
    if hashlib.sha256(ref.manifest_bytes).hexdigest() != ref.sha256:
        raise ValueError("reference hash mismatch")
    try:
        manifest = json.loads(ref.manifest_bytes, object_pairs_hook=_unique_json)
        if metric in SCOPED_METRICS:
            _scoped_reference(ref, manifest, method)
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
    except (KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError) as exc:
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
        if w.metric in SCOPED_METRICS:
            validate_scoped_evidence(w)
        ref = references[w.metric]
        if ref is not None:
            _reference(ref, w.metric, cfg, method["version"], w.unit, calendar, method["method_id"], method)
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
