"""Exact experimental composite with fixed roster and explicit missingness."""
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
from statistics import median

from ..config import canonical_hash
from ..normalize.weekly import Weekly
from ..normalize.weeks import bounds
from datetime import datetime, time, timedelta, timezone
from .baseline import Reference, midrank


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
    breadth: int
    concurrence: str


def _reference(ref, metric, cfg, version, unit, calendar):
    if not isinstance(ref, Reference):
        raise ValueError("reference required")
    if hashlib.sha256(ref.manifest_bytes).hexdigest() != ref.sha256:
        raise ValueError("reference hash mismatch")
    try:
        manifest = json.loads(ref.manifest_bytes)
        values = tuple(Fraction(x["numerator"], x["denominator"]) for x in manifest["eligible"])
        if (ref.metric != metric or ref.config_hash != cfg or ref.method_version != version
                or manifest["metric"] != metric or manifest["config_hash"] != cfg
                or manifest["method_id"] != "MAD-experimental-2" or manifest["method_version"] != version
                or manifest["unit"] != unit or manifest["calendar_id"] != calendar
                or manifest["vintage"] != "retrospective" or manifest["synthetic_test"] != ref.synthetic_test
                or values != ref.values or ref.eligible != (not manifest["eligibility_reasons"])):
            raise ValueError("incompatible reference")
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid reference") from exc


def score(method, weeks, references):
    """Score exactly the reviewed two-domain method using matched references."""
    cfg = canonical_hash(method)
    if method.get("method_id") != "MAD-experimental-2" or [m.get("id") for m in method.get("metrics", [])] != ["CYB-01", "FIN-01"] or method.get("scoring", {}).get("weights") != "equal":
        raise ValueError("unsupported method")
    if not isinstance(weeks, (tuple, list)) or len(weeks) != 2 or any(not isinstance(w, Weekly) for w in weeks):
        raise ValueError("two weekly inputs required")
    if {w.metric for w in weeks} != {"CYB-01", "FIN-01"} or not isinstance(references, dict) or set(references) != {"CYB-01", "FIN-01"}:
        raise ValueError("roster mismatch")
    ordered = sorted(weeks, key=lambda w: ["CYB-01", "FIN-01"].index(w.metric))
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
            _reference(ref, w.metric, cfg, method["version"], w.unit, calendar)
        if w.value is None:
            if w.quality != "missing" or not w.reason:
                raise ValueError("missing input requires reason")
            p, reason = None, w.reason
        elif w.quality not in ("valid", "provisional_valid") or (w.quality == "provisional_valid" and not w.reason):
            raise ValueError("invalid input quality")
        elif ref is None or not ref.eligible:
            p, reason = None, "missing_reference" if ref is None else ref.reason or "ineligible_reference"
        else:
            p, reason = midrank(w.value, ref), w.reason
        values = ref.values if ref else ()
        domains.append(Domain(w.metric, w, ref.sha256 if ref else None, p, reason, len(values),
                              median(values) if values else None, min(values) if values else None, max(values) if values else None))
    scores = [d.percentile for d in domains if d.percentile is not None]
    arithmetic = arithmetic_summary(scores, 2)
    return Composite(method["method_id"], method["version"], cfg, first.start, first.cutoff, first.vintage,
                     tuple(domains), arithmetic["value"], arithmetic["lower"], arithmetic["upper"],
                     len(scores), 2, tuple(d.metric for d in domains if d.percentile is not None and d.percentile == max(scores)),
                     arithmetic["breadth"], "N/A") if scores else Composite(method["method_id"], method["version"], cfg, first.start, first.cutoff, first.vintage, tuple(domains), None, Fraction(0), Fraction(100), 0, 2, (), 0, "N/A")


def arithmetic_summary(scores, target):
    """Generic equal-weight arithmetic, for synthetic roster tests only."""
    if type(target) is not int or target <= 0 or len(scores) > target or any(type(x) not in (int, Fraction) or not 0 <= x <= 100 for x in scores):
        raise ValueError("invalid scores")
    values = [Fraction(x) for x in scores]
    total = sum(values, Fraction())
    missing = target - len(values)
    breadth = sum(x >= 90 for x in values)
    return {"value": total / target if not missing else None, "lower": total / target,
            "upper": (total + 100 * missing) / target, "breadth": breadth,
            "concurrence": "true" if breadth >= 3 else "false" if not missing else "unknown"}
