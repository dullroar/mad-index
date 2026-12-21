"""Run me when: gatherers, public inputs, or the weekly dashboard change.

Build a portable page from aggregate-only files. Never read a private archive here.
"""
import argparse
from datetime import date, datetime, timedelta
import hashlib
import json
import math
from pathlib import Path

if __package__:
    from . import dashboard_monitor as monitor
else:
    import dashboard_monitor as monitor

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'dashboard-src'
OUTPUT = ROOT / 'dashboards/index.html'
# The original six inputs and sealed trial keep their own schema.
AREAS = ('FIN', 'CYB', 'LOG', 'HAZ', 'GEO', 'ENE')
PUBLIC_AREAS = (*AREAS, 'HLT')


def collector_id(root=ROOT):
    """Include new source adapters as well as existing acquisition code."""
    h = hashlib.sha256()
    for folder in ('src', 'scripts', 'sources', 'methodology', 'ops'):
        for path in sorted((root / folder).rglob('*')):
            if path.suffix not in {'.py', '.sh', '.ps1', '.json', '.toml', '.csv', '.yaml', '.yml', '.md'}:
                continue
            if path.name == 'AGENTS.md' or '__pycache__' in path.parts:
                continue
            h.update(path.relative_to(root).as_posix().encode() + b'\0')
            h.update(hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).digest())
    return h.hexdigest()[:16]


def validate(rows, trial=False):
    if not isinstance(rows, list) or (trial and len(rows) > 8):
        raise ValueError('unexpected window length')
    released = {date(2026, 10, 19) + timedelta(weeks=i) for i in range(8)}
    previous = date(2025, 1, 1)
    for i, row in enumerate(rows):
        week = date.fromisoformat(row['week'])
        if trial:
            if week != date(2027, 2, 22) + timedelta(weeks=i):
                raise ValueError('unexpected trial date')
        elif week.weekday() or not previous < week < date(2027, 2, 22):
            raise ValueError('unexpected historical date')
        previous = week
        if set(row) != {'week', 'areas'} or row['week'] != str(week) or set(row['areas']) != set(AREAS):
            raise ValueError('unexpected week, key, or area')
        for key, cell in row['areas'].items():
            excluded = week == date(2026, 10, 26) and key == 'LOG'
            if week in released and (cell is None) != excluded:
                raise ValueError('historical gap changed')
            if cell is None:
                continue
            fields = {'value', 'rank', 'band', 'at'} | (set() if trial else {'rolling'})
            if set(cell) != fields:
                raise ValueError('unexpected publication field')
            for name in fields - {'at', 'band'}:
                n = cell[name]
                if name == 'rolling' and n is None and week.year == 2025:
                    continue
                if type(n) not in (float, int) or not math.isfinite(n) or round(n, 2) != n:
                    raise ValueError('invalid public precision')
                if name != 'value' and not 0 <= n <= 100:
                    raise ValueError('invalid rank')
            if key in ('CYB', 'HAZ') and (cell['value'] < 0 or cell['value'] % 1):
                raise ValueError('invalid event count')
            low, high = {'high': (90, 100), 'watch': (85, 90), 'other': (0, 85)}[cell['band']]
            if not low <= cell['rank'] <= high:
                raise ValueError('inconsistent band')
            t = datetime.strptime(cell['at'], '%Y-%m-%dT%H:%M:%SZ')
            if t.strftime('%Y-%m-%dT%H:%M:%SZ') != cell['at']:
                raise ValueError('noncanonical time')
            if trial and not datetime.combine(week + timedelta(days=7), datetime.min.time()) <= t <= datetime.combine(
                    week + timedelta(days=11), datetime.min.time()).replace(hour=18):
                raise ValueError('out-of-window receipt')
        released.discard(week)
    if not trial and released:
        raise ValueError('missing previously published week')


def safe_text(value):
    return isinstance(value, str) and value.strip() == value and value and all(
        c.isprintable() and c not in '<>"' for c in value)


