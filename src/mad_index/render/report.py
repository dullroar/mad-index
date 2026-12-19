"""Deterministic local-only JSON, CSV and Markdown experimental reports.

All metadata is supplied by the caller. No clock, random source, network or
filesystem access occurs here. Source-derived outputs remain local until approved.
"""
import csv
from collections import Counter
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
from ..normalize.weekly import ScopedWeekly, validate_scoped_week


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
    if not isinstance(composite, Composite) or composite.method_id not in ("MAD-experimental-2", "MAD-experimental-3", "MAD-experimental-6") or not isinstance(references, dict):
        raise ValueError("invalid composite")
    rosters = {"MAD-experimental-2": ("CYB-01", "FIN-01"), "MAD-experimental-3": ("CYB-01", "FIN-01", "HAZ-KP-01"), "MAD-experimental-6": ("CYB-01", "FIN-01", "HAZ-KP-01", "NET-BGP-VIS-01", "LOG-STB-01", "GEO-UCDP-WEEK-01")}
    roster = rosters[composite.method_id]
    if len(composite.domains) != len(roster) or {d.metric for d in composite.domains} != set(roster) or any(d.weekly.metric != d.metric for d in composite.domains) or composite.target != len(roster):
        raise ValueError("invalid metric roster")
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
        if composite.method_id == "MAD-experimental-6" and d.metric in roster[3:]:
            if not isinstance(w, ScopedWeekly):
                raise ValueError("scoped weekly evidence required")
            validate_scoped_week(w)
        ref = references.get(d.metric)
        ref_info = None
        if ref is not None:
            if ref.sha256 != d.reference_hash or hashlib.sha256(ref.manifest_bytes).hexdigest() != ref.sha256:
                raise ValueError("reference hash mismatch")
            m = json.loads(ref.manifest_bytes)
            ref_info = {"hash": ref.sha256, "start": m["start"], "end_exclusive": m["end_exclusive"], "vintage": m["vintage"], "count": d.baseline_count, "median": _exact(d.baseline_median), "min": _exact(d.baseline_min), "max": _exact(d.baseline_max), "synthetic_test": ref.synthetic_test, "excluded_weeks": len(m["excluded"]), "missingness": m.get("missingness", {})}
        elif d.reference_hash is not None:
            raise ValueError("reference missing")
        sources = {"CYB-01": ("CISA Known Exploited Vulnerabilities catalog", "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"), "FIN-01": ("Office of Financial Research Financial Stress Index", "https://www.financialresearch.gov/financial-stress-index/data/fsi.csv"), "HAZ-KP-01": ("GFZ planetary Kp index", "https://doi.org/10.5880/Kp.0001"), "NET-BGP-VIS-01": ("IODA BGP visibility, Georgia Tech Research Corporation", "https://ioda.inetintel.cc.gatech.edu/"), "LOG-STB-01": ("US Surface Transportation Board EP 724", "https://www.stb.gov/reports-data/rail-service-data/"), "GEO-UCDP-WEEK-01": ("Uppsala Conflict Data Program GED Global 26.1", "https://ucdp.uu.se/downloads/ged/ged261-csv.zip")}
        domains.append({"metric": d.metric, "source": sources[d.metric][0], "source_url": sources[d.metric][1], "raw": _exact(w.value), "unit": w.unit, "percentile": _exact(d.percentile), "percentile_display": _round(d.percentile), "reason": d.reason, "quality": w.quality, "expected_count": w.expected_count, "valid_count": w.valid_count, "missing_dates": _encode(w.missing_dates), "excluded": _encode(w.excluded), "reference": ref_info, "provenance": {"retrieval_id": w.retrieval_id, "sha256": w.sha256, "source_version": w.source_version, "first_seen_at": _encode(w.first_seen_at), "source_release_at": _encode(w.source_release_at), "snapshot_mode": w.snapshot_mode, "calendar_id": w.calendar_id, "coverage_start": _encode(w.coverage_start), "coverage_end": _encode(w.coverage_end)}})
        if d.metric == "HAZ-KP-01":
            domains[-1]["attribution"] = "GFZ; data DOI https://doi.org/10.5880/Kp.0001; Matzka et al. (2021) https://doi.org/10.1029/2020SW002641; CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. Transformed to weekly Kp >= 7 interval hours."
        if composite.method_id == "MAD-experimental-6" and d.metric in roster[3:]:
            domains[-1]["diagnostics"] = _encode(w.diagnostics)
            if d.metric == "NET-BGP-VIS-01" and ref is not None and ref.values:
                counts = Counter(ref.values)
                ref_info["distinct_values"] = len(counts)
                ref_info["maximum_tie_count"] = max(counts.values())
            if d.metric == "NET-BGP-VIS-01":
                domains[-1]["attribution"] = "IODA, Georgia Tech Research Corporation; Route Views and RIPE RIS. Pooled eligible country-hours in CA, DE, JP, KE and BR; counts weight by observed coverage."
            elif d.metric == "LOG-STB-01":
                domains[-1]["attribution"] = "Surface Transportation Board EP 724; equal mean of BNSF, CSXT, NS and UP system dwell hours."
            else:
                domains[-1]["attribution"] = "UCDP GED Global 26.1; Davies, Pettersson and Öberg (2026), https://doi.org/10.1093/jopres/xjag046; Sundberg and Melander (2013); codebook https://ucdp.uu.se/downloads/ged/ged261.pdf. UCDP is part of and funded by DEMSCORE, national research infrastructure grant 2021-00162 from the Swedish Research Council. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. Transformed to weekly-contained record counts."
    document = {"schema_version": 1, "series": composite.method_id, "method_version": composite.method_version, "config_sha256": composite.config_hash, "release_id": release_id, "manifest_ref": manifest_ref, "correction": correction, "synthetic_test": composite.synthetic_test, "week_start": composite.start.isoformat(), "week_end_exclusive": composite.domains[0].weekly.end.isoformat(), "cutoff": _encode(composite.cutoff), "edition_vintage": composite.vintage, "score": _exact(composite.value), "score_display": _round(composite.value), "bounds": {"lower": _exact(composite.lower), "upper": _exact(composite.upper)}, "coverage": {"eligible": composite.coverage, "target": composite.target}, "maximum_observed": {"metrics": list(composite.max_domain), "percentile": _exact(composite.max_percentile)}, "breadth": composite.breadth, "concurrence": composite.concurrence, "domains": domains, "trends": _encode(trends), "mixed_vintage_warning": "As-of edition uses a retrospective reference; historical as-of interpretation is limited." if composite.vintage == "as-of" and any(d["reference"] and d["reference"]["vintage"] == "retrospective" for d in domains) else None, "rights": "Local experimental use only; publication and redistribution are not approved.", "limitations": ["Experimental two-domain series; not the six-domain v1 index.", "A percentile is not a probability, forecast, or measure of harm.", "Inputs have coverage and revision limits; no causal AI attribution is established.", "Bounds are arithmetic limits, not confidence intervals."]}
    if composite.method_id == "MAD-experimental-3":
        document["schema_version"] = 2
        document["limitations"][0] = "Experimental three-domain series; not the six-domain v1 index."
        document["limitations"].append("Geomagnetic hazard: Kp >= 7 (G3-or-higher) interval hours; not observed PNT or power loss. Definitive Kp is retrospective; as-of availability is not established.")
    if composite.method_id == "MAD-experimental-6":
        document["schema_version"] = 3
        document["concurrence_partial"] = composite.coverage < composite.target and composite.concurrence == "true"
        document["limitations"][0] = "Experimental six-domain series; v1 release requirements remain unmet."
        document["limitations"].extend(["Kp G3-or-higher interval hours are geomagnetic hazard, not observed PNT or power loss.", "IODA measures BGP visibility in five countries, not outages or worldwide connectivity. Inspect reference ties for limited discrimination. Peer changes and sustained drops can affect results.", "STB measures four US-focused rail systems, not global logistics; Saturday-to-Saturday exclusive reporting intervals differ from ISO weeks.", "UCDP annual GED uses source-local dates mapped to weeks by convention; cross-week ambiguity is excluded and some records aggregate incidents. Annual release is retrospective, not cutoff-time evidence.", "The new source measures are retrospective only; as-of and prospective availability remain unqualified."])
    return document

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


