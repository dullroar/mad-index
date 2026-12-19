"""Deterministic local-only JSON, CSV and Markdown experimental reports.

All metadata is supplied by the caller. No clock, random source, network or
filesystem access occurs here. Source-derived outputs remain local until approved.
"""
import csv
from datetime import date, datetime, timezone
from decimal import Decimal
from fractions import Fraction
import hashlib
import html
import io
import json
import re

from ..score.composite import Composite
from ..score.trend import summarize


def _exact(value):
    if value is None:
        return None
    value = Fraction(value)
    return {"numerator": value.numerator, "denominator": value.denominator}


def _round(value):
    if value is None:
        return None
    value = Fraction(value)
    sign = -1 if value < 0 else 1
    value = abs(value)
    return sign * ((2 * value.numerator + value.denominator) // (2 * value.denominator))


def _encode(value):
    if isinstance(value, Fraction):
        return _exact(value)
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("nonfinite value")
        return str(value)
    if isinstance(value, datetime):
        if value.utcoffset() is None:
            raise ValueError("aware datetime required")
        return value.astimezone(timezone.utc).isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, (list, tuple)):
        return [_encode(x) for x in value]
    if isinstance(value, dict):
        return {str(k): _encode(v) for k, v in value.items()}
    if value is None or type(value) in (str, int, bool):
        return value
    raise ValueError("unsupported report value")


def report(composite, references, *, release_id, manifest_ref, correction=None, history=None):
    """Build one structured edition; references map metric IDs to Reference.

    correction is None or a caller-supplied mapping with supersedes and reason.
    history, when supplied, ends with this exact composite.
    """
    if not isinstance(composite, Composite) or composite.method_id != "MAD-experimental-2" or not isinstance(references, dict):
        raise ValueError("invalid composite")
    if not all(isinstance(x, str) and x.strip() and len(x) <= 512 for x in (release_id, manifest_ref)):
        raise ValueError("release identity required")
    if correction is not None and (not isinstance(correction, dict) or set(correction) != {"supersedes", "reason"} or not all(isinstance(v, str) and v.strip() for v in correction.values())):
        raise ValueError("invalid correction")
    if history is not None and (not history or history[-1] != composite):
        raise ValueError("history must end in edition")
    trends = summarize(history) if history is not None else None
    domains = []
    for d in composite.domains:
        w = d.weekly
        ref = references.get(d.metric)
        ref_info = None
        if ref is not None:
            if ref.sha256 != d.reference_hash or hashlib.sha256(ref.manifest_bytes).hexdigest() != ref.sha256:
                raise ValueError("reference hash mismatch")
            m = json.loads(ref.manifest_bytes)
            ref_info = {"hash": ref.sha256, "start": m["start"], "end_exclusive": m["end_exclusive"], "vintage": m["vintage"], "count": d.baseline_count, "median": _exact(d.baseline_median), "min": _exact(d.baseline_min), "max": _exact(d.baseline_max), "synthetic_test": ref.synthetic_test}
        elif d.reference_hash is not None:
            raise ValueError("reference missing")
        domains.append({"metric": d.metric, "source": "CISA Known Exploited Vulnerabilities catalog" if d.metric == "CYB-01" else "Office of Financial Research Financial Stress Index", "raw": _exact(w.value), "unit": w.unit, "percentile": _exact(d.percentile), "percentile_display": _round(d.percentile), "reason": d.reason, "quality": w.quality, "expected_count": w.expected_count, "valid_count": w.valid_count, "missing_dates": _encode(w.missing_dates), "excluded": _encode(w.excluded), "reference": ref_info, "provenance": {"retrieval_id": w.retrieval_id, "sha256": w.sha256, "source_version": w.source_version, "first_seen_at": _encode(w.first_seen_at), "source_release_at": _encode(w.source_release_at), "snapshot_mode": w.snapshot_mode, "calendar_id": w.calendar_id, "coverage_start": _encode(w.coverage_start), "coverage_end": _encode(w.coverage_end)}})
    return {"schema_version": 1, "series": composite.method_id, "method_version": composite.method_version, "config_sha256": composite.config_hash, "release_id": release_id, "manifest_ref": manifest_ref, "correction": correction, "synthetic_test": composite.synthetic_test, "week_start": composite.start.isoformat(), "week_end_exclusive": composite.domains[0].weekly.end.isoformat(), "cutoff": _encode(composite.cutoff), "edition_vintage": composite.vintage, "score": _exact(composite.value), "score_display": _round(composite.value), "bounds": {"lower": _exact(composite.lower), "upper": _exact(composite.upper)}, "coverage": {"eligible": composite.coverage, "target": composite.target}, "maximum_observed": {"metrics": list(composite.max_domain), "percentile": _exact(composite.max_percentile)}, "breadth": composite.breadth, "concurrence": composite.concurrence, "domains": domains, "trends": _encode(trends), "rights": "Local experimental use only; publication and redistribution are not approved.", "limitations": ["Experimental two-domain series; not the six-domain v1 index.", "A percentile is not a probability, forecast, or measure of harm.", "Inputs have coverage and revision limits; no causal AI attribution is established.", "Bounds are arithmetic limits, not confidence intervals."]}


def json_bytes(document):
    return (json.dumps(document, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def _flat(value, prefix=""):
    if isinstance(value, dict):
        for key in sorted(value):
            yield from _flat(value[key], f"{prefix}.{key}" if prefix else key)
    elif isinstance(value, list):
        if not value:
            yield prefix, "[]"
        for i, item in enumerate(value):
            yield from _flat(item, f"{prefix}[{i}]")
    else:
        yield prefix, "NA" if value is None else str(value)


def _csv_safe(value):
    text = str(value)
    return "'" + text if text.lstrip(" \t\r\n").startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")) else text


def csv_bytes(document):
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("field", "value"))
    for key, value in _flat(document):
        writer.writerow((_csv_safe(key), _csv_safe(value)))
    return output.getvalue().encode("utf-8")


def _md(value):
    text = html.escape(str(value), quote=True)
    text = re.sub(r"([\\`*_{}\[\]()#+.!|>~-])", r"\\\1", text)
    return text.replace("\r", " ").replace("\n", " ")


def markdown_bytes(document):
    """Render the same fields as a readable, escaped hierarchical list."""
    lines = ["# MAD-experimental-2", "", "Experimental report. Values marked NA are unavailable.", ""]
    for key, value in _flat(document):
        lines.append("- **" + _md(key) + ":** " + _md(value))
    return ("\n".join(lines) + "\n").encode("utf-8")


def render(composite, references, **metadata):
    document = report(composite, references, **metadata)
    return {"json": json_bytes(document), "csv": csv_bytes(document), "markdown": markdown_bytes(document)}
