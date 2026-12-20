"""Run me when: I compare the new fast provisional domains with the retained study.

Keep receipts, reference manifests, result JSON and Markdown outside Git.
The 2026 comparison is exploratory because the earlier holdout was opened.
"""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from mad_index.score.baseline import Reference, midrank
from mad_index.score.composite import arithmetic_summary
import provisional_gfz as gfz
import provisional_gpr as gpr
import provisional_ucdp as ucdp

HAZ = "HAZ-KP-NOW-01"
GEO = "GEO-GPR-01"
VIOLENCE = "GEO-UCDP-CAND-WEEK-01"
KEEP = ("CYB-01", "FIN-01", "NET-BGP-VIS-01", "LOG-STB-01")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def exact(value):
    if value is None:
        return None
    value = Fraction(value)
    return {"numerator": value.numerator, "denominator": value.denominator}


def number(value):
    return (None if value is None else Fraction(value["numerator"], value["denominator"])
            if isinstance(value, dict) else Fraction(value))


def authenticated(directory, protocol_path):
    raw_protocol = protocol_path.read_bytes()
    protocol = json.loads(raw_protocol)
    receipt_path = directory / "receipt.json"
    receipt_bytes = receipt_path.read_bytes()
    receipt = json.loads(receipt_bytes)
    if receipt["protocol_sha256"] != digest(raw_protocol):
        raise ValueError("receipt protocol hash mismatch")
    scope = {i["name"]: i for i in protocol["inputs"]}
    if {r["name"] for r in receipt["entries"]} != set(scope) or len(receipt["entries"]) != len(scope):
        raise ValueError("receipt roster mismatch")
    data, metadata = {}, {}
    for entry in receipt["entries"]:
        approved = scope[entry["name"]]
        if entry["url"] != approved["url"] or entry["limit"] != approved["limit"]:
            raise ValueError("receipt source mismatch")
        if not entry["accepted"]:
            continue
        body = (directory / entry["name"]).read_bytes()
        received = datetime.fromisoformat(entry["received_at"])
        started = datetime.fromisoformat(entry["started_at"])
        if (entry["http_status"] != "200" or entry["exit_code"] != 0 or received < started
                or received.utcoffset() != timedelta(0) or started.utcoffset() != timedelta(0)
                or len(body) != entry["bytes"] or not 0 < len(body) <= approved["limit"]
                or digest(body) != entry["sha256"]):
            raise ValueError("receipt body or timestamp mismatch")
        data[entry["name"]] = body
        metadata[entry["name"]] = {**entry, "receipt_sha256": digest(receipt_bytes)}
    return data, metadata


def build_reference(metric, rows, hashes, protocol_sha):
    values = tuple(number(r["value"]) for r in rows if r["value"] is not None)
    if len(rows) != 156:
        raise ValueError("incorrect reference roster")
    eligible = len(values) >= 104 and len(set(values)) >= 2
    manifest = encode({"metric": metric, "protocol_sha256": protocol_sha, "reference_start": "2023-01-02",
                       "reference_end_exclusive": "2025-12-29", "source_sha256": hashes,
                       "eligible": eligible, "eligible_weeks": len(values), "unique_values": len(set(values)),
                       "vintage": "retrospective_provisional", "weeks": list(rows)})
    return Reference(manifest, digest(manifest), values, eligible, None if eligible else "insufficient_or_constant_reference",
                     False, metric, protocol_sha, "provisional-exploration-1")


def rank_rows(rows, reference):
    result = {}
    for row in rows:
        week = row.get("week_start", row.get("start"))
        if week in result:
            raise ValueError("duplicate comparison week")
        raw = number(row["value"])
        rank = None if raw is None else midrank(raw, reference)
        result[week] = {"raw": exact(raw), "percentile": exact(rank), "evidence": row}
    return result


