"""Run me when: gatherers, public inputs, or the weekly dashboard change.

Build a portable page from aggregate-only files. Never read a private archive here.
"""
import argparse
from datetime import date, datetime, timedelta
import hashlib
import json
import math
from xml.etree import ElementTree as ET
from pathlib import Path

if __package__:
    from . import dashboard_monitor as monitor, dashboard_slices as slices, dashboard_reference as reference, dashboard_daily as daily
else:
    import dashboard_monitor as monitor
    import dashboard_slices as slices
    import dashboard_reference as reference
    import dashboard_daily as daily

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


INTERIM = tuple(date(2026,12,14) + timedelta(weeks=i) for i in range(10))
# Each grant pins a reviewed public projection. No route is currently authorized.
INTERIM_GRANTS = {}


def interim_editions(entries):
    if not isinstance(entries, list):
        raise ValueError('expected Interim list')
    last = date.min
    selected = {}
    for item in entries:
        week = date.fromisoformat(item['week'])
        if (set(item) != {'week', 'releases'} or week not in INTERIM or week <= last
                or str(week) != item['week'] or not isinstance(item['releases'], list) or not item['releases']):
            raise ValueError('invalid Interim week')
        last = week
        cutoff = str(week+timedelta(days=11)) + 'T18:00:00Z'
        prior = cutoff
        for release in item['releases']:
            review = release['reviewed']
            if (set(release) != {'areas','reviewed','provenance'} or review <= prior
                    or datetime.strptime(review,'%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%dT%H:%M:%SZ') != review):
                raise ValueError('invalid Interim review')
            prior = review
            row = dict(week=item['week'], areas=release['areas'])
            validate([row], interim=True)
            keys = {k for k,x in row['areas'].items() if x}
            if not keys or set(release['provenance']) != keys:
                raise ValueError('missing projection')
            for k in keys:
                obs = row['areas'][k]
                evidence = release['provenance'][k]
                if (not str(week+timedelta(days=7)) <= obs['at'] <= review
                        or set(evidence) != {'snapshot','reference','timing','eligible'}
                        or evidence['eligible'] is not True or evidence['reference'] != 'T7/1:2023-25'
                        or evidence['timing'] != ('By cutoff' if obs['at'] <= cutoff else 'Reconstructed')
                        or not isinstance(evidence['snapshot'],str)
                        or len(evidence['snapshot']) != 64
                        or any(c not in '0123456789abcdef' for c in evidence['snapshot'])
                        or INTERIM_GRANTS.get((item['week'], k, review)) != slices.digest([obs,evidence])):
                    raise ValueError('unapproved Interim projection')
        selected[item['week']] = dict(row, cutoff=cutoff, reviewed=review,
            releases=item['releases'], correction=len(item['releases'])>1)
    return selected


def validate(rows, trial=False, interim=False):
    if not isinstance(rows, list) or (trial and len(rows) > 8):
        raise ValueError('unexpected window length')
    released = {date(2026, 10, 19) + timedelta(weeks=i) for i in range(8)}
    previous = date(2025, 1, 1)
    for i, row in enumerate(rows):
        week = date.fromisoformat(row['week'])
        if trial:
            if week != date(2027, 2, 22) + timedelta(weeks=i):
                raise ValueError('unexpected trial date')
        elif week.weekday() or not previous < week < date(2027, 2, 22) or (week in INTERIM) != interim:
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
            fields = {'value', 'rank', 'band', 'at'} | (set() if trial or interim else {'rolling'})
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
    if not trial and not interim and released:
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


def validate_definitions(definitions):
    context = {'waiting', 'anchored', 'capacity', 'icu', 'covid', 'flu', 'rsv',
               *monitor.TRACKER, 'Kp', 'reporting'}
    if set(definitions) != set(PUBLIC_AREAS) | context:
        raise ValueError('definition roster')
    for key, item in definitions.items():
        role = 'vote' if key in PUBLIC_AREAS else 'quality' if key == 'reporting' else 'context'
        tail = ('neither' if key in ('capacity', *monitor.TRACKER) else 'lower' if key == 'reporting'
                else 'either' if key == 'ENE' else 'upper')
        if (set(item) != {'unit', 'window', 'meaning', 'limit', 'example', 'tail', 'role', 'reference'}
                or not all(map(safe_text, item.values())) or item['role'] != role or item['tail'] != tail):
            raise ValueError('invalid interpretation')


