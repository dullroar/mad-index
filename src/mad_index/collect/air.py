"""Aggregate the BTS reporting-carrier monthly ZIP without extracting it."""
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from io import TextIOWrapper
from zipfile import ZipFile


def weekly(stream, year, month):
    rows = csv.reader(stream)
    header = next(rows)
    fields = ("FlightDate", "Flights", "Cancelled", "Diverted", "ArrDel15")
    if any(header.count(field) != 1 for field in fields):
        raise ValueError("missing or repeated flight columns")
    columns = [header.index(field) for field in fields]
    daily = defaultdict(Counter)
    for row in rows:
        day, flights, cancelled, diverted, delayed = (row[i] for i in columns)
        day = date.fromisoformat(day)
        if (day.year, day.month) != (year, month) or Decimal(flights) != 1:
            raise ValueError("unexpected flight scope")
        flags = Decimal(cancelled), Decimal(diverted)
        if any(n not in (0, 1) for n in flags) or sum(flags) > 1:
            raise ValueError("invalid flight disposition")
        count = daily[day]
        count["scheduled"] += 1
        if flags[0]:
            count["cancelled"] += 1
        elif flags[1]:
            count["diverted"] += 1
        elif delayed == "":
            count["unknown"] += 1
        elif Decimal(delayed) in (0, 1):
            count["arrivals"] += 1
            count["delayed"] += int(Decimal(delayed))
        else:
            raise ValueError("invalid delay flag")
    weeks = {}
    first = date(year, month, 1)
    start = first - timedelta(days=first.weekday())
    while start.month == month or start < first:
        days = [start + timedelta(days=i) for i in range(7)]
        observed = [daily[d] for d in days if d in daily]
        counts = sum(observed, Counter())
        weeks[start.isoformat()] = dict(days=len(observed), **{k: counts[k] for k in
            ("scheduled", "cancelled", "diverted", "arrivals", "delayed", "unknown")})
        start += timedelta(days=7)
    return weeks


def october(path):
    with ZipFile(path) as archive:
        csvs = [f for f in archive.infolist() if f.filename.endswith(".csv")]
        if len(csvs) != 1 or csvs[0].file_size > 600_000_000 or not csvs[0].filename.endswith("_2026_10.csv"):
            raise ValueError("unexpected BTS archive")
        with archive.open(csvs[0]) as raw:
            return weekly(TextIOWrapper(raw, encoding="utf-8-sig", newline=""), 2026, 10)