def paired(left, right):
    common = [(left[k], right[k]) for k in sorted(set(left) & set(right))
              if left[k] is not None and right[k] is not None]
    return {"paired_weeks": len(common), "equal_weeks": sum(a == b for a, b in common),
            "different_weeks": sum(a != b for a, b in common),
            "max_absolute_difference": exact(max((abs(a - b) for a, b in common), default=Fraction())) if common else None}


def report(result):
    def fmt(value):
        return "NA" if value is None else f"{float(number(value)):.1f}"

    def rank(value):
        if value is None:
            return '<span style="color:#777">NA</span>'
        v = float(number(value))
        color = "#a92e31" if v >= 90 else "#af6618" if v >= 75 else "#284d79"
        return f'<span style="color:{color};font-weight:600">{v:.1f}</span>'

    def table(weeks):
        header = ["| Week starts | Cyber | Finance | Hazard | Internet | Logistics | GEO risk | Coverage | Score or bounds | UCDP count |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for week in weeks:
            components = week["components"]
            values = [rank(components[k]["percentile"]) for k in (KEEP[0], KEEP[1], HAZ, KEEP[2], KEEP[3], GEO)]
            score = fmt(week["score"]) if week["score"] is not None else f'{fmt(week["bounds"]["lower"])}–{fmt(week["bounds"]["upper"])}'
            candidate = week["candidate_violence"]
            header.append("| " + " | ".join([week["week"], *values, f'{week["coverage"]}/6', score,
                                               fmt(candidate["raw"]) if candidate else "NA"]) + " |")
        return header

    total = len(result["weeks"])
    lines = ["# MAD Index — provisional six-domain results", "",
             "**Exploratory retrospective data ending December 13, 2026.** The two new metrics use separately frozen 2023–2025 references. This comparison was constructed after the original holdout was opened. Historical Friday-cutoff availability remains unqualified. The eight genuine future shadow weeks are required.", "",
             f'**{result["complete_baskets"]}/{total} complete weeks**. A numeric score uses six equally weighted empirical percentile ranks. Incomplete weeks show the possible score interval.', "",
             "## Source coverage and reference eligibility", "",
             "| Source / metric | Eligible reference weeks | Eligible 2026 weeks | Reference distinct values |",
             "|---|---:|---:|---:|"]
    for label, metric in (("GFZ nowcast — Hazard", HAZ), ("Caldara–Iacoviello daily GPR — GEO", GEO), ("UCDP Candidate — monthly cross-check", VIOLENCE)):
        ref = result["references"].get(metric, {})
        lines.append(f'| {label} | {ref.get("weeks", 0)}/156 | {result["source_coverage"].get(metric, 0)}/{total} | {ref.get("distinct", 0)} |')
    lines += ["", "## Last eight weeks", "", *table(result["weeks"][-8:]), "", "## All 49 weeks", "", *table(result["weeks"]), "",
              "## Interpretation and source attribution", "",
              "- Hazard uses GFZ's archived and live nowcast Kp; weekly hours at Kp ≥ 7 require all 56 three-hour slots. Attribution: GFZ, Matzka et al. (2021), [dataset DOI](https://doi.org/10.5880/Kp.0001), [paper](https://doi.org/10.1029/2020SW002641), [data](https://kp.gfz.de/en/data).",
              "- Geopolitical risk uses the arithmetic mean of seven daily GPRD values; it measures newspaper attention to threats and acts. The daily series has a weekly release cadence and revisions. Attribution: Caldara and Iacoviello (2022), [authors' data and documentation](https://www.matteoiacoviello.com/gpr.htm), [paper](https://doi.org/10.1257/aer.20191823).",
              "- UCDP Candidate is a slower, separate cross-check of provisional organized-violence records; monthly lag, revision and unresolved adjacent endpoints limit this count. Attribution: UCDP, Hegre, Croicu, Eck and Högbladh (2020), [paper](https://doi.org/10.1177/2053168020935257), [data and codebooks](https://ucdp.uu.se/downloads/).",
              "- All three data sources use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Transformed here into weekly statistics and empirical ranks. Cyber, Finance, Internet and Logistics use ranks from the retained retrospective study.", "",
              "Full exact values, reference manifests and receipts accompany this report in JSON. A 40/49 retrospective coverage target is a diagnostic; the method change requires fresh prospective validation.", ""]
    return "\n".join(lines)


def study(capture_dir, retry_dir, retry_protocol, holdout_path, prior_reference_dir, out):
    protocol_path = REPO / "plans/provisional-domains/protocol.json"
    raw_protocol = protocol_path.read_bytes()
    protocol_sha = digest(raw_protocol)
    protocol = json.loads(raw_protocol)
    bodies, metadata = authenticated(capture_dir, protocol_path)
    if retry_dir:
        retry, retry_meta = authenticated(retry_dir, retry_protocol)
        approved = {i["name"]: i for i in protocol["inputs"]}
        if set(retry) & set(bodies) or any(k not in approved or retry_meta[k]["url"] != approved[k]["url"] or retry_meta[k]["limit"] != approved[k]["limit"] for k in retry):
            raise ValueError("retry exceeds original source scope")
        bodies.update(retry); metadata.update(retry_meta)
    raw_holdout = holdout_path.read_bytes()
    if digest(raw_holdout) != protocol["retained_prior_holdout_sha256"]:
        raise ValueError("retained holdout mismatch")
    prior = json.loads(raw_holdout)
    if prior["reference_release_id"] != protocol["retained_reference_release_id"]:
        raise ValueError("retained reference identity mismatch")
    for metric in ("HAZ-KP-01", "GEO-UCDP-WEEK-01", *KEEP):
        reference_path = prior_reference_dir / f"reference_{metric}.json"
        if digest(reference_path.read_bytes()) != prior["reference_sha256"][metric]:
            raise ValueError("retained reference file mismatch")
    archive = {}
    for year in (2023, 2024, 2025, 2026):
        archive.update(gfz.parse_wdc(bodies[f"gfz-{year}.wdc"], year))
    live = {}
    for name, offset in (("gfz-live-previous.wdc", -1), ("gfz-live-current.wdc", 0)):
        received = datetime.fromisoformat(metadata[name]["received_at"]).date()
        current = received.replace(day=1)
        previous = (current - timedelta(days=1)).replace(day=1)
        start = previous if offset == -1 else current
        end = current if offset == -1 else received + timedelta(days=1)
        for d, values in gfz.parse_wdc(bodies[name], start.year, mode="live", start=start, end=end, as_of=received).items():
            if d in live and live[d] != values:
                raise ValueError("conflicting live day")
            live[d] = values
    days, origins = gfz.merge_days(archive, live)
    fast_ref, fast_eval = gfz.weekly(days, *gfz.REFERENCE), gfz.weekly(days, *gfz.HOLDOUT)
    gpr_days = gpr.parse_xls(bodies["gpr-daily.xls"])
    if max(gpr_days) > datetime.fromisoformat(metadata["gpr-daily.xls"]["received_at"]).date():
        raise ValueError("future GPR date")
    gpr_ref, gpr_eval = gpr.weekly(gpr_days, *gpr.REFERENCE), gpr.weekly(gpr_days, *gpr.HOLDOUT)
    candidate_error = None
    try:
        vr = ucdp.weekly({v: bodies.get(f"ucdp-{v}.csv") for v in ucdp.REFERENCE}, start=gfz.REFERENCE[0], end=gfz.REFERENCE[1], period="reference")
        ve = ucdp.weekly({v: bodies.get(f"ucdp-{v}.csv") for v in ucdp.HOLDOUT}, start=gfz.HOLDOUT[0], end=gfz.HOLDOUT[1], period="holdout")
    except ValueError as exc:
        vr, ve = (), ()
        candidate_error = str(exc)
    sources = {HAZ: (fast_ref, fast_eval, "gfz-"), GEO: (gpr_ref, gpr_eval, "gpr-"), VIOLENCE: (vr, ve, "ucdp-")}
    refs, by_metric = {}, {}
    out.mkdir(parents=True, exist_ok=True)
    for metric, (reference_rows, comparison_rows, prefix) in sources.items():
        if not reference_rows:
            continue
        reference_names = {HAZ: {f"gfz-{year}.wdc" for year in (2023, 2024, 2025)},
                           GEO: {"gpr-daily.xls"},
                           VIOLENCE: {f"ucdp-{version}.csv" for version in ucdp.REFERENCE}}[metric]
        hashes = {k: v["sha256"] for k, v in metadata.items() if k in reference_names}
        ref = build_reference(metric, reference_rows, hashes, protocol_sha)
        refs[metric] = ref
        (out / f"reference_{metric}.json").write_bytes(ref.manifest_bytes)
        by_metric[metric] = rank_rows(comparison_rows, ref)
    updated = []
    for row in prior["weeks"]:
        week = row["week_start"]
        components = {metric: row["components"][metric] for metric in KEEP}
        components.update({metric: by_metric[metric][week] for metric in (HAZ, GEO)})
        scores = [number(x["percentile"]) for x in components.values() if x["percentile"] is not None]
        summary = arithmetic_summary(scores, 6)
        updated.append({"week": week, "cutoff": row["cutoff"], "components": components,
                        "coverage": len(scores), "score": exact(summary["value"]),
                        "bounds": {k: exact(summary[k]) for k in ("lower", "upper")},
                        "candidate_violence": by_metric.get(VIOLENCE, {}).get(week),
                        "gfz_origins": sorted(set(o for i in range(7) for o in origins.get(date.fromisoformat(week) + timedelta(days=i), ())))})
    prior_ref = {metric: {r["week"]: Fraction(r["numerator"], r["denominator"])
                          for r in json.loads((prior_reference_dir / f"reference_{metric}.json").read_bytes())["eligible"]}
                 for metric in ("HAZ-KP-01", "GEO-UCDP-WEEK-01")}
    paired_haz = paired({r["week_start"]: number(r["value"]) for r in fast_ref}, prior_ref["HAZ-KP-01"])
    paired_eval = paired({r["week_start"]: number(r["value"]) for r in fast_eval}, {r["week_start"]: number(r["components"]["HAZ-KP-01"]["raw"]) for r in prior["weeks"]})
    paired_violence = paired({r["start"]: number(r["value"]) for r in vr}, prior_ref["GEO-UCDP-WEEK-01"]) if vr else None
    result = {"label": "MAD six-domain provisional exploratory comparison", "protocol_sha256": protocol_sha,
              "prior_holdout_sha256": digest(raw_holdout), "source_receipts": metadata,
              "references": {k: {"sha256": v.sha256, "eligible": v.eligible, "weeks": len(v.values), "distinct": len(set(v.values))} for k, v in refs.items()},
              "source_coverage": {k: sum(r["percentile"] is not None for r in v.values()) for k, v in by_metric.items()},
              "candidate_error": candidate_error, "gfz_paired_reference": paired_haz, "gfz_paired_2026": paired_eval,
              "ucdp_paired_reference": paired_violence, "latest_gpr_day": max(gpr_days).isoformat(),
              "coverage_distribution": dict(Counter(w["coverage"] for w in updated)), "complete_baskets": sum(w["coverage"] == 6 for w in updated),
              "weeks": updated, "historical_cutoff_availability": "unqualified", "prospective": "required"}
    (out / "comparison.json").write_bytes(encode(result))
    (out / "results-view.md").write_text(report(result), encoding="utf-8")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("capture_dir", "retry_dir", "retry_protocol", "holdout_path", "prior_reference_dir", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    result = study(**vars(args))
    print(json.dumps({k: result[k] for k in ("references", "source_coverage", "complete_baskets", "coverage_distribution", "candidate_error", "gfz_paired_reference", "gfz_paired_2026", "ucdp_paired_reference")}, indent=2))