def weekly_summary(weeks, w, point, previous_point):
    cells = w['cells']
    ranks = []
    movement = {}
    w['frequency'] = {}
    for key, c in cells.items():
        prior = [t['cells'][key] for t in weeks[-12:]]
        observed = [x for x in [*prior, c] if x]
        w['frequency'][key] = [sum(x['high'] for x in observed), len(observed)]
        if not c:
            continue
        ranks.append(c['p'])
        run = []
        for old in reversed(prior):
            if not old:
                break
            run.append(old)
        c['changes'] = [round(c['p'] - run[n-1]['p'], 2) if len(run) >= n else None for n in (1, 4)]
        if c['changes'][0] is not None and c['changes'][0] > 0:
            movement[key] = c['changes'][0]
        c['watchRun'] = len(run) >= 2 and all(x['high'] or x['watch'] for x in [c, *run[:2]])
        c['new'] = c['high'] and len(run) >= 4 and not any(x['high'] for x in run[:4])
        c['persistent'] = c['high'] and len(run) >= 5 and sum(x['high'] for x in run[:5]) >= 3
        c['frequency'] = w['frequency'][key]
        r = c['rolling']
        c['spread'] = None if r is None else round(r - c['p'], 2)
        c['sensitive'] = r is not None and (abs(c['spread']) >= 15 or
            (r >= 90, 85 <= r < 90) != (c['high'], c['watch']))
        c['near'] = 87.5 <= c['p'] <= 92.5
    h = len(w['high'])
    m = 7 - len(ranks)
    total = sum(max(0, p - 50)**2 for p in ranks)
    coverage = point[1] if point else None
    old = previous_point[1] if previous_point else None
    notes = []
    if coverage is None:
        notes.append('Hospital report pending or unavailable')
    elif coverage < 80:
        notes.append('Hospital reporting below 80% · vote withheld')
    elif coverage < 83:
        notes.append('Hospital reporting close to 80%')
    if old is not None and coverage is not None and round(old - coverage, 2) > 5:
        notes.append('Reporting fell more than five points')
    for i in range(7):
        day = date.fromisoformat(w['d']) + timedelta(days=i)
        if (day.month, day.day) in {(1, 1), (7, 4), (12, 25)} or (
                day.month == 11 and day.weekday() == 3 and 22 <= day.day <= 28):
            notes.append('US holiday week · timing alone cannot establish cause')
    w.update(watch=[k for k, c in cells.items() if c and c['watch']], bounds=[h, h+m],
             review='Review' if h >= 3 else 'Uncertain' if h+m >= 3 else 'Below threshold',
             tail=[round(2 * math.sqrt((total + fill*m)/7), 2) for fill in (0, 2500)],
             top=[round(sum(sorted(ranks + [fill]*m)[-3:])/3, 2) for fill in (0, 100)],
             risers=[k for k, v in movement.items() if v == max(movement.values())],
             reporting=coverage, notes=notes)


def timeline(history, trial, comparison, through, inpatient=None, interim=None):
    """One record per Monday. No edition differs from a reviewed gap."""
    by_date = {row['week']: row['areas'] for row in history + trial}
    interim = interim or {}
    by_date.update({k:v['areas'] for k,v in interim.items()})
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
            if point and point[0] is not None and (point[1] or 0) >= 80:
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
        w = dict(d=key, end=str(d + timedelta(days=6)), cells=cells, high=high,
                          kind=kind, comparison=comparison.get(key), n=len(ranks),
                          peak=[k for k, p in ranks.items() if p == max(ranks.values())])
        if key in interim:
            w.update(kind='Interim', **{k:v for k,v in interim[key].items() if k not in ('week','areas')})
        if row is not None:
            weekly_summary(weeks, w, point, (inpatient or {}).get(str(d - timedelta(days=7))))
        weeks.append(w)
    return weeks


def pair_windows(weeks):
    """Store eligible calendar pairs once. Filters may select anchors, never shift time."""
    for i, week in enumerate(weeks):
        if not week['n']:
            continue
        windows = {}
        for lag in (-1, 0, 1, 2):
            j = i + lag
            if not 0 <= j < len(weeks):
                continue
            # Both series must survive an intervening week.
            middle = weeks[min(i,j)+1:max(i,j)]
            valid = [k for k in PUBLIC_AREAS if all(t['cells'][k] for t in middle)]
            if weeks[j]['n'] and valid:
                windows[str(lag)] = [j, valid]
        week['windows'] = windows


def local_gaps(point):
    """Only compare ranks in one validated BTS panel."""
    return [round(p - point[1], 2) if abs(round(p - point[1], 2)) >= 25 else None
            for p in point[2:]]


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


