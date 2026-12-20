"""Reconstruct the qualified five-country BGP visibility weekly measure."""
from collections import deque
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction

from .weekly_evidence import WeeklyMeasurement, read_pages

COUNTRIES = ("CA", "DE", "JP", "KE", "BR")
ENDPOINT = "https://api.ioda.inetintel.cc.gatech.edu/v2/signals/raw/country/CA,DE,JP,KE,BR"
FIRST = datetime(2023, 1, 2, tzinfo=timezone.utc)


def _median_twice(values):
    ordered = sorted(values)
    return ordered[(len(ordered)-1)//2] + ordered[len(ordered)//2]


def parse_weekly(data):
    """Return 156 measurements and latest UTC page receipt; never fetch data."""
    return parse_period(data, FIRST.date(), date(2025, 12, 29), label_prefix="visibility-raw")


def parse_period(data, start: date, end: date, *, label_prefix: str):
    """Parse complete Monday-to-Monday weeks with four weeks of warmup."""
    if (type(start) is not date or type(end) is not date or start.weekday() != 0 or end.weekday() != 0
            or start >= end or not isinstance(label_prefix, str) or not label_prefix
            or (end - start).days > 156 * 7):
        raise ValueError("invalid period")
    original = label_prefix == "visibility-raw" and (start, end) == (FIRST.date(), date(2025, 12, 29))
    first = datetime.combine(start, datetime.min.time(), tzinfo=timezone.utc)
    final = datetime.combine(end, datetime.min.time(), tzinfo=timezone.utc)
    chunks = []
    current = first - timedelta(weeks=4)
    while current < final:
        stop = min(current + timedelta(weeks=4), final)
        index = len(chunks) - 1 if original else len(chunks)
        chunks.append((f"{label_prefix}-{index:02}", current, stop))
        current = stop
    pages = read_pages(data, "ioda_bgp", byte_cap=200_000_000, page_cap=40)
    labels = {label for label, _, _ in chunks}
    if set(pages) != labels:
        raise ValueError("incomplete raw page roster")
    history = {country: deque(maxlen=168) for country in COUNTRIES}
    weeks = []
    for index, (label, chunk_start, chunk_end) in enumerate(chunks):
        page = pages[label]
        a, b = int(chunk_start.timestamp()), int(chunk_end.timestamp())
        chunk_weeks = (chunk_end - chunk_start).days // 7
        points = 2016 * chunk_weeks
        if (page.endpoint != ENDPOINT or page.receipt_utc < chunk_end
                or any(type(page.params.get(k)) is not int for k in ("from", "until", "maxPoints"))
                or page.params != {"from": a, "until": b, "datasource": "bgp", "maxPoints": points}):
            raise ValueError("invalid page scope")
        groups = page.data.get("data")
        if not isinstance(groups, list) or any(not isinstance(g, list) for g in groups):
            raise ValueError("invalid series groups")
        series = [s for group in groups for s in group]
        if len(series) != 5 or any(not isinstance(s, dict) for s in series):
            raise ValueError("invalid series roster")
        observed = {}
        for s in series:
            code = s.get("entityCode")
            if (code not in COUNTRIES or code in observed or s.get("entityType") != "country" or s.get("datasource") != "bgp"
                    or any(type(s.get(k)) is not int for k in ("from", "until", "step", "nativeStep"))
                    or (s["from"], s["until"], s["step"], s["nativeStep"]) != (a, b, 300, 300)
                    or not isinstance(s.get("values"), list) or len(s["values"]) != points):
                raise ValueError("invalid signal grid")
            observed[code] = s["values"]
        for week in range(chunk_weeks):
            valid = dict.fromkeys(COUNTRIES, 0)
            short = dict.fromkeys(COUNTRIES, 0)
            for hour in range(168):
                offset = (week*168 + hour)*12
                for code in COUNTRIES:
                    samples = observed[code][offset:offset+12]
                    current = _median_twice(samples) if all(type(x) is int and x >= 0 for x in samples) else None
                    prior = [x for x in history[code] if x is not None]
                    if len(history[code]) == 168 and len(prior) >= 152 and current is not None:
                        baseline = _median_twice(prior)
                        if baseline > 0:
                            valid[code] += 1
                            short[code] += current * 20 <= baseline * 9
                    history[code].append(current)
            if index > 0:
                count = sum(valid.values())
                complete = count >= 756 and all(valid[c] >= 135 for c in COUNTRIES)
                day = (chunk_start + timedelta(weeks=week)).date()
                diagnostic = tuple((f"{c}_{kind}_hours", values[c]) for c in COUNTRIES for kind, values in (("eligible", valid), ("shortfall", short)))
                weeks.append(WeeklyMeasurement(day, Fraction(sum(short.values()), count) if complete else None,
                                               840, count, None if complete else "insufficient_coverage",
                                               day, day + timedelta(days=7), diagnostic))
    return tuple(weeks), max(p.receipt_utc for p in pages.values())


def valid_schema(data):
    try:
        parse_weekly(data)
        return True
    except (ValueError, TypeError, KeyError, OverflowError):
        return False