def validate_catalog(entries):
    fields = {'id', 'area', 'status', 'shipping', 'publisher', 'measure', 'cadence', 'review', 'url',
              'jurisdiction', 'region', 'license', 'evidence', 'reviewed', 'upstream', 'use'}
    seen = set()
    weekly = {}
    for item in entries:
        if set(item) != fields or type(item['shipping']) is not bool:
            raise ValueError('unexpected catalog field')
        for key in fields - {'shipping'}:
            text = item[key]
            if not safe_text(text):
                raise ValueError('invalid catalog text')
        if (str(date.fromisoformat(item['reviewed'])) != item['reviewed']
                or (item['license'] == 'Unknown') != (item['evidence'] == 'Unknown')
                or item['evidence'] != 'Unknown' and not item['evidence'].startswith('https://')
                or item['id'] in seen or not item['url'].startswith('https://')
                or item['area'] not in (*AREAS, 'HLT', 'NET', 'context')
                or item['status'] not in ('Weekly', 'Historical', 'Candidate', 'On hold',
                                          'Evidence only', 'Link only')):
            raise ValueError('invalid catalog source')
        seen.add(item['id'])
        if item['status'] == 'Weekly':
            weekly[item['id']] = item['area']
    if weekly != {'ofr_fsi': 'FIN', 'cisa_kev': 'CYB', 'stb_rail': 'LOG',
                  'fema_disasters': 'HAZ', 'gpr': 'GEO', 'eia_diesel': 'ENE', 'cdc_hrd': 'HLT'}:
        raise ValueError('weekly roster changed')


def timeline(history, trial, comparison, through, inpatient=None):
    """One record per Monday. No edition differs from a reviewed gap."""
    by_date = {row['week']: row['areas'] for row in history + trial}
    first = date(2025, 1, 6)
    if through.weekday() != 6 or through < date.fromisoformat(history[-1]['week']) + timedelta(days=6):
        raise ValueError('calendar must cover all historical weeks through Sunday')
    end = max(through - timedelta(days=6), date.fromisoformat(max(by_date)))
    weeks = []
    streak = dict.fromkeys(PUBLIC_AREAS, 0)
    previous = {}
    for offset in range(0, (end - first).days + 1, 7):
        d = first + timedelta(days=offset)
        key = str(d)
        row = by_date.get(key)
        if row is not None:
            # Join by week, never by latest release. No invented Friday receipt.
            point = (inpatient or {}).get(key)
            health = None
            if point and point[0] is not None:
                rank, _, deviation, band = point
                health = dict(value=deviation, rank=rank, band=band, at=None)
            row = dict(row, HLT=health)
        kind = 'No edition' if row is None else 'Friday edition' if key >= '2027-02-22' else 'Historical'
        if row is not None and d.year == 2025:
            kind = 'Reference period'
        cells, high = {}, []
        for area, obs in (row or dict.fromkeys(PUBLIC_AREAS)).items():
            if not obs:
                cells[area] = None
                streak[area] = 0
                continue
            old = previous.get(area)
            if obs['band'] == 'high':
                high.append(area)
                streak[area] += 1
            else:
                streak[area] = 0
            cells[area] = dict(x=obs['value'], p=obs['rank'], rolling=obs.get('rolling'),
                               at=obs['at'], high=obs['band'] == 'high', watch=obs['band'] == 'watch',
                               run=streak[area], delta=round(obs['value'] - old['value'], 2) if old else None)
        previous = row or {}
        ranks = {k: v['p'] for k, v in cells.items() if v}
        weeks.append(dict(d=key, end=str(d + timedelta(days=6)), cells=cells, high=high,
                          kind=kind, comparison=comparison.get(key), n=len(ranks),
                          peak=[k for k, p in ranks.items() if p == max(ranks.values())]))
    return weeks