URL = 'https://dullroar.github.io/mad-index/'
OUTPUTS = ('index.html', 'latest.json', 'feed.xml')
MAX_BYTES = 500_000
GUIDE = ('High means the reading ranks at least 90 against its own history. Three highs prompt a review. '
         'Check the measure and your exposure before judging the impact.')
CHECKLIST = ('Check common causes, threshold proximity, persistence, regions and independent official reports. '
             'Prepare a leadership message. Record owner role and decision time UTC privately.')


def brief(week, prior, meta, catalog, snapshot):
    sources = {s['area']: s for s in catalog if s['status'] == 'Weekly'}
    doc = {k: week[k] for k in ('d', 'end', 'kind', 'n', 'high', 'watch', 'bounds', 'review',
                                'tail', 'top', 'notes', 'reporting', 'risers', 'frequency')}
    doc.update(schema='mad-weekly/1', method='T7/1', reference='2023–25', guidance=GUIDE,
               limits='Experimental. Gaps widen bounds. Later snapshots can revise scores. No loss forecast.',
               checklist=CHECKLIST, notice=meta['notice'], hospital_snapshot=snapshot,
               cutoff=week.get('cutoff'), areas={})
    if week['kind'] == 'Interim':
        doc.update(reviewed=week['reviewed'], correction=week['correction'],
                   releases=week['releases'])
    if week['kind'] == 'Friday edition':
        doc['cutoff'] = str(date.fromisoformat(week['d']) + timedelta(days=11)) + 'T18:00:00Z'
    # Snapshot dates have day precision. Midnight is a sort key, never a receipt.
    stamps = [snapshot + 'T00:00:00Z']
    if 'reviewed' in doc:
        stamps.append(doc['reviewed'])
    if doc['cutoff']:
        stamps.append(doc['cutoff'])
    for key in PUBLIC_AREAS:
        c = week['cells'][key]
        before = prior['cells'][key] if prior else None
        state = ('Missing' if not c else 'Prior unavailable' if not before else
                 'First crossing' if c['high'] and not before['high'] else 'Continuing' if c['high'] else 'Below High')
        if doc.get('correction') and c:
            state = 'Correction'
        if c and c['at']:
            stamps.append(c['at'])
        doc['areas'][key] = dict(reading=c, status=state, definition=meta['definitions'][key],
            credit=meta['areas'][key][2], source=meta['areas'][key][4], license=sources[key]['license'])
    doc['gaps'] = [k for k,v in doc['areas'].items() if not v['reading']]
    doc['updated'] = max(stamps)
    doc['revision'] = hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()
    return doc


def atom(briefs, pulse):
    root = ET.Element('feed', xmlns='http://www.w3.org/2005/Atom')
    ET.SubElement(root, 'id').text = URL
    ET.SubElement(root, 'title').text = 'MAD weekly review'
    ET.SubElement(root, 'updated').text = max([b['updated'] for b in briefs]+[r['reviewed'] for r in pulse['items']])
    ET.SubElement(ET.SubElement(root, 'author'), 'name').text = 'MAD Index'
    ET.SubElement(root, 'link', rel='self', href=URL+'feed.xml')
    for doc in reversed(briefs):
        item = ET.SubElement(root, 'entry')
        url = URL+'#brief/'+doc['d']+'/CYB'
        ET.SubElement(item, 'id').text = url
        ET.SubElement(item, 'link', href=url)
        ET.SubElement(item, 'title').text = f"{doc['kind']} · {doc['d']} · {doc['review']}"
        ET.SubElement(item, 'updated').text = doc['updated']
        ET.SubElement(item, 'content', type='text').text = json.dumps(doc, ensure_ascii=False, separators=(',', ':'))
    for row in reversed(pulse['items']):
        item = ET.SubElement(root, 'entry')
        url = URL+'#daily'
        ET.SubElement(item, 'id').text = '/'.join([url,row['series'],row['through'],row['method'],row['initial']])
        ET.SubElement(item, 'link', href=url)
        ET.SubElement(item, 'title').text = f"Provisional · {row['series']} · {row['through']} · {row['state']}"
        ET.SubElement(item, 'updated').text = row['reviewed']
        ET.SubElement(item, 'content', type='text').text = json.dumps(row,ensure_ascii=False)
    return ET.tostring(root, encoding='utf-8', xml_declaration=True) + b'\n'


def render(*args, **kwargs):
    return build(*args, **kwargs)['index.html']