def _ratio(value):
    if value is None:
        return "NA"
    n, d = value["numerator"], value["denominator"]
    return str(n) if d == 1 else f"{n}/{d}"


def markdown_bytes(document):
    """Render a concise human report with escaped untrusted text."""
    esc = _md
    coverage = document["coverage"]
    bounds = document["bounds"]
    maximum = document["maximum_observed"]
    lines = ["# MAD-experimental-2" if document["series"] == "MAD-experimental-2" else "# " + esc(document["series"]), "", "**Synthetic test:** " + ("yes" if document["synthetic_test"] else "no") + " · **Rights:** " + esc(document["rights"]), "",
             "**Release:** " + esc(document["release_id"]) + " · **Manifest:** " + esc(document["manifest_ref"]),
             "**Week:** " + esc(document["week_start"]) + " to " + esc(document["week_end_exclusive"]) + " exclusive · **Cutoff:** " + esc(document["cutoff"]),
             "**Edition vintage:** " + esc(document["edition_vintage"]) + " · **Method version:** " + esc(document["method_version"]) + " · **Config SHA-256:** " + esc(document["config_sha256"]), "",
             "## Headline", "", "**Score:** " + (str(document["score_display"]) if document["score_display"] is not None else "NA") + " (exact " + esc(_ratio(document["score"])) + ") · **Coverage:** " + str(coverage["eligible"]) + "/" + str(coverage["target"]),
             "**Arithmetic bounds:** " + esc(_ratio(bounds["lower"])) + " to " + esc(_ratio(bounds["upper"])) + " · **Maximum observed:** " + esc(", ".join(maximum["metrics"]) or "NA") + " " + esc(_ratio(maximum["percentile"])) + " · **Breadth:** " + str(document["breadth"]) + " · **Concurrence:** " + esc(document["concurrence"]), ""]
    if document["schema_version"] == 3:
        lines.extend(["**Concurrence is partial:** " + ("yes" if document["concurrence_partial"] else "no"), ""])
    if document["mixed_vintage_warning"]:
        lines.extend(["**Vintage limit:** " + esc(document["mixed_vintage_warning"]), ""])
    if document["correction"]:
        lines.extend(["**Correction:** supersedes " + esc(document["correction"]["supersedes"]) + "; " + esc(document["correction"]["reason"]), ""])
    lines.extend(["## Domains", "", "| Metric | Raw (exact) | Percentile | Reference n / median / range | Quality and reason |", "| --- | --- | --- | --- | --- |"])
    for d in document["domains"]:
        ref = d["reference"]
        reference = "NA" if ref is None else str(ref["count"]) + " / " + _ratio(ref["median"]) + " / " + _ratio(ref["min"]) + "–" + _ratio(ref["max"])
        lines.append("| " + esc(d["metric"]) + " | " + esc(_ratio(d["raw"]) + " " + d["unit"]) + " | " + esc(d["percentile_display"] if d["percentile_display"] is not None else "NA") + " | " + esc(reference) + " | " + esc(d["quality"] + (": " + d["reason"] if d["reason"] else "")) + " |")
    lines.extend(["", "## Sources and provenance", ""])
    for d in document["domains"]:
        p, ref = d["provenance"], d["reference"]
        lines.extend(["### " + esc(d["metric"]), "", "- Source: " + esc(d["source"]) + " — " + esc(d["source_url"]),
                      "- Retrieval ID: " + esc(p["retrieval_id"] if p["retrieval_id"] is not None else "NA") + "; SHA-256: " + esc(p["sha256"] or "NA") + "; source version: " + esc(p["source_version"] or "NA") + "; snapshot mode: " + esc(p["snapshot_mode"] or "NA"),
                      "- First seen: " + esc(p["first_seen_at"] or "NA") + "; source release: " + esc(p["source_release_at"] or "NA") + "; calendar: " + esc(p["calendar_id"] or "NA"),
                      ("- Source observation coverage: " if document["schema_version"] == 3 and "diagnostics" in d else "- Coverage evidence: ") + esc(p["coverage_start"] or "NA") + " to " + esc(p["coverage_end"] or "NA") + (" exclusive" if document["schema_version"] == 3 and "diagnostics" in d else "") + "; expected: " + esc(d["expected_count"] if d["expected_count"] is not None else "NA") + "; valid: " + esc(d["valid_count"]),
                      "- Missing dates: " + esc(", ".join(d["missing_dates"]) or "none") + "; excluded dates and values: " + esc(json.dumps(d["excluded"], ensure_ascii=False, separators=(",", ":")))])
        if d.get("attribution"):
            lines.append("- Attribution: " + esc(d["attribution"]))
        if document["schema_version"] == 3 and "diagnostics" in d:
            lines.append("- Source diagnostics: " + esc(json.dumps(d["diagnostics"], ensure_ascii=False)))
        if ref:
            lines.append("- Reference: " + esc(ref["start"]) + " to " + esc(ref["end_exclusive"]) + " exclusive; vintage: " + esc(ref["vintage"]) + "; SHA-256: " + esc(ref["hash"]) + "; excluded weeks: " + str(ref["excluded_weeks"]) + "; missingness: " + esc(json.dumps(ref["missingness"], sort_keys=True, ensure_ascii=False)))
            if "maximum_tie_count" in ref:
                lines.append("- Reference distinct values: " + str(ref["distinct_values"]) + "; largest tie: " + str(ref["maximum_tie_count"]) + "/" + str(ref["count"]))
        else:
            lines.append("- Reference: NA")
        lines.append("")
    lines.extend(["## Trends", "", esc(json.dumps(document["trends"], sort_keys=True, ensure_ascii=False)) if document["trends"] is not None else "NA — no comparable history supplied.", "", "## Limitations", ""])
    lines.extend("- " + esc(item) for item in document["limitations"])
    return ("\n".join(lines) + "\n").encode("utf-8")

def render(composite, references, **metadata):
    document = report(composite, references, **metadata)
    return {"json": json_bytes(document), "csv": csv_bytes(document), "markdown": markdown_bytes(document)}