def validate_shipping(data, through):
    widths = {'waiting': 4, 'anchored': 4, 'capacity': 1}
    if set(data) != widths.keys():
        raise ValueError('unexpected shipping measures')
    for key, series in data.items():
        if (set(series) != {'reference', 'points'} or type(series['reference']) is not int
                or not 105 <= series['reference'] <= 156 or not series['points']):
            raise ValueError('invalid shipping reference')
        for week, row in series['points'].items():
            monday = date.fromisoformat(week)
            if (str(monday) != week or monday.weekday() or monday < date(2025, 1, 6)
                    or monday + timedelta(days=6) > through or not isinstance(row, list)
                    or len(row) != widths[key] + 1):
                raise ValueError('invalid shipping week or panel')
            day = date.fromisoformat(row[0])
            if str(day) != row[0] or not 0 <= (day - monday).days < 7:
                raise ValueError('invalid BTS date')
            if any(type(x) not in (int, float) or not 0 <= x <= 100 or round(x, 2) != x for x in row[1:]):
                raise ValueError('invalid shipping percentile')


def render(source=SOURCE, version=None, trial=None, feeds=None):
    def load(name):
        return json.loads((source / (name + '.json')).read_text(encoding='utf-8'))

    data, meta = load('weeks'), load('sources')
    if trial is None:
        trial = load('trial')
    validate(data)
    validate(trial, True)
    areas = meta['areas']
    if set(areas) != set(PUBLIC_AREAS) or set(meta) != {'areas', 'notice', 'through'}:
        raise ValueError('metadata scope')
    for key, info in areas.items():
        if len(info) != 6 or not info[4].startswith('https://') or any(
                c in str(info[:5]) for c in '<>"'):
            raise ValueError('invalid source')
    catalog = load('catalog')
    validate_catalog(catalog)
    comparison = load('comparison')
    expected = [str(date(2026, 1, 5) + timedelta(weeks=i)) for i in range(49)]
    if list(comparison) != expected:
        raise ValueError('unexpected comparison dates')
    for row in comparison.values():
        if set(row) != {'CYB', 'GEO', 'Kp'}:
            raise ValueError('unexpected comparison roster')
        for obs in row.values():
            if (set(obs) != {'rank', 'value', 'band'} or obs['band'] not in ('high', 'watch', 'other')
                    or any(type(obs[f]) not in (int, float) or not math.isfinite(obs[f])
                           for f in ('rank', 'value')) or not 0 <= obs['rank'] <= 100):
                raise ValueError('invalid comparison reading')
    through = date.fromisoformat(meta['through'])
    if feeds is None:
        feeds = load('monitor')
    monitor.validate(feeds)
    shipping = monitor.combine(load('shipping'), feeds['shipping']['series'])
    validate_shipping(shipping, date.fromisoformat(feeds['shipping']['asof']) - timedelta(days=1))
    dates = {name: feed['asof'] for name, feed in feeds.items()}
    latest = date.fromisoformat(max(dates.values()))
    through = max(through, latest - timedelta(days=latest.weekday() + 1))
    health = dict(hospital=feeds['hospital']['series'], tracker=feeds['tracker']['series'])
    inpatient = health['hospital']['inpatient']
    areas['HLT'][5] = inpatient['reference']
    weeks = timeline(data, trial, comparison, through, inpatient['points'])
    payload = json.dumps([weeks, areas, meta['notice'], trial, catalog, shipping, health, dates], ensure_ascii=False,
                         separators=(',', ':')).replace('<', r'\u003c')
    page = (source / 'index.html.in').read_text(encoding='utf-8')
    if page.count('__DATA__') != 1 or page.count('__VERSION__') != 1:
        raise ValueError('template mismatch')
    return page.replace('__VERSION__', version or collector_id()).replace('__DATA__', payload).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--website', type=Path, help='root of the website checkout')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    expected = render()
    targets = [OUTPUT]
    if args.website:
        site = args.website / 'site'
        if not (site / 'index.md').is_file():
            parser.error('expected website checkout with site/index.md')
        targets.append(site / 'dashboards/index.html')
    for target in targets:
        if target.is_symlink() or target.parent.is_symlink():
            raise ValueError('refusing symlink')
        if args.check:
            if not target.exists() or target.read_bytes() != expected:
                parser.error('stale dashboard, run python scripts/dashboard.py')
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(expected)
    print('Dashboard SHA-256', hashlib.sha256(expected).hexdigest())


if __name__ == '__main__':
    main()
