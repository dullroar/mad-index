"""Run me when: I reproduce shipping percentiles from the reviewed local BTS CSV.

Read the published aggregate export offline. Never emit source observations.
"""
import argparse
import csv
from datetime import date, timedelta
from hashlib import sha256
import io
import json
from pathlib import Path
import re

DIGEST = '9828ea32cb08308a46d0ea5a1aba63817e3021876adac3d820b619dacce4896b'
TARGET = Path(__file__).resolve().parents[1] / 'dashboard-src/shipping.json'
REFERENCE = date(2023, 1, 2)
STOP = date(2025, 12, 29)
START = date(2025, 1, 6)
LAST = date(2026, 12, 14)
WEEK = timedelta(days=7)
MEASURES = {
    'waiting': ('Number of Containerships Awaiting Berths at all U.S. Ports',
                ('All U.S. Container Ports', 'LA-LB', 'Savannah', 'All Other Ports')),
    'anchored': ('Number of Containerships Anchored off U.S. Ports', ('East', 'Gulf', 'West')),
    'capacity': ('Capacity of Containerships Calling at U.S. Ports (in TEUs)', ('',)),
}


def observations(rows, indicator, groups, last=LAST):
    """Require one complete, same-date snapshot per Monday week."""
    daily = {}
    for row in rows:
        if row['INDICATOR'] != indicator:
            continue
        day = date.fromisoformat('-'.join(row['ID'].split('_')[1:4]))
        if not REFERENCE <= day < last + WEEK:
            continue
        month = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[day.month - 1]
        unit = 'TEUs' if groups == ('',) else 'Number of vessels'
        label = row['MEASURE1']
        if (row['DATE'] != f'{day.year} {month} {day.day:02} 12:00:00 AM'
                or row['UNITS'] != unit or row['MEASURE2'] or label not in groups
                or not re.fullmatch(r'[0-9]{1,3}(?:,[0-9]{3})*', row['VALUE1'])):
            raise ValueError('unexpected BTS observation')
        panel = daily.setdefault(day, {})
        if label in panel:
            raise ValueError('duplicate BTS observation')
        panel[label] = int(row['VALUE1'].replace(',', ''))
    weeks = {}
    for day, panel in daily.items():
        monday = day - timedelta(days=day.weekday())
        if monday in weeks or set(panel) != set(groups):
            weeks[monday] = None
            continue
        values = [panel[g] for g in groups]
        if groups == MEASURES['waiting'][1] and values[0] != sum(values[1:]):
            raise ValueError('BTS queue totals disagree')
        if groups == MEASURES['anchored'][1]:
            values.insert(0, sum(values))
        weeks[monday] = (day, values)
    return {week: sample for week, sample in weeks.items() if sample is not None}


def exact_percentile(value, reference):
    if len(reference) < 104 or len(set(reference)) < 2:
        raise ValueError('insufficient reference')
    return 50 * sum((x < value) + (x <= value) for x in reference) / len(reference)


def percentile(value, reference):
    return round(exact_percentile(value, reference), 2)


def project(rows, last=LAST):
    result = {}
    for name, (indicator, groups) in MEASURES.items():
        series = observations(rows, indicator, groups, last)
        base = {week: values for week, (_, values) in series.items() if REFERENCE <= week < STOP}
        points = {}
        for week, (day, values) in sorted(series.items()):
            if week >= START:
                ranks = [percentile(x, [v[i] for d, v in base.items() if d != week])
                         for i, x in enumerate(values)]
                points[str(week)] = [str(day), *ranks]
        result[name] = dict(reference=len(base), points=points)
    return result


def build(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('BTS release changed. Review the source before updating the pin.')
    data = project(list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))))
    return (json.dumps(data, indent=2) + '\n').encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    output = build(args.csv.read_bytes())
    if args.check:
        if output != TARGET.read_bytes():
            parser.error('shipping percentiles differ')
    else:
        TARGET.write_bytes(output)
