"""Freeze a reference roster and calculate exact empirical midranks.

Manifests can contain source-derived values. Store them only where rights permit.
Short synthetic periods are accepted only with synthetic_test=True.
"""
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
import hashlib
import json
import re

from ..config import canonical_hash
from ..normalize.weekly import Weekly


@dataclass(frozen=True)
class Reference:
    manifest_bytes: bytes
    sha256: str
    values: tuple[Fraction, ...]
    eligible: bool
    reason: str | None
    synthetic_test: bool


def build_reference(weeks, *, method, metric, synthetic_test=False, test_period=None):
    """Freeze every expected week, exclusions, evidence hashes and gap runs.

    Production period and threshold come from the fixed reviewed method. A
    synthetic test may explicitly supply a shorter Monday-to-Monday interval.
    Missing weeks must be supplied as Weekly records with coded reasons.
    """
    if type(synthetic_test) is not bool or not isinstance(method, dict) or metric not in ("CYB-01", "FIN-01"):
        raise ValueError("invalid reference request")
    try:
        ref = method["reference"]
        start = date.fromisoformat(ref["start"])
        end = date.fromisoformat(ref["end_exclusive"])
        if ref["vintage"] != "retrospective" or ref["minimum_weeks"] != 104 or ref["requires_variation"] is not True or method["method_id"] != "MAD-experimental-2":
            raise ValueError("unsupported reference")
        if test_period is not None:
            if not synthetic_test or not isinstance(test_period, tuple) or len(test_period) != 2:
                raise ValueError("test period forbidden")
            start, end = test_period
        if type(start) is not date or type(end) is not date or start.weekday() != 0 or end.weekday() != 0 or not start < end:
            raise ValueError("invalid reference bounds")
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
    eligible = []
    excluded = []
    hashes = set()
    unit = "cve-count" if metric == "CYB-01" else "fsi-index"
    for w in ordered:
        if w.metric != metric or w.end != w.start + timedelta(days=7) or w.unit != unit or w.vintage != ref["vintage"] or w.config_hash != cfg or w.calendar_id != calendar:
            raise ValueError("mixed weekly reference")
        if w.sha256 is not None:
            if not isinstance(w.sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", w.sha256):
                raise ValueError("invalid source hash")
            hashes.add(w.sha256)
        if w.value is None:
            if w.quality != "missing" or not isinstance(w.reason, str) or not w.reason.strip():
                raise ValueError("missing week requires reason")
            excluded.append({"week": w.start.isoformat(), "reason": w.reason})
        else:
            if w.quality not in ("valid", "provisional_valid") or not w.sha256 or (w.quality == "provisional_valid" and not w.reason):
                raise ValueError("invalid eligible week")
            if type(w.value) not in (int, Fraction) or (metric == "CYB-01" and (type(w.value) is not int or w.value < 0)):
                raise ValueError("invalid exact value")
            value = Fraction(w.value)
            eligible.append({"week": w.start.isoformat(), "numerator": value.numerator, "denominator": value.denominator, "quality": w.quality, "reason": w.reason, "source_sha256": w.sha256})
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
    manifest = {"schema_version": 1, "method_id": method["method_id"], "method_version": version, "config_hash": cfg, "metric": metric, "unit": unit, "vintage": ref["vintage"], "calendar_id": calendar, "start": start.isoformat(), "end_exclusive": end.isoformat(), "synthetic_test": synthetic_test, "source_hashes": sorted(hashes), "eligible": eligible, "excluded": excluded, "missing_runs": runs, "eligibility_reasons": reasons}
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return Reference(raw, hashlib.sha256(raw).hexdigest(), values, not reasons, ",".join(reasons) if reasons else None, synthetic_test)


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
