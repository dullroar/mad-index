"""Freeze a reference roster and calculate exact empirical midranks.

Manifests can contain source-derived values. Store them only where rights permit.
Short synthetic periods are accepted only with synthetic_test=True.
"""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from fractions import Fraction
import hashlib
import json
import re

from ..config import canonical_hash, validate_roster
from ..normalize.weekly import Weekly, ScopedWeekly, SCOPED_METRICS, validate_scoped_week
from ..normalize.records import SCOPED
from ..normalize.weeks import bounds


@dataclass(frozen=True)
class Reference:
    manifest_bytes: bytes
    sha256: str
    values: tuple[Fraction, ...]
    eligible: bool
    reason: str | None
    synthetic_test: bool
    metric: str
    config_hash: str
    method_version: str


def valid_kp(value):
    """Kp weekly hours are exact whole three-hour slots."""
    return type(value) is int and 0 <= value <= 168 and value % 3 == 0


def validate_scoped_evidence(w):
    """Check scoped measurement plus optional complete receipt provenance."""
    validate_scoped_week(w)
    fields = (w.retrieval_id, w.sha256, w.source_version, w.first_seen_at, w.snapshot_mode)
    if any(value is not None for value in fields):
        sid = SCOPED_METRICS[w.metric][0]
        earliest = {"ioda_bgp": datetime(2025, 12, 29, tzinfo=timezone.utc),
                    "stb_rail": datetime(2025, 12, 27, tzinfo=timezone.utc),
                    "ucdp_ged": datetime(2026, 1, 1, tzinfo=timezone.utc)}[sid]
        if (type(w.retrieval_id) is not int or w.retrieval_id <= 0
                or not isinstance(w.sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", w.sha256)
                or w.source_version != SCOPED[sid][1] or w.snapshot_mode != "archive"
                or not isinstance(w.first_seen_at, datetime) or w.first_seen_at.utcoffset() is None
                or w.first_seen_at < earliest or w.source_release_at is not None):
            raise ValueError("invalid scoped receipt provenance")
    elif w.source_release_at is not None or w.value is not None or w.diagnostics:
        raise ValueError("missing scoped receipt provenance")


def build_reference(weeks, *, method, metric, synthetic_test=False, test_period=None):
    """Freeze every expected week, exclusions, evidence hashes and gap runs.

    Production period and threshold come from the fixed reviewed method. A
    synthetic test may explicitly supply a shorter Monday-to-Monday interval.
    Missing weeks must be supplied as Weekly records with coded reasons.
    """
    if type(synthetic_test) is not bool or metric not in validate_roster(method):
        raise ValueError("invalid reference request")
    try:
        ref = method["reference"]
        start = date.fromisoformat(ref["start"])
        end = date.fromisoformat(ref["end_exclusive"])
        if ref["vintage"] != "retrospective" or ref["minimum_weeks"] != 104 or ref["requires_variation"] is not True:
            raise ValueError("unsupported reference")
        if test_period is not None:
            if not synthetic_test or not isinstance(test_period, tuple) or len(test_period) != 2:
                raise ValueError("test period forbidden")
            start, end = test_period
        if type(start) is not date or type(end) is not date or start.weekday() != 0 or end.weekday() != 0 or not start < end:
            raise ValueError("invalid reference bounds")
        if metric in SCOPED_METRICS and (start < date(2023, 1, 2) or end > date(2025, 12, 29) or end - start > timedelta(weeks=156)):
            raise ValueError("unsupported scoped reference interval")
        if not synthetic_test and (start, end) != (date(2023, 1, 2), date(2025, 12, 29)):
            raise ValueError("unreviewed reference period")
        cfg = canonical_hash(method)
        version = method["version"]
        calendar = method["calendar"]["id"] if metric == "FIN-01" else None
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid method reference") from exc
    if not isinstance(weeks, (list, tuple)) or any(not isinstance(w, Weekly) for w in weeks):
        raise ValueError("weekly records required")
    expected = []
    d = start
    while d < end:
        expected.append(d)
        d += timedelta(days=7)
    ordered = sorted(weeks, key=lambda w: w.start)
    if [w.start for w in ordered] != expected:
        raise ValueError("reference roster must include each week exactly once")
    if metric in SCOPED_METRICS:
        for w in ordered:
            validate_scoped_evidence(w)
        evidence = [bool(w.diagnostics) for w in ordered]
        if any(evidence) and not all(evidence):
            raise ValueError("mixed scoped evidence")
        if all(evidence):
            identities = {(w.retrieval_id, w.sha256, w.first_seen_at, w.source_version, w.snapshot_mode, w.source_release_at) for w in ordered}
            if len(identities) != 1:
                raise ValueError("mixed scoped snapshots")
        elif any(any(x is not None for x in (w.retrieval_id, w.sha256, w.first_seen_at, w.source_version, w.snapshot_mode, w.source_release_at)) for w in ordered):
            raise ValueError("unavailable scoped reference has provenance")
    eligible = []
    excluded = []
    hashes = set()
    unit = next(item["unit"] for item in method["metrics"] if item["id"] == metric)
    for w in ordered:
        _, expected_cutoff = bounds(w.start, datetime.combine(w.start + timedelta(days=7), time.min, timezone.utc))
        if w.metric != metric or w.end != w.start + timedelta(days=7) or w.cutoff != expected_cutoff or w.unit != unit or w.vintage != ref["vintage"] or w.config_hash != cfg or w.calendar_id != calendar:
            raise ValueError("mixed weekly reference")
        if metric in SCOPED_METRICS:
            validate_scoped_evidence(w)
        if w.sha256 is not None:
            if not isinstance(w.sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", w.sha256):
                raise ValueError("invalid source hash")
            hashes.add(w.sha256)
        for timestamp in (w.first_seen_at, w.source_release_at):
            if timestamp is not None and (not isinstance(timestamp, datetime) or timestamp.utcoffset() is None):
                raise ValueError("invalid provenance time")
        if not isinstance(w.missing_dates, tuple) or any(type(d) is not date or not w.start <= d < w.end for d in w.missing_dates):
            raise ValueError("invalid missing dates")
        provenance = {"retrieval_id": w.retrieval_id, "source_sha256": w.sha256, "source_version": w.source_version, "first_seen_at": w.first_seen_at.astimezone(timezone.utc).isoformat() if w.first_seen_at else None, "source_release_at": w.source_release_at.astimezone(timezone.utc).isoformat() if w.source_release_at else None, "snapshot_mode": w.snapshot_mode, "cutoff": expected_cutoff.isoformat()}
        if metric == "HAZ-KP-01":
            provenance.update(expected_count=w.expected_count, valid_count=w.valid_count)
        if metric in SCOPED_METRICS:
            provenance.update(expected_count=w.expected_count, valid_count=w.valid_count,
                              diagnostics=[list(item) for item in w.diagnostics],
                              coverage_start=w.coverage_start.isoformat() if w.coverage_start else None,
                              coverage_end=w.coverage_end.isoformat() if w.coverage_end else None)
        if w.value is None:
            if w.quality != "missing" or not isinstance(w.reason, str) or not w.reason.strip():
                raise ValueError("missing week requires reason")
            entry = {"week": w.start.isoformat(), "reason": w.reason, "missing_dates": [d.isoformat() for d in w.missing_dates], **provenance}
            if metric in SCOPED_METRICS:
                entry["quality"] = w.quality
            excluded.append(entry)
        else:
            if w.quality not in ("valid", "provisional_valid") or not w.sha256 or type(w.retrieval_id) is not int or w.retrieval_id <= 0 or not w.first_seen_at or not isinstance(w.source_version, str) or not w.source_version.strip() or w.snapshot_mode not in ("current", "archive") or (w.quality == "provisional_valid" and not w.reason):
                raise ValueError("invalid eligible week")
            if type(w.value) not in (int, Fraction) or (metric == "CYB-01" and (type(w.value) is not int or w.value < 0)):
                raise ValueError("invalid exact value")
            if metric == "HAZ-KP-01" and (not valid_kp(w.value) or type(w.expected_count) is not int or w.expected_count != 56 or type(w.valid_count) is not int or w.valid_count != 56 or w.missing_dates or w.excluded or w.first_seen_at < datetime.combine(w.end, time.min, timezone.utc) or (w.source_release_at is not None and w.source_release_at > w.first_seen_at)):
                raise ValueError("invalid Kp week")
            value = Fraction(w.value)
            eligible.append({"week": w.start.isoformat(), "numerator": value.numerator, "denominator": value.denominator, "quality": w.quality, "reason": w.reason, **provenance})
    values = tuple(Fraction(x["numerator"], x["denominator"]) for x in eligible)
    reasons = []
    if len(values) < (1 if synthetic_test else 104):
        reasons.append("insufficient_weeks")
    if len(set(values)) < 2:
        reasons.append("no_variation")
    runs = []
    for item in excluded:
        day = date.fromisoformat(item["week"])
        if runs and day == date.fromisoformat(runs[-1]["end"]) + timedelta(days=7):
            runs[-1]["end"] = item["week"]
            runs[-1]["weeks"] += 1
        else:
            runs.append({"start": item["week"], "end": item["week"], "weeks": 1})
    manifest = {"schema_version": 2 if metric in SCOPED_METRICS else 1, "method_id": method["method_id"], "method_version": version, "config_hash": cfg, "metric": metric, "unit": unit, "vintage": ref["vintage"], "calendar_id": calendar, "start": start.isoformat(), "end_exclusive": end.isoformat(), "synthetic_test": synthetic_test, "source_hashes": sorted(hashes), "eligible": eligible, "excluded": excluded, "missing_runs": runs, "missingness": {"excluded_weeks": len(excluded), "longest_run_weeks": max((run["weeks"] for run in runs), default=0), "stress_related": "not established; later validation required"}, "eligibility_reasons": reasons}
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return Reference(raw, hashlib.sha256(raw).hexdigest(), values, not reasons, ",".join(reasons) if reasons else None, synthetic_test, metric, cfg, version)


def midrank(value, reference):
    """Return exact percentile or None for an ineligible reference."""
    if not isinstance(reference, Reference):
        raise ValueError("reference required")
    if not reference.eligible:
        return None
    if type(value) not in (int, Fraction):
        raise ValueError("exact numeric value required")
    x = Fraction(value)
    below = sum(b < x for b in reference.values)
    ties = sum(b == x for b in reference.values)
    return Fraction(100 * (2 * below + ties), 2 * len(reference.values))
