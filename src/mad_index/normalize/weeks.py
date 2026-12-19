"""ISO week boundaries and edition cutoff; no implicit clock."""
from datetime import date, datetime, time, timedelta, timezone


def bounds(start, evaluated_at):
    if type(start) is not date or start.weekday() != 0:
        raise ValueError("Monday date required")
    if not isinstance(evaluated_at, datetime) or evaluated_at.utcoffset() is None:
        raise ValueError("aware evaluation time required")
    end = start + timedelta(days=7)
    if evaluated_at.astimezone(timezone.utc) < datetime.combine(end, time.min, timezone.utc):
        raise ValueError("week is incomplete")
    cutoff = datetime.combine(end + timedelta(days=4), time(18), timezone.utc)
    return end, cutoff
