"""Run me when: gatherers, public inputs, or the weekly dashboard change.

Build a portable page from aggregate-only files. Never read a private archive here.
"""
import argparse
from datetime import date, datetime, timedelta
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'dashboard-src'
OUTPUT = ROOT / 'dashboards/index.html'
AREAS = ('FIN', 'CYB', 'LOG', 'HAZ', 'GEO', 'ENE')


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
    first = date(2027, 2, 22) if trial else date(2026, 10, 19)
    if not isinstance(rows, list) or len(rows) > 8 or (not trial and len(rows) != 8):
        raise ValueError('unexpected window length')
    for i, row in enumerate(rows):
        week = first + timedelta(weeks=i)
        if set(row) != {'week', 'areas'} or row['week'] != str(week) or set(row['areas']) != set(AREAS):
            raise ValueError('unexpected week, key, or area')
        for key, cell in row['areas'].items():
            excluded = week == date(2026, 10, 26) and key == 'LOG'
            if not trial and (cell is None) != excluded:
                raise ValueError('historical gap changed')
            if cell is None:
                continue
            fields = {'value', 'rank', 'band', 'at'} | (set() if trial else {'rolling'})
            if set(cell) != fields:
                raise ValueError('unexpected publication field')
            for name in fields - {'at', 'band'}:
                n = cell[name]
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


def render(source=SOURCE, version=None, trial=None):
    def load(name):
        return json.loads((source / (name + '.json')).read_text(encoding='utf-8'))

    data, meta = load('weeks'), load('sources')
    if trial is None:
        trial = load('trial')
    validate(data)
    validate(trial, True)
    areas = meta['areas']
    if set(areas) != set(AREAS) or set(meta) != {'areas', 'notice'}:
        raise ValueError('metadata scope')
    for key, info in areas.items():
        if len(info) != 6 or not info[4].startswith('https://') or any(
                c in str(info[:5]) for c in '<>"'):
            raise ValueError('invalid source')
        info.insert(5, data[-1]['areas'][key]['at'][:19].replace('T', ' '))
    weeks = []
    streak = dict.fromkeys(AREAS, 0)
    previous = {}
    for row in data:
        d = date.fromisoformat(row['week'])
        cells, high = {}, []
        for key, obs in row['areas'].items():
            if not obs:
                cells[key] = None
                streak[key] = 0
                continue
            old = previous.get(key)
            if obs['band'] == 'high':
                high.append(key)
                streak[key] += 1
            else:
                streak[key] = 0
            cells[key] = dict(x=obs['value'], p=obs['rank'], rolling=obs['rolling'],
                              high=obs['band'] == 'high', watch=obs['band'] != 'other',
                              run=streak[key], delta=round(obs['value'] - old['value'], 2) if old else None)
        previous = row['areas']
        ranks = {k: v['p'] for k, v in cells.items() if v}
        weeks.append(dict(d=str(d), end=str(d + timedelta(days=6)), cells=cells, high=high,
                          n=len(ranks), peak=[k for k, p in ranks.items() if p == max(ranks.values())]))
    payload = json.dumps([weeks, areas, meta['notice'], trial], ensure_ascii=False,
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