def build(source=SOURCE, version=None, trial=None, feeds=None, interim=None, daily_rows=None, revisions=None):
    def load(name):
        return json.loads((source / (name + '.json')).read_text(encoding='utf-8'))

    if load('daily') != []:
        raise ValueError('main daily history must remain empty')
    items = daily.project([] if daily_rows is None else daily_rows)
    pulse = dict(schema='mad-pulse/1', provisional=True, items=items, revisions=revisions,
                 periods=daily.periods(items))
    data, meta = load('weeks'), load('sources')
    if trial is None:
        trial = load('trial')
    validate(data)
    validate(trial, True)
    areas = meta['areas']
    if set(areas) != set(PUBLIC_AREAS) or set(meta) != {'areas', 'notice', 'through', 'definitions'}:
        raise ValueError('metadata scope')
    for key, info in areas.items():
        if len(info) != 6 or not info[4].startswith('https://') or any(
                c in str(info[:5]) for c in '<>"'):
            raise ValueError('invalid source')
    validate_definitions(meta['definitions'])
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
    summaries = load('reference-summary')
    if summaries != reference.APPROVED:
        raise ValueError('unapproved reference summary')
    context = load('slices')
    slices.validate(context, {s['id']: s for s in catalog}, feeds['hospital'])
    shipping = monitor.combine(load('shipping'), feeds['shipping']['series'])
    validate_shipping(shipping, date.fromisoformat(feeds['shipping']['asof']) - timedelta(days=1))
    dates = {name: feed['asof'] for name, feed in feeds.items()}
    latest = date.fromisoformat(max(dates.values()))
    through = max(through, latest - timedelta(days=latest.weekday() + 1))
    health = dict(hospital=feeds['hospital']['series'], tracker=feeds['tracker']['series'])
    inpatient = health['hospital']['inpatient']
    areas['HLT'][5] = inpatient['reference']
    reviewed = interim_editions(load('interim') if interim is None else interim)
    weeks = timeline(data, trial, comparison, through, inpatient['points'], reviewed)
    pair_windows(weeks)
    for w in weeks:
        for key in ('waiting', 'anchored'):
            point = shipping[key]['points'].get(w['d'])
            if point:
                w.setdefault('local', {})[key] = local_gaps(point)
    briefs = []
    for i, w in enumerate(weeks):
        if w['kind'] != 'No edition':
            doc = brief(w, weeks[i-1] if i else None, meta, catalog, dates['hospital'])
            briefs.append(doc)
            # Share definitions and cells in HTML. Keep each standalone feed item complete.
            w['brief'] = {k:v for k,v in doc.items() if k not in ('areas', 'notice', 'releases')}
            w['status'] = {k:a['status'] for k,a in doc['areas'].items()}
    payload = json.dumps([weeks, areas, meta['notice'], trial, catalog, shipping, health, dates, meta['definitions'], context, summaries, pulse], ensure_ascii=False,
                         separators=(',', ':')).replace('<', r'\u003c')
    page = (source / 'index.html.in').read_text(encoding='utf-8')
    if page.count('__DATA__') != 1 or page.count('__VERSION__') != 1:
        raise ValueError('template mismatch')
    html = page.replace('__VERSION__', version or collector_id()).replace('__DATA__', payload).encode()
    latest_doc = dict(schema='mad-brief/2',weekly=briefs[-1],daily=pulse)
    outputs = {'index.html': html, 'latest.json': (json.dumps(latest_doc, ensure_ascii=False, indent=2)+'\n').encode(),
               'feed.xml': atom(briefs,pulse)}
    if any(not 0 < len(v) < MAX_BYTES for v in outputs.values()):
        raise ValueError('dashboard output size')
    return outputs


def publish_files(outputs, folder, check):
    if folder.is_symlink() or set(outputs) != set(OUTPUTS):
        raise ValueError('unexpected output scope')
    if not check:
        folder.mkdir(parents=True, exist_ok=True)
    if set(p.name for p in folder.iterdir()) - set(outputs):
        raise ValueError('unexpected public files')
    for name, data in outputs.items():
        target = folder / name
        if target.is_symlink() or not 0 < len(data) < MAX_BYTES:
            raise ValueError('unsafe dashboard output')
        if check and (not target.is_file() or target.read_bytes() != data):
            raise ValueError('stale dashboard output: '+name)
    if not check:
        for name, data in outputs.items():
            (folder / name).write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--website', type=Path, help='root of the website checkout')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    outputs = build()
    publish_files(outputs, OUTPUT.parent, args.check)
    expected = outputs['index.html']
    targets = []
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
