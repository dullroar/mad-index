"""Run me when: testing unscored weekly context from approved snapshots."""

from collections import Counter
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
import hashlib
import io
import json
import re

if __package__:
    from . import dashboard_monitor as monitor, provisional_gpr as gpr
else:
    import dashboard_monitor as monitor
    import provisional_gpr as gpr

# A review pins the exact derived record as well as its input vintage.
APPROVED = {}
SOURCES = {'rsv': 'cdc_hrd', 'kev': 'cisa_kev', 'ofr': 'ofr_fsi', 'gpr': 'gpr'}


def rsv(rows, week):
    values = {}
    for row in rows:
        end = datetime.strptime(row['weekendingdate'], '%Y-%m-%dT00:00:00.000').date()
        day = monitor.monday(end)
        if row['jurisdiction'] != 'USA' or day in values:
            raise ValueError('duplicate or regional report')
        if date(2024, 5, 1) <= end < date(2024, 11, 7):
            continue
        coverage = row.get('totalconfrsvnewadmperchosprep')
        level = row.get('totalconfrsvnewadmper100k')
        coverage = None if coverage is None else float(coverage)
        value = None if level is None else Decimal(str(level))
        if ((coverage is not None and not 0 <= coverage <= 100)
                or value is not None and (not value.is_finite() or value < 0)):
            raise ValueError('invalid RSV')
        values[day] = (coverage, value if (coverage or 0) >= 80 else None)
    coverage, current = values.get(week, (None, None))
    old = values.get(week - timedelta(weeks=1), (None, None))[1]
    return dict(reporting=coverage, change=None if None in (current, old) else float(round(current-old, 2)))


def additions(raw, week, *, complete):
    from src.mad_index.collect.kev import parse_catalog
    catalog = parse_catalog(raw)
    stop = week + timedelta(weeks=1)
    if complete is not True or catalog.released_at.date() < stop:
        raise ValueError('unverified coverage')
    vendors, days = Counter(), Counter()
    known = 0
    for item in catalog.entries:
        day = date.fromisoformat(item['dateAdded'])
        if week <= day < stop:
            flag = item['knownRansomwareCampaignUse']
            vendor = item['vendorProject']
            if flag not in ('Known', 'Unknown') or not re.fullmatch(r"[A-Za-z0-9 ._()+-]{1,64}", vendor):
                raise ValueError('invalid KEV context')
            vendors[vendor] += 1
            days[str(day)] += 1
            known += flag == 'Known'
    n = sum(days.values())
    return dict(total=n, known=known, unknown=n-known, share=round(known/n, 4) if n else None,
                leaders=sorted(vendors, key=lambda v: (-vendors[v], v.casefold(), v))[:2],
                bulk=sorted(d for d, count in days.items() if count >= 5))


def contributions(raw, week, calendar, asof, total, unit='fsi-index'):
    from src.mad_index.collect import ofr
    obs = ofr.parse(raw, unit=unit)
    result = ofr.weekly(dict(observations=obs, first_seen_at=asof, retrieval_id=1), calendar, week)
    if not result['eligible'] or round(float(result['mean']), 2) != total:
        raise ValueError('incomplete or inconsistent FSI')
    sessions = result['expected']
    rows = [row for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
            if date.fromisoformat(row['Date']) in sessions]
    groups = {}
    for name, fields in [('categories', ofr.HEADER[2:7]), ('regions', ofr.HEADER[7:])]:
        for row in rows:
            if abs(sum(Decimal(row[k]) for k in fields) - Decimal(row['OFR FSI'])) > Decimal('0.00001'):
                raise ValueError('unreconciled decomposition')
        groups[name] = {k: float(round(sum(Decimal(row[k]) for row in rows)/len(rows), 2)) for k in fields}
    return groups


def split(rows, week):
    days = gpr.parse_rows(iter(rows))
    expected = {week + timedelta(days=i) for i in range(7)}
    if any(days.get(d) is None for d in expected):
        raise ValueError('incomplete GPR')
    result = {}
    for field in ('GPRD_ACT', 'GPRD_THREAT'):
        series = gpr.parse_rows(iter([rows[0], *[(r[0], r[1], r[gpr.HEADERS.index(field)], *r[3:])
                                                for r in rows[1:]]]))
        if any(series.get(d) is None for d in expected):
            raise ValueError('missing split')
        result[field] = round(float(sum(series[d] for d in expected)/7), 2)
    return result


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, allow_nan=False).encode()).hexdigest()


def validate(rows, catalog, hospital):
    if not isinstance(rows, list):
        raise ValueError('expected context list')
    seen = set()
    for row in rows:
        series = row['series']
        key = (row['week'], series)
        week = date.fromisoformat(row['week'])
        source = catalog[SOURCES[series]]
        if (set(row) != {'week', 'series', 'snapshot', 'values', 'credit', 'license'}
                or week.weekday() or str(week) != row['week'] or key in seen
                or row['credit'] != source['publisher'] or row['license'] != source['license']
                or not re.fullmatch('[0-9a-f]{64}', row['snapshot'])
                or series == 'rsv' and row['snapshot'] != hospital['sha256']
                or APPROVED.get((*key, row['snapshot'])) != digest(row)):
            raise ValueError('unapproved context or vintage')
        seen.add(key)
