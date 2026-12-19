"""Reconstruct the qualified five-country BGP visibility weekly measure."""
from collections import deque
from datetime import datetime, timedelta, timezone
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
    pages = read_pages(data, "ioda_bgp", byte_cap=200_000_000, page_cap=40)
    labels = {f"visibility-raw-{i:02}" for i in range(-1, 39)}
    if set(pages) != labels:
        raise ValueError("incomplete raw page roster")
    history = {country: deque(maxlen=168) for country in COUNTRIES}
    weeks = []
    for index in range(-1, 39):
        page = pages[f"visibility-raw-{index:02}"]
        start = FIRST + timedelta(weeks=4*index)
        end = start + timedelta(weeks=4)
        a, b = int(start.timestamp()), int(end.timestamp())
        if (page.endpoint != ENDPOINT or page.receipt_utc < end
                or any(type(page.params.get(k)) is not int for k in ("from", "until", "maxPoints"))
                or page.params != {"from": a, "until": b, "datasource": "bgp", "maxPoints": 8064}):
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
                    or not isinstance(s.get("values"), list) or len(s["values"]) != 8064):
                raise ValueError("invalid signal grid")
            observed[code] = s["values"]
        for week in range(4):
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
            if index >= 0:
                count = sum(valid.values())
                complete = count >= 756 and all(valid[c] >= 135 for c in COUNTRIES)
                day = (start + timedelta(weeks=week)).date()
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
