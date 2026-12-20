"""Run me when: I compare the eight dated GPR archive vintages with current values.

Public GitHub push events can prove availability of an immutable archive file
by a cutoff. They do not prove that the entire index was available then.
"""
import argparse
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import json
from pathlib import Path
from provisional_study import authenticated, digest, encode, exact, number
from mad_index.score.baseline import Reference, midrank
import provisional_gpr as gpr


def compare(capture, protocol, public_capture, public_protocol, reference, current, output):
    bodies, receipts = authenticated(capture, protocol)
    proof, proof_receipts = authenticated(public_capture, public_protocol)
    now = json.loads(current.read_bytes())
    raw_reference = reference.read_bytes()
    ref_manifest = json.loads(raw_reference)
    sha = digest(raw_reference)
    if sha != now["references"]["GEO-GPR-01"]["sha256"] or ref_manifest["metric"] != "GEO-GPR-01":
        raise ValueError("reference identity mismatch")
    values = tuple(number(w["value"]) for w in ref_manifest["weeks"] if w["value"] is not None)
    ref = Reference(raw_reference, sha, values, len(values) >= 104 and len(set(values)) >= 2,
                    None, False, "GEO-GPR-01", ref_manifest["protocol_sha256"], "provisional-exploration-1")
    events = json.loads(bodies.get("events.json", b"[]"))
    if not isinstance(events, list):
        raise ValueError("invalid events response")
    public_push = {}
    for event in events:
        if (event.get("type") == "PushEvent" and event.get("public") is True
                and event.get("repo", {}).get("name") == "iacoviel/iacoviel.github.io"
                and event.get("payload", {}).get("ref") == "refs/heads/master"):
            at = datetime.fromisoformat(event["created_at"])
            if at.utcoffset() != timedelta(0):
                raise ValueError("non-UTC push event")
            head = event["payload"]["head"]
            if head not in public_push or at < public_push[head][0]:
                public_push[head] = (at, event["id"])
    rows = []
    for week in now["weeks"][-8:]:
        start = date.fromisoformat(week["week"])
        release_day = start + timedelta(days=7)
        cutoff = datetime.fromisoformat(week["cutoff"])
        name = f"gpr-{release_day:%Y%m%d}.xls"
        if name not in bodies:
            rows.append({"week": week["week"], "cutoff": week["cutoff"], "reason": "archive_missing"})
            continue
        days = gpr.parse_xls(bodies[name])
        if max(days) > release_day:
            raise ValueError("dated vintage contains later source date")
        row = gpr.weekly(days, start, release_day)[0]
        raw = number(row["value"])
        current_raw = number(week["components"]["GEO-GPR-01"]["raw"])
        url = receipts[name]["url"]
        head = url.split("/")[5]
        evidence = "direct_public_push"
        observed_head = head
        if release_day == date(2026, 11, 30):
            proof_name = "gpr-20261130-public-head.xls"
            if proof.get(proof_name) == bodies[name]:
                observed_head = proof_receipts[proof_name]["url"].split("/")[5]
                evidence = "identical_file_at_public_push_head"
        event = public_push.get(observed_head)
        available = event is not None and release_day <= event[0].date() and event[0] <= cutoff
        rows.append({"week": week["week"], "cutoff": week["cutoff"], "vintage_date": release_day.isoformat(),
                     "archive_sha256": receipts[name]["sha256"], "archive_url": url,
                     "latest_source_date": max(days).isoformat(), "raw": exact(raw),
                     "percentile_using_current_reference": exact(midrank(raw, ref)) if raw is not None else None,
                     "current_raw": exact(current_raw),
                     "difference": exact(raw-current_raw) if raw is not None and current_raw is not None else None,
                     "source_value_available_by_cutoff": bool(available and raw is not None),
                     "availability_evidence": {"kind": evidence, "public_head": observed_head,
                                               "event_id": event[1], "pushed_at": event[0].isoformat()} if available else None,
                     "reason": row["reason"] if raw is None else None if available else "independent_publication_time_unqualified"})
    result = {"reference_sha256": sha, "current_comparison_sha256": digest(current.read_bytes()),
              "archive_receipts": receipts, "additional_public_head_receipt": proof_receipts,
              "eligible_vintages": sum(r.get("raw") is not None for r in rows),
              "public_availability_confirmed": sum(r.get("source_value_available_by_cutoff", False) for r in rows),
              "equal_to_latest": sum(number(r.get("difference")) == Fraction() for r in rows),
              "rows": rows, "qualification": "source archive availability only; reference vintage and complete-index historical cutoff remain unqualified"}
    output.write_bytes(encode(result))
    def f(v):
        return "NA" if v is None else f"{float(number(v)):.2f}"
    lines = ["# GPR — recent eight dated vintages", "",
             f'**{result["eligible_vintages"]}/8** dated workbooks contain all seven target days. Public push events establish that **{result["public_availability_confirmed"]}/8** exact source values were available by the corresponding Friday cutoff. This is source-level availability evidence. The current reference and full-index historical cutoff remain unqualified.', "",
             "| Week starts | Dated vintage | Through date | Vintage GPR mean | Latest revised | Delta | Public availability by cutoff |",
             "|---|---|---|---:|---:|---:|---|"]
    for r in rows:
        event = r.get("availability_evidence")
        availability = event["pushed_at"] if event else "Unqualified" if r.get("raw") is not None else "Incomplete days"
        lines.append(f'| {r["week"]} | {r.get("vintage_date", "NA")} | {r.get("latest_source_date", "NA")} | {f(r.get("raw"))} | {f(r.get("current_raw"))} | {f(r.get("difference"))} | {availability} |')
    lines += ["", "Source: Caldara and Iacoviello (2022), [original GPR data](https://www.matteoiacoviello.com/gpr.htm), [dated author workbooks](https://github.com/iacoviel/iacoviel.github.io/tree/master/gpr_archive_files), and [GitHub repository events](https://docs.github.com/en/rest/activity/events). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Weekly arithmetic means and differences are transformations. GitHub's public event API is limited to recent 30-day history. Exact values and archive URL, digest, receipts and push evidence are retained in JSON.", ""]
    output.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("capture", "protocol", "public_capture", "public_protocol", "reference", "current", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = compare(**vars(args))
    print(json.dumps({k: result[k] for k in ("eligible_vintages", "public_availability_confirmed", "equal_to_latest", "rows")}, indent=2))
