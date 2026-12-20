"""Run me when: I qualify archived GFZ nowcast Kp from local WDC files.

This offline parser does not establish what was available at a past cutoff.
"""
import argparse
from datetime import date, timedelta
import json
from pathlib import Path
import re

REFERENCE = (date(2023, 1, 2), date(2025, 12, 29))
HOLDOUT = (date(2026, 1, 5), date(2026, 12, 14))
VALID = {n for n in range(91) if n % 10 in (0, 3, 7)}


def parse_wdc(data: bytes, year: int, *, mode="archive", start=None, end=None, as_of=None):
    """Return UTC dates mapped to eight exact WDC codes or missing values.

    Archive files require ten comment headers. Live WDC accepts zero or more
    leading comment headers and requires explicit inclusive/exclusive bounds.
    """
    if not isinstance(data, bytes) or type(year) is not int or not 2000 <= year <= 2099:
        raise ValueError("invalid WDC input")
    if mode not in ("archive", "live"):
        raise ValueError("invalid WDC mode")
    if mode == "live" and (type(start) is not date or type(end) is not date or start >= end or type(as_of) is not date):
        raise ValueError("live period bounds and receipt date required")
    try:
        lines = data.decode("ascii").splitlines()
    except UnicodeError as exc:
        raise ValueError("invalid WDC encoding") from exc
    if mode == "archive":
        if len(lines) < 10 or any(not line.startswith("#") for line in lines[:10]):
            raise ValueError("invalid WDC headers")
        lines = lines[10:]
    else:
        while lines and lines[0].startswith("#"):
            lines.pop(0)
        if not lines:
            raise ValueError("empty live file")
    days = {}
    previous = None
    for line in lines:
        if len(line) < 28 or line.startswith("#"):
            raise ValueError("invalid WDC record")
        try:
            parts = [line[i:i+2] for i in (0, 2, 4)]
            if any(not re.fullmatch(r" ?[0-9]{1,2}", p) for p in parts):
                raise ValueError("invalid WDC date")
            yy, month, day = map(int, parts)
            if yy != year % 100:
                raise ValueError("year mismatch")
            current = date(year, month, day)
            if mode == "live" and not start <= current < end:
                raise ValueError("live date outside period")
            if mode == "live" and current == as_of:
                if previous is not None and current <= previous:
                    raise ValueError("duplicate or unordered receipt day")
                previous = current
                continue
            if len(line) < 62 or mode == "live" and current > as_of:
                raise ValueError("invalid incomplete or future day")
            values = []
            for i in range(12, 28, 2):
                field = line[i:i+2]
                if not re.fullmatch(r"(?: ?[0-9]{1,2}|-1)", field):
                    raise ValueError("invalid Kp code")
                value = int(field)
                if value != -1 and value not in VALID:
                    raise ValueError("invalid Kp code")
                values.append(None if value == -1 else value)
        except (TypeError, ValueError) as exc:
            raise ValueError("invalid WDC record") from exc
        if previous is not None and current <= previous:
            raise ValueError("duplicate or unordered WDC date")
        days[current] = tuple(values)
        previous = current
    if not days and not (mode == "live" and previous == as_of):
        raise ValueError("empty WDC file")
    return days


def merge_days(archive, live):
    """Merge two checked maps, reject conflicting dates, retain origins."""
    merged = dict(archive)
    provenance = {day: ("archive",) for day in archive}
    for day, values in live.items():
        if day in merged:
            if merged[day] != values:
                raise ValueError("conflicting archive and live values")
            provenance[day] = ("archive", "live")
        else:
            merged[day] = values
            provenance[day] = ("live",)
    return merged, provenance


def weekly(days, start: date, end: date):
    """Return Monday-week hours, valid-slot counts and missing dates."""
    if (type(start) is not date or type(end) is not date or start.weekday() != 0
            or end.weekday() != 0 or start >= end):
        raise ValueError("invalid week range")
    result = []
    week = start
    while week < end:
        slots = []
        missing_dates = []
        for index in range(7):
            day = week + timedelta(days=index)
            values = days.get(day, (None,) * 8)
            if not isinstance(values, tuple) or len(values) != 8 or any(v is not None and (type(v) is not int or v not in VALID) for v in values):
                raise ValueError("invalid daily slots")
            if any(v is None for v in values):
                missing_dates.append(day.isoformat())
            slots.extend(values)
        valid = sum(v is not None for v in slots)
        result.append({"week_start": week.isoformat(), "value": 3 * sum(v >= 70 for v in slots) if valid == 56 else None,
                       "expected_count": 56, "valid_count": valid,
                       "reason": None if valid == 56 else "missing_slots", "missing_dates": missing_dates})
        week += timedelta(days=7)
    return tuple(result)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--period", choices=("reference", "holdout"), required=True)
    parser.add_argument("--year-file", action="append", default=[], metavar="YEAR=PATH")
    parser.add_argument("--live-file", action="append", default=[], metavar="YEAR,START,END,RECEIPT_DATE=PATH")
    args = parser.parse_args(argv)
    try:
        days = {}
        seen_years = set()
        if not args.year_file and not args.live_file:
            raise ValueError("at least one file required")
        for item in args.year_file:
            raw_year, path = item.split("=", 1)
            if not re.fullmatch(r"20[0-9]{2}", raw_year) or not path:
                raise ValueError("expected YEAR=PATH")
            year = int(raw_year)
            if year in seen_years:
                raise ValueError("duplicate year")
            seen_years.add(year)
            days.update(parse_wdc(Path(path).read_bytes(), year))
        live = {}
        for item in args.live_file:
            scope, path = item.split("=", 1)
            raw_year, a, b, received = scope.split(",")
            if not re.fullmatch(r"20[0-9]{2}", raw_year) or not path:
                raise ValueError("expected YEAR,START,END,RECEIPT_DATE=PATH")
            current = parse_wdc(Path(path).read_bytes(), int(raw_year), mode="live", start=date.fromisoformat(a), end=date.fromisoformat(b), as_of=date.fromisoformat(received))
            for day, values in current.items():
                if day in live and live[day] != values:
                    raise ValueError("conflicting live values")
                live[day] = values
        days, provenance = merge_days(days, live)
        start, end = REFERENCE if args.period == "reference" else HOLDOUT
        print(json.dumps({"period": args.period, "vintage": "nowcast_retrospective_not_cutoff_evidence", "provenance": {d.isoformat(): v for d, v in sorted(provenance.items())}, "weeks": weekly(days, start, end)}, sort_keys=True))
        return 0
    except (OSError, ValueError) as exc:
        parser.exit(2, f"invalid input: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
