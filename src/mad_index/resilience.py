"""Exploratory evidence. Do not mutate an accepted MAD edition."""
from collections import Counter, deque
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from statistics import median

from .collect.ioda_bgp import COUNTRIES, read_pages
from .score.composite import arithmetic_summary

DOMAINS = {"CYB-01": "Cyber", "FIN-01": "Finance", "HAZ-KP-NOW-01": "Hazard",
           "NET-BGP-VIS-01": "Internet", "LOG-STB-01": "Logistics", "GEO-GPR-01": "Geopolitical"}
PROVIDERS = ("Microsoft", "Cloudflare", "Google", "Network Solutions", "AWS")
# Only the pinned historical mirror simulation can use this substitution.
MIRROR = ("kev-archive-simulation", "c423343243fe5cfffeccf35d3307405f949ba714279a21bc97232af92749d28b")


def select(metric, primary, alternative=None):
    """A mirror can restore transport only. Preserve quality exclusions."""
    if metric not in DOMAINS:
        raise ValueError("unknown metric")
    if primary["rank"] is not None:
        return primary["rank"], "primary"
    if alternative and primary["reason"] in {"collector_failure", "provider_unavailable"}:
        if (metric == "CYB-01" and (alternative["source"], alternative["reference"]) == MIRROR
                and alternative["week"] == primary["week"] and alternative["eligible"] is True
                and alternative["available_at"] < primary["cutoff"] < alternative["next_push"]
                and type(alternative["rank"]) in (int, Fraction) and 0 <= alternative["rank"] <= 100):
            return alternative["rank"], "backup"
    return None, "missing"


def summarize(components, alternatives=None):
    if set(components) != set(DOMAINS):
        raise ValueError("incomplete domain roster")
    ranks, statuses, flags = {}, {}, []
    for key, label in DOMAINS.items():
        item = components[key]
        backup = (alternatives or {}).get(key)
        rank, status = select(key, item, backup)
        statuses[key] = status
        if rank is not None:
            ranks[label] = rank
        evidence = item["evidence"]
        if status != "primary":
            flags.append(f"{label} {status} ({item['reason'] or 'unknown'})")
        elif evidence.get("valid_count", 0) < evidence.get("expected_count", 0):
            flags.append(f"{label} partial {evidence['valid_count']}/{evidence['expected_count']}")
    summary = arithmetic_summary(list(ranks.values()), 6)
    peak = max(ranks.values(), default=None)
    return dict(summary, peak=peak, leaders=[k for k, x in ranks.items() if x == peak],
                coverage=len(ranks), statuses=statuses, flags=flags,
                observability="blind" if not ranks else "degraded" if flags else "complete")


def audit_network(data, start, end):
    """Independently replay pinned IODA pages. Split sample loss from baseline loss."""
    pages = read_pages(data, "ioda_bgp", byte_cap=200_000_000, page_cap=40)
    history = {code: deque(maxlen=168) for code in COUNTRIES}
    weeks = {}
    expected = start - timedelta(weeks=4)
    for page in sorted(pages.values(), key=lambda p: p.params["from"]):
        series = {s["entityCode"]: s["values"] for group in page.data["data"] for s in group}
        day = datetime.fromtimestamp(page.params["from"], timezone.utc).date()
        if day != expected or set(series) != set(COUNTRIES):
            raise ValueError("unexpected panel or date")
        for offset in range(0, len(series["CA"]), 2016):
            counts = Counter()
            for i in range(offset, offset + 2016, 12):
                missing = 0
                for code in COUNTRIES:
                    window = history[code]
                    samples = series[code][i:i+12]
                    if len(samples) != 12:
                        raise ValueError("truncated hour")
                    valid = all(type(x) is int and x >= 0 for x in samples)
                    value = median(samples) if valid else None
                    prior = [x for x in window if x is not None]
                    window.append(value)
                    if value is None:
                        missing += 1
                        counts["missing"] += 1
                    elif len(prior) < 152 or (base := median(prior)) <= 0:
                        counts["baseline"] += 1
                    else:
                        counts[code] += 1
                        counts["eligible"] += 1
                        for percent in (1, 5, 10):
                            counts[f"drop{percent}"] += int(100 * value <= (100-percent) * base)
                counts["all_missing_hours"] += int(missing == 5)
            if expected >= start:
                weeks[expected.isoformat()] = counts
            expected += timedelta(weeks=1)
    if expected != end:
        raise ValueError("incorrect panel end")
    return weeks


def ranked_events(events):
    """Prioritize reach and service breadth before duration. Never sum overlapping alerts."""
    result = {}
    for event in events:
        key = event["provider"], event["incident"]
        if key[0] not in PROVIDERS or not key[1] or not event["source"].startswith("https://"):
            raise ValueError("unknown provider or missing evidence")
        if key in result:
            if result[key]["event"] != event:
                raise ValueError("resolve conflicting incident records")
            continue
        start = datetime.fromisoformat(event["start"])
        end = datetime.fromisoformat(event["end"])
        if (start.utcoffset() != timedelta(0) or end.utcoffset() != timedelta(0)
                or end <= start or event["scope"] not in ("broad", "regional", "subset")
                or type(event["multiple"]) is not bool or type(event["outage"]) is not bool):
            raise ValueError("invalid incident scope")
        minutes = int((end-start).total_seconds() // 60)
        if event["outage"] and event["multiple"] and event["scope"] == "broad" and minutes >= 60:
            tier = 1
        elif minutes >= 60 and (event["outage"] or event["multiple"]):
            tier = 2
        else:
            tier = 3
        result[key] = {"tier": tier, "minutes": minutes, "event": event}
    return sorted(result.values(), key=lambda x: (x["tier"], not x["event"]["outage"],
                  not x["event"]["multiple"], -x["minutes"], x["event"]["incident"]))


def google_events(rows):
    for row in rows:
        if row["status_impact"] == "SERVICE_INFORMATION":
            continue
        # A global endpoint tag can accompany a regional failure. Require review for broad scope.
        yield dict(provider="Google", incident=row["id"], start=row["begin"], end=row["end"],
                   multiple=len(row["affected_products"]) > 1,
                   outage=row["status_impact"] == "SERVICE_OUTAGE",
                   scope="regional",
                   source="https://status.cloud.google.com/incidents/" + row["id"])
