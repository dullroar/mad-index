"""Parse OFR snapshots and evaluate weeks against a versioned session calendar.

All inputs are supplied by the caller. This module performs no I/O. Dates are
US market observation dates assigned to UTC weeks, not publication times.
"""

import csv
import hashlib
import io
import re
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction

HEADER = ("Date", "OFR FSI", "Credit", "Equity valuation", "Safe assets",
          "Funding", "Volatility", "United States", "Other advanced economies", "Emerging markets")
UNIT = "fsi-index"


def _date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("invalid date")
    return date.fromisoformat(value)


def _instant(value):
    if not isinstance(value, str):
        raise ValueError("missing timestamp")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise ValueError("timestamp must be aware")
    return result.astimezone(timezone.utc)


def parse(data, *, unit=UNIT):
    """Return ordered date-to-Decimal mapping after validating all ten fields."""
    if unit != UNIT or not isinstance(data, bytes):
        raise ValueError("invalid source or unit")
    try:
        rows = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        if tuple(next(rows)) != HEADER:
            raise ValueError("invalid header")
        result = {}
        previous = None
        for row in rows:
            if len(row) != len(HEADER):
                raise ValueError("invalid row")
            day = _date(row[0])
            if previous is not None and day <= previous:
                raise ValueError("duplicate or unordered date")
            values = [Decimal(value) for value in row[1:]]
            if not all(value.is_finite() for value in values):
                raise ValueError("nonfinite value")
            result[day] = values[0]
            previous = day
        if not result:
            raise ValueError("empty series")
        return result
    except (UnicodeError, csv.Error, StopIteration, InvalidOperation) as exc:
        raise ValueError("invalid OFR CSV") from exc


def valid_schema(data):
    """Boolean validator for Store.record."""
    try:
        parse(data)
        return True
    except (ValueError, TypeError):
        return False


def linked_snapshot(data, retrieval):
    """Validate Store record and bytes; return provenance and parsed observations."""
    if (retrieval.get("source_id") != "ofr_fsi" or retrieval.get("status") != "ok"
            or type(retrieval.get("retrieval_id")) is not int or retrieval["retrieval_id"] <= 0
            or not isinstance(data, bytes) or hashlib.sha256(data).hexdigest() != retrieval.get("sha256")
            or retrieval.get("length") != len(data)):
        raise ValueError("invalid retrieval")
    first_seen = _instant(retrieval.get("first_seen_at"))
    release = _instant(retrieval["source_release_at"]) if retrieval.get("source_release_at") else None
    if release and release > first_seen:
        raise ValueError("release after retrieval")
    observations = parse(data)
    if any(day > first_seen.date() or (release and day > release.date()) for day in observations):
        raise ValueError("observation after snapshot availability")
    return {"retrieval_id": retrieval["retrieval_id"], "sha256": retrieval["sha256"],
            "first_seen_at": first_seen, "source_release_at": release,
            "unit": UNIT, "observations": observations}


def compare_revisions(old, new):
    """Return additions, removals and changed values; never mutate either snapshot."""
    a, b = old["observations"], new["observations"]
    return {"added": sorted(b.keys() - a.keys()), "removed": sorted(a.keys() - b.keys()),
            "changed": sorted(day for day in a.keys() & b.keys() if a[day] != b[day])}


def weekly(snapshot, calendar, week_start, *, cutoff=None, vintage="retrospective"):
    """Return a complete exact mean or NA, plus missing and excluded dates.

    Calendar uses the frozen method's id, inclusive start, exclusive end and
    full_closures. A retrospective result is never represented as as-of.
    """
    if not isinstance(week_start, date) or isinstance(week_start, datetime) or week_start.weekday() != 0:
        raise ValueError("week must start Monday")
    if (not isinstance(calendar, dict) or not calendar.get("id")
            or calendar.get("weekends") != "closed" or calendar.get("early_close") != "session"
            or not isinstance(calendar.get("full_closures"), list)):
        raise ValueError("invalid calendar")
    start, end = _date(calendar.get("start")), _date(calendar.get("end_exclusive"))
    closures = [_date(value) for value in calendar.get("full_closures", [])]
    if start >= end or len(set(closures)) != len(closures) or any(d < start or d >= end or d.weekday() >= 5 for d in closures):
        raise ValueError("invalid calendar")
    week_end = week_start + timedelta(days=7)
    if week_start < start or week_end > end:
        raise ValueError("week outside calendar")
    if vintage not in ("as-of", "retrospective"):
        raise ValueError("invalid vintage")
    expected = [week_start + timedelta(days=i) for i in range(7)
                if (week_start + timedelta(days=i)).weekday() < 5
                and (week_start + timedelta(days=i)) not in closures]
    base = {"mean": None, "missing": [], "excluded": {}, "expected": expected,
            "calendar_id": calendar["id"], "retrieval_id": snapshot["retrieval_id"], "vintage": vintage}
    if vintage == "as-of":
        if not isinstance(cutoff, datetime) or cutoff.utcoffset() is None:
            raise ValueError("cutoff required")
        if snapshot["first_seen_at"] > cutoff.astimezone(timezone.utc):
            return dict(base, eligible=False, reason="not_available_at_cutoff")
    if snapshot["first_seen_at"] < datetime.combine(week_end, datetime.min.time(), tzinfo=timezone.utc):
        return dict(base, eligible=False, reason="week_not_complete")
    days = [week_start + timedelta(days=i) for i in range(7)]
    values = snapshot["observations"]
    missing = [d for d in expected if d not in values]
    excluded = {d: values[d] for d in days if d not in expected and d in values}
    reason = "no_sessions" if not expected else "missing_sessions" if missing else None
    mean = sum((Fraction(values[d]) for d in expected), Fraction()) / len(expected) if reason is None else None
    return {"eligible": reason is None, "reason": reason, "mean": mean, "missing": missing,
            "excluded": excluded, "expected": expected, "calendar_id": calendar["id"],
            "retrieval_id": snapshot["retrieval_id"], "vintage": vintage}
