"""Run me when: I replay the private 2026 resilience experiment from local evidence."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta
from fractions import Fraction
from io import BytesIO
import hashlib
import json
from pathlib import Path

from provisional_study import REPO, exact, number, encode, build_reference, midrank
import resilience_dashboard
from mad_index.collect import air, critical, kev
from mad_index.resilience import DOMAINS, audit_network, google_events, ranked_events, select, summarize

VERSION = "MAD-resilience-1"
KEV_HASH = "995789d1d2691cf7b98643f2a1bf927ad3aeb4bc507d8ffbdd6b7907c1268bd1"
START = date(2026, 1, 5)
END = date(2026, 12, 14)
PINS = {
    "incidents": ("resilience-v1/incidents.json",
                  "ba4481a69f558cc92c7ea86c36f7d6560fda747cb37aca81436a343b840c5ebf"),
    "google": ("resilience-v1/google.json",
               "ae5918fdda0ca9cc27d5a452ed44ab4bbc823fa6c225ecb0b32e33c273f5b3fa"),
    "air": ("resilience-v1/flights-2026-10-full.zip",
            "7f876bd9087b402e9cb16cc9d91cca9a87f5b9f521ca60631512342e043b8b7a"),
    "mirror": ("validation-shadow/outputs/recent-eight-asof.json",
               "0b3dfc1e17956cfe8e5fa18c789c07818dc9fd352240a55f36e24dfaed5f2c85"),
    "comparison": ("provisional-domains/outputs/comparison.json",
                   "ef2532335ad3f9cad4c484f8e064834df6ac74d579994623630ab14b9dce97e0"),
    "holdout": ("validation-shadow/outputs/holdout.json",
                "f1c7f1acd45cda3764e6c1421d85f6ca32fb82651e326f40884476d1a8ce05a8"),
    "network": ("validation-shadow/inputs/ioda_bgp.json",
                "b7e2bbfbf1c44f7fdc4687710da336b876a53a5b9a5ab4c58f57254959f8b4af"),
    "development": ("six-domain-expansion/development-replay/ioda_bgp.bundle.json",
                    "0b14b272ccb7afb7f060d2640daf31deb4f9f6c9b4c2273cd6ddaf0a701f4b94"),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def failover(archive, rows):
    """Simulate a failed primary at each historical cutoff. Never use late receipts as live data."""
    observed = {r["week"]: r["components"]["CYB-01"]["percentile"] for r in rows}
    trials = []
    for row in archive["weeks"]:
        metric = row["domains"]["CYB-01"]
        week = row["week"]
        primary = dict(rank=None, reason="collector_failure", week=week,
                       cutoff=datetime.fromisoformat(row["cutoff"]))
        alternative = None
        if metric["percentile"] is not None:
            alternative = dict(source="kev-archive-simulation", reference=archive["reference_sha256"]["CYB-01"],
                               rank=number(metric["percentile"]), week=week, eligible=metric["reason"] is None,
                               available_at=datetime.fromisoformat(metric["prior_push"]),
                               next_push=datetime.fromisoformat(metric["next_push"]))
        rank, status = select("CYB-01", primary, alternative)
        trials.append(dict(week=week, cutoff=row["cutoff"], evidence=metric, status=status,
                           matches_revision=exact(rank) == observed[week] if rank is not None else None))
    return trials


def sensitivity(weeks):
    eligible = [c for c in weeks.values() if c["eligible"] >= 756 and
                all(c[k] >= 135 for k in ("CA", "DE", "JP", "KE", "BR"))]
    return {str(p): dict(eligible=len(eligible), positive=sum(c[f"drop{p}"] > 0 for c in eligible),
                         distinct=len({Fraction(c[f"drop{p}"], c["eligible"]) for c in eligible}))
            for p in (1, 5, 10)}


def evaluate(root):
    provenance = {}
    def pinned(name):
        path, digest = PINS[name]
        data = (root / path).read_bytes()
        if sha(data) != digest:
            raise ValueError("wrong evidence for " + name)
        provenance[name] = digest
        return data

    local = root / "resilience-v1"
    prior = json.loads(pinned("comparison"))
    holdout = json.loads(pinned("holdout"))
    network = audit_network(pinned("network"), START, END)
    development = audit_network(pinned("development"), date(2023, 1, 2), date(2025, 12, 29))
    events = ranked_events(json.loads(pinned("incidents")) + list(google_events(json.loads(pinned("google")))))
    flights = air.october(BytesIO(pinned("air")))
    nvd = critical.study(local)
    if sha(json.dumps(nvd["feeds"], sort_keys=True).encode()) != "85122aac87c1f44a280eccfc39626ddbd0ccb7fe2c930ec4e7cec1da0ae46b15":
        raise ValueError("NVD feed set differs from the frozen study")
    reference_rows = [{"week_start": w, "value": v["critical"]} for w, v in nvd["weeks"].items()
                      if w < "2025-12-29"]
    inputs = {year: meta["sha256"] for year, meta in nvd["feeds"].items()}
    ref = build_reference("CYB-CVSS9-01", reference_rows, inputs, sha(Path(critical.__file__).read_bytes()))
    if not ref.eligible:
        raise ValueError("unusable critical reference")
    rows = []
    for row, old in zip(prior["weeks"], holdout["weeks"], strict=True):
        week = row["week"]
        if week != old["week_start"]:
            raise ValueError("unaligned weeks")
        items = {k: dict(v, rank=number(v["percentile"])) for k, v in row["components"].items()}
        result = summarize(items)
        if (exact(result["value"]) != row["score"] or result["coverage"] != row["coverage"]
                or {k: exact(result[k]) for k in ("lower", "upper")} != row["bounds"]):
            raise ValueError("headline drift")
        net = network[week]
        item = items["NET-BGP-VIS-01"]
        actual = Fraction(net["drop10"], net["eligible"]) if item["raw"] else None
        if net["eligible"] != item["evidence"]["valid_count"] or number(item["raw"]) != actual:
            raise ValueError("BGP replay mismatch")
        cve = nvd["weeks"][week]
        rank = midrank(cve["critical"], ref) if cve["critical"] is not None else None
        start = datetime.fromisoformat(week + "T00:00:00Z")
        alerts = [x["event"]["provider"] + " P" + str(x["tier"]) for x in events
                  if datetime.fromisoformat(x["event"]["start"]) < start + timedelta(weeks=1)
                  and datetime.fromisoformat(x["event"]["end"]) > start]
        for key in ("peak", "value", "lower", "upper"):
            result[key] = exact(result[key])
        definitive = old["components"]["HAZ-KP-01"]["percentile"]
        rows.append(dict(week=week, **result, components=row["components"], network=net, alerts=alerts,
                         critical=cve, critical_percentile=exact(rank), flights=flights.get(week),
                         definitive_kp=definitive, definitive_hours=old["components"]["HAZ-KP-01"]["raw"]))
    return dict(version=VERSION, inputs=provenance, weeks=rows, events=events, nvd=nvd["feeds"],
                failover=failover(json.loads(pinned("mirror")), rows),
                critical_reference=json.loads(ref.manifest_bytes), network_reference=sensitivity(development),
                network_comparison=sensitivity(network))


def fmt(value):
    return "NA" if value is None else f"{float(number(value)):.1f}"


def rate(n, d):
    return f"{100*n/d:.2f}%" if d else "NA"


def report(data):
    weeks = data["weeks"]
    missing = sum(r["value"] is None for r in weeks)
    partial = sum(r["observability"] == "degraded" and r["value"] is not None for r in weeks)
    capped = sum(number(r["critical_percentile"]) == 100 for r in weeks)
    trials = data["failover"]
    recovered = sum(t["status"] == "backup" for t in trials)
    matched = sum(t["matches_revision"] is True for t in trials)
    paired = [r for r in weeks if r["definitive_kp"] is not None]
    hours_equal = sum(r["definitive_hours"] == r["components"]["HAZ-KP-NOW-01"]["raw"] for r in paired)
    same = sum(r["definitive_kp"] == r["components"]["HAZ-KP-NOW-01"]["percentile"] for r in paired)
    lines = ["# MAD | Stress and observability", "",
             "**Private retrospective study · January 5 to December 13, 2026 · MAD-resilience-1**", "",
             f"**{len(weeks)-missing} of {len(weeks)} weeks have a score.** {missing} have bounds. "
             f"{partial} scored weeks have partial observations. All scores and bounds match the frozen edition.", "",
             "The six ranks each carry one sixth of the score. Their historical center is 50. "
             "The reference runs from January 2, 2023 through December 28, 2025. "
             "Each missing rank adds 16.7 points of uncertainty. The bounds cover all possible scores.", "",
             "**November 9 week · Microsoft 365**  The score was 52.1 during a major service incident. "
             "BGP showed no drop even at 1% across 815 eligible country-hours. The remaining 25 were unavailable. "
             "Routing visibility alone missed the service disruption.", "",
             "## Where observation failed", "",
             "BGP coverage requires 756 of 840 country-hours and 135 per country. "
             "Missing samples invalidate the current hour. The rolling median also needs 152 valid hours "
             "in the prior 168. Losses below are mutually exclusive.", "",
             "| Week | Eligible country-hours | Country-hours with sample loss | Country-hours without baseline | Hours affected in all five countries |",
             "|---|---:|---:|---:|---:|"]
    for row in weeks:
        n = Counter(row["network"])
        if row["statuses"]["NET-BGP-VIS-01"] == "missing":
            lines.append(f"| {row['week']} | {n['eligible']} | {n['missing']} | {n['baseline']} | {n['all_missing_hours']} |")
    lines += ["", "A simultaneous loss can reflect a shared collection problem. Its cause remains unknown. "
              "On October 26 all four rail records arrived. The CSXT notice left the completeness of terminal dwell unverified.", "",
              "## Service incidents ranked for review", "",
              "P1 requires a broad outage across services lasting at least an hour. P2 covers other outages or "
              "multi-service disruptions of at least an hour. P3 covers the rest. Within a tier, outages "
              "come first, then service breadth, then duration. "
              "These are incident windows. Impact can vary within each window.", "",
              "| Priority | Provider | Start UTC | Window | Scope | Service impact |",
              "|---|---|---|---:|---|---|"]
    for record in data["events"]:
        e = record["event"]
        hours, mins = divmod(record["minutes"], 60)
        minimum = "≥" if e.get("minimum") else ""
        lines.append(f"| P{record['tier']} | [{e['provider']}]({e['source']}) | {e['start'][:16].replace('T',' ')} "
                     f"| {minimum}{hours}h {mins:02}m | {e['scope']} | {'outage' if e['outage'] else 'degradation'} |")
    lines += ["", "The [Microsoft](https://downforeveryoneorjustme.com/microsoft) and "
              "[Office 365](https://downforeveryoneorjustme.com/office-365) user reports describe one incident. "
              "The provider window spans 23 h 50 m. The BGP shortfall share that week was zero. "
              "AWS shows a minimum between two updates. Google windows use status feed times. "
              "The five-provider review includes Network Solutions, for which no qualified event was available. "
              "A blank week means no event in this sample. It cannot establish uptime.", "",
              "## BGP sensitivity", "", "Weeks with at least one qualifying drop / eligible weeks. "
              "Each threshold uses the same trailing seven-day median and coverage rules.", "",
              "| Drop | Reference | 2026 | Distinct 2026 shares |", "|---|---:|---:|---:|"]
    for key, a in data["network_reference"].items():
        b = data["network_comparison"][key]
        lines.append(f"| {key}% | {a['positive']}/{a['eligible']} | {b['positive']}/{b['eligible']} | {b['distinct']} |")
    lines += ["", "## Air transport", "", "US domestic reporting carriers, October file only. "
              "Cancellation rates use scheduled flights. Delay rates use measured arrivals at least 15 minutes late. "
              "Partial weeks retain observed counts only.", "",
              "| Week | Days | Scheduled | Cancelled | Rate | Delayed | Rate |", "|---|---:|---:|---:|---:|---:|---:|"]
    for row in weeks:
        f = row["flights"]
        if f:
            complete = f["days"] == 7
            cr = rate(f["cancelled"], f["scheduled"]) if complete else "NA"
            dr = rate(f["delayed"], f["arrivals"]) if complete and not f["unknown"] else "NA"
            lines.append(f"| {row['week']} | {f['days']} | {f['scheduled']:,} | {f['cancelled']:,} | {cr} | {f['delayed']:,} | {dr} |")
    lines += ["", "## Backup trials", "",
              f"The CISA mirror recovered {recovered} of {len(trials)} simulated primary failures. "
              f"{matched} recovered ranks matched the later edition. Only verified public push windows qualify. "
              "These receipts arrived later. The other weeks stayed missing in the simulation.", "",
              f"Definitive and nowcast GFZ hours matched in {hours_equal} of {len(paired)} paired weeks. "
              f"Only {same} percentile ranks matched exactly. "
              "Both depend on GFZ. The two releases use different references.", "",
              "## Weekly stress", "", "Peak and breadth use observed ranks only. Breadth counts ranks ≥90. "
              "Complete means all primary measurements passed and reported counts were full. "
              "Partial samples can still pass. No substitute entered the score.", "",
              "| Week | Cyber | Finance | Hazard | Internet | Logistics | GEO | Score or bounds | Peak | Breadth | Coverage | Observability and service alerts |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in reversed(weeks):
        values = [fmt(r["components"][k]["percentile"]) for k in DOMAINS]
        score = fmt(r["value"]) if r["value"] else fmt(r["lower"]) + "–" + fmt(r["upper"])
        lines.append("| " + " | ".join([r["week"], *values, score, fmt(r["peak"]), str(r["breadth"]),
                     f"{r['coverage']}/6", " · ".join([r["observability"], *r["flags"], *r["alerts"]])]) + " |")
    lines += ["", "## Cyber cross-check", "", "KEV counts first catalog additions. CVSS counts newly published "
              "non-rejected CVEs with a selected base score ≥9.0. Prefer v4.0, then v3.1, then v3.0. "
              "The rank uses the observed critical count against the 156-week reference. "
              f"The count reached rank 100 in {capped} weeks. Publication volume and rating coverage can move "
              "the count. Compare the share among rated CVEs. Revisions are included.", "",
              "| Week | KEV added | Published | Rated | Coverage | Unrated | CVSS ≥9 | Share of rated | Count rank |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in reversed(weeks):
        c = r["critical"]
        lines.append(f"| {r['week']} | {number(r['components']['CYB-01']['raw'])} | {c['published']} | {c['rated']} "
                     f"| {rate(c['rated'], c['published'])} | {c['unrated']} | {c['critical'] if c['rated'] else 'NA'} "
                     f"| {rate(c['critical'], c['rated'])} | {fmt(r['critical_percentile'])} |")
    lines += ["", "Sources include CISA KEV, OFR FSI, GFZ Kp nowcasts, Georgia Tech IODA and providers, "
              "STB EP 724 and Caldara–Iacoviello daily GPR. Supplementary evidence comes from "
              "[NIST NVD](https://nvd.nist.gov/vuln/data-feeds), [BTS](https://www.transtats.bts.gov/ot_delay/) "
              "and the linked providers. All comparisons are exploratory and use revised data. "
              "This product uses data from the NVD API but is not endorsed or certified by the NVD.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if any(path.resolve().is_relative_to(REPO) for path in (args.root, args.out)):
        parser.error("keep private results outside the repository")
    result = evaluate(args.root)
    catalog = (args.root / "six-domain-expansion/development-replay/blobs/cisa_kev" / KEV_HASH).read_bytes()
    if sha(catalog) != KEV_HASH:
        raise ValueError("wrong KEV snapshot")
    entries = kev.parse_catalog(catalog).entries
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / "resilience.json").write_bytes(encode(result))
    (args.out / "resilience.md").write_bytes(report(result).encode())
    resilience_dashboard.build(result, entries, args.out)
