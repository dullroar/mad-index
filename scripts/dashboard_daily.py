"""Run me when: validating provisional observations and their revision history.

Daily routes require a separate reviewed contract. No network or trial access.
"""

from datetime import date, datetime, timedelta
from hashlib import sha256
import math
from time import monotonic
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler
import re

MIRROR = 'https://raw.githubusercontent.com/cisagov/kev-data/develop/'
ROUTES = {
    'cisa-kev': dict(
        terms=MIRROR + 'LICENSE',
        terms_hash='8dfcf2d0cba33bede386eb470daf2ac08caf6540fc2516baab10dd546f90938a',
        endpoint=MIRROR + 'known_exploited_vulnerabilities.json',
        hosts={'raw.githubusercontent.com'},
        area='CYB', url='https://github.com/cisagov/kev-data',
        credit='CISA Known Exploited Vulnerabilities Catalog', license='CC0 1.0',
        method='catalog-date-added-v1', window='day', unit='catalog additions',
        meaning='MAD counts distinct entries by the day CISA lists them.',
        limit='A later catalog can change earlier counts. This does not measure attacks or losses.',
        mechanism='Check whether affected products are in use before deciding on a response.',
        footprint='CISA catalog, no location filter', tail='neither',
        count=True, ranked=False, rule='none',
    )
}
DAY = timedelta(days=1)
FIELDS = {
    'series',
    'through',
    'issued',
    'seen',
    'checked',
    'reviewed',
    'initial',
    'state',
    'value',
    'rank',
    'ties',
    'weeks',
    'license',
    'credit',
    'method',
    'window',
    'expected',
    'expires',
}
STATES = ('complete', 'partial', 'late', 'failed', 'retracted', 'missing', 'no release')


def instant(text):
    if not isinstance(text, str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', text):
        raise ValueError('expected UTC timestamp')
    return datetime.fromisoformat(text)


def slot(now):
    """Return the latest scheduled UTC slot, independent of actual job start."""
    now = instant(now)
    first = now.replace(hour=13, minute=30, second=0)
    last = first.replace(hour=22)
    return last if now >= last else first if now >= first else last - DAY


def percentile(value, history, expected):
    """A caller supplies one calendar and one window type, with coverage attested."""
    if set(history) != set(expected) or any(
        type(x) not in (int, float) or not math.isfinite(x) for x in history.values()
    ):
        raise ValueError('incomplete history')
    if any(not date(2023, 1, 2) <= d < date(2025, 12, 29) for d in history):
        raise ValueError('outside reference')
    weeks = len({d - timedelta(days=d.weekday()) for d in history})
    pool = list(history.values())
    if weeks < 104 or len(set(pool)) < 2:
        return None, None, weeks
    ties = pool.count(value)
    return round(100 * (sum(x < value for x in pool) + ties / 2) / len(pool), 4), ties, weeks


def validate(row):
    if not isinstance(row, dict) or set(row) != FIELDS or row['series'] not in ROUTES:
        raise ValueError('unapproved daily route or fields')
    spec = ROUTES[row['series']]
    if (
        not re.fullmatch('[a-zA-Z0-9_-]{1,64}', row['series'])
        or not spec['url'].startswith('https://')
        or any(
            not isinstance(spec[k], str) or not spec[k].isprintable() or any(c in spec[k] for c in '<>"')
            for k in (
                'area',
                'url',
                'meaning',
                'limit',
                'mechanism',
                'unit',
                'footprint',
                'tail',
                'window',
                'rule',
                'credit',
                'license',
                'method',
            )
        )
    ):
        raise ValueError('unsafe daily definition')
    if any(not spec[k] or row[k] != spec[k] for k in ('license', 'credit', 'method', 'window')):
        raise ValueError('wrong scope or attribution')
    if not all(spec[k] for k in ('meaning', 'mechanism', 'footprint', 'url', 'unit', 'limit', 'tail')):
        raise ValueError('incomplete daily definition')
    day = date.fromisoformat(row['through'])
    first, seen, check, review, expected, expiry = (
        instant(row[k]) for k in ('initial', 'seen', 'checked', 'reviewed', 'expected', 'expires')
    )
    if (
        str(day) != row['through']
        or not day <= first.date()
        or not first <= seen <= check <= review
        or expected.date() < day
        or expiry <= expected
        or row['issued'] is not None
        and instant(row['issued']) > seen
    ):
        raise ValueError('daily chronology')
    state, value, rank = row['state'], row['value'], row['rank']
    if row['series'] == 'cisa-kev':
        end = instant(str(day + DAY) + 'T00:00:00Z')
        if (state != 'complete' or type(value) is not int or row['weeks'] != 0
                or not row['issued'] or instant(row['issued']) < end
                or expected != end.replace(hour=22, minute=30) or expiry != end + 3 * DAY):
            raise ValueError('ineligible catalog window')
    if state not in STATES or type(row['weeks']) is not int or not 0 <= row['weeks'] <= 156:
        raise ValueError('daily coverage')
    if state in ('complete', 'partial'):
        if (
            type(value) not in (int, float)
            or not math.isfinite(value)
            or abs(value) > 1e9
            or (state == 'partial' and value == 0)
            or spec['count']
            and (value < 0 or value % 1)
            or state == 'complete'
            and spec['window'] in ('day', 'seven days', 'week')
            and day >= seen.date()
        ):
            raise ValueError('ineligible daily value')
    elif value is not None:
        raise ValueError('value in unavailable window')
    if rank is None:
        if row['ties'] is not None:
            raise ValueError('ties without rank')
    elif (
        state != 'complete'
        or not spec['ranked']
        or row['weeks'] < 104
        or type(rank) not in (int, float)
        or not 0 <= rank <= 100
        or type(row['ties']) is not int
        or not 0 <= row['ties'] <= 1092
    ):
        raise ValueError('ineligible daily rank')
    return day


def key(row):
    return row['series'], row['through']


def retention_start(rows, today):
    # Keep 30 complete UTC days until a partial observation opens today's slot.
    return today - (29 if any(r['through'] == str(today) for r in rows) else 30) * DAY


def roll(history, additions, now):
    today = instant(now).date()
    first = retention_start([*history, *additions], today)
    result = [row for row in history if first <= date.fromisoformat(row['through'])]
    for row in additions:
        if not first <= validate(row) <= today or instant(row['reviewed']) > instant(now):
            raise ValueError('outside retention')
        previous = next((r for r in reversed(result) if key(row) == key(r)), None)
        if previous and all(previous[k] == row[k] for k in FIELDS - {'checked', 'seen', 'reviewed'}):
            continue
        result.append(row)
    project(result)
    return result


def project(rows):
    if not isinstance(rows, list):
        raise ValueError('expected daily history')
    latest, revisions = {}, {}
    newest = None
    for row in rows:
        day = validate(row)
        newest = max(newest or day, day, instant(row['checked']).date() - DAY)
        old = latest.get(key(row))
        if old:
            if (
                row['initial'] != old['initial']
                or row['reviewed'] <= old['reviewed']
                or row['seen'] < old['seen']
                or row['checked'] < old['checked']
                or row == old
            ):
                raise ValueError('invalid revision')
            revisions[key(row)].append(old)
        elif row['initial'] != row['seen']:
            raise ValueError('missing original')
        else:
            revisions[key(row)] = []
        latest[key(row)] = row

    items, crossings = [], set()
    for (series, through), row in sorted(latest.items(), key=lambda item: item[0][::-1]):
        d = date.fromisoformat(through)
        if newest - d >= 30 * DAY:
            raise ValueError('daily history exceeds retention')
        spec = ROUTES[series]

        def prior(offset, series=series, d=d):
            old = latest.get((series, str(d - offset * DAY)))
            return old if old and old['state'] == 'complete' else None

        old = prior(1)
        complete = row['state'] == 'complete'
        changes = [
            round(row['value'] - prior(n)['value'], 4) if complete and prior(n) else None for n in (1, 7)
        ]
        alert = None
        if complete:
            if spec['rule'] == 'crossing' and spec['tail'] == 'upper' and (row['rank'] or 0) >= 95:
                if not old or old['rank'] is None:
                    alert = 'Onset unknown'
                elif old['rank'] < 95:
                    alert = 'Repeat crossing' if series in crossings else 'Crossing'
                    crossings.add(series)
            elif spec['rule'] == 'pager' and row['value'] > 0:
                alert = 'Orange or Red product'
            elif spec['rule'] == 'kp' and row['value'] >= 7:
                alert = 'Completed Kp interval at least 7'
        past = revisions[key(row)]
        if past and alert and alert != 'Onset unknown':
            alert = 'Correction · ' + alert
        changed = bool(
            past
            and row['rank'] is not None
            and past[-1]['rank'] is not None
            and (abs(row['rank'] - past[-1]['rank']) >= 2 or (row['rank'] >= 95) != (past[-1]['rank'] >= 95))
        )
        items.append(
            dict(
                row,
                changes=changes,
                alert=alert,
                revisions=past,
                significant=changed,
                definition={
                    k: spec[k]
                    for k in (
                        'area',
                        'url',
                        'meaning',
                        'limit',
                        'mechanism',
                        'unit',
                        'footprint',
                        'tail',
                        'window',
                        'rule',
                    )
                },
            )
        )
    return items


def calendar(items, week, today):
    """Never infer weekly completion from a daily count."""
    monday = week - timedelta(days=week.weekday())
    areas = dict.fromkeys(('FIN', 'CYB', 'LOG', 'HAZ', 'GEO', 'ENE', 'HLT'))
    for row in items:
        spec = row['definition']
        if (
            spec['window'] == 'week'
            and ROUTES[row['series']].get('weekly')
            and row['through'] == str(monday + 6 * DAY)
            and row['state'] == 'complete'
        ):
            if row['rank'] is not None and today > monday + 6 * DAY:
                if areas[spec['area']] is not None:
                    raise ValueError('duplicate weekly input')
                areas[spec['area']] = row['rank'] >= 90
    return areas


def periods(items):
    """Keep conditional bounds separate from the official weekly roster."""
    if not items:
        return {}
    checked = max(instant(row['checked']).date() for row in items)
    mondays = set()
    for row in items:
        day = date.fromisoformat(row['through'])
        mondays.add(day - day.weekday() * DAY)
    result = {}
    for monday in sorted(mondays):
        areas = calendar(items, monday, checked)
        missing = list(areas.values()).count(None)
        high = list(areas.values()).count(True)
        result[str(monday)] = dict(
            areas=areas, complete=7 - missing, bounds=None if missing == 7 else [high, high + missing]
        )
    return result


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise PermissionError('redirect refused')


class Reader:
    """One terms and one data request per reviewed source. No provider text in errors."""

    def __init__(self, urls, hosts, budget=32_000_000, seconds=25, open_url=None):
        self.urls = list(urls)
        self.hosts = hosts
        self.remaining = budget
        self.end = monotonic() + seconds
        self.open = open_url or build_opener(NoRedirect).open

    def __call__(self, url):
        parsed = urlsplit(url)
        remaining = self.end - monotonic()
        if (
            not self.urls
            or self.urls.pop(0) != url
            or parsed.scheme != 'https'
            or parsed.netloc not in self.hosts
            or parsed.username
            or parsed.fragment
            or remaining <= 0
            or self.remaining <= 0
        ):
            raise PermissionError('outside request budget')
        with self.open(url, timeout=remaining) as response:
            if response.url != url or response.status != 200:
                raise PermissionError('unexpected destination')
            raw = response.read(self.remaining + 1)
            length = response.headers.get('Content-Length')
            if (
                not raw
                or len(raw) > self.remaining
                or monotonic() > self.end
                or length is not None
                and int(length) != len(raw)
            ):
                raise ValueError('incomplete or oversize response')
            self.remaining -= len(raw)
            return raw


def acquire(series, read):
    if series not in ROUTES:
        raise PermissionError('withheld')
    spec = ROUTES[series]
    if sha256(read(spec['terms'])).hexdigest() != spec['terms_hash']:
        raise PermissionError('terms changed')
    return read(spec['endpoint'])


def catalog_days(raw, now, history):
    """Count dated additions in one complete CISA catalog. Never fill beyond release."""
    from collections import Counter
    from src.mad_index.collect.kev import parse_catalog

    catalog = parse_catalog(raw)
    stop = catalog.released_at.date()
    first = now.date() - 30 * DAY
    previous = {row['through']: row for row in history if row['series'] == 'cisa-kev'}
    if (catalog.released_at > now or stop <= first
            or any(instant(row['issued']) > catalog.released_at for row in previous.values())):
        raise ValueError('future, old or regressed catalog')
    counts = Counter(entry['dateAdded'] for entry in catalog.entries)
    stamp = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    issued = catalog.released_at.strftime('%Y-%m-%dT%H:%M:%SZ')
    spec = ROUTES['cisa-kev']
    rows = []
    for i in range((stop - first).days):
        day = first + i * DAY
        through = str(day)
        old = previous.get(through)
        # A new catalog issue alone does not revise a past measurement.
        if old and old['value'] == counts[through]:
            rows.append(old)
            continue
        rows.append(dict(
            series='cisa-kev', through=through, issued=issued, seen=stamp,
            initial=old['initial'] if old else stamp, checked=stamp, reviewed=stamp,
            expected=str(day + DAY) + 'T22:30:00Z',
            expires=str(day + 4 * DAY) + 'T00:00:00Z',
            state='complete', value=counts[through], rank=None, ties=None, weeks=0,
            **{k: spec[k] for k in ('license', 'credit', 'method', 'window')},
        ))
    return rows


def kev(raw, start, stop, complete):
    from src.mad_index.collect.kev import parse_catalog

    catalog = parse_catalog(raw)
    if complete is not True or catalog.released_at.date() < stop or (stop - start).days not in (1, 7):
        raise ValueError('incomplete catalog')
    return sum(start <= date.fromisoformat(e['dateAdded']) < stop for e in catalog.entries)


def curves(rows, sessions, kind):
    """Use comparable sessions. Never substitute nominal for real."""
    result = {}
    tenors = {'10y', '2y', '3m'} if kind == 'nominal' else {'10y', '5y'}
    for row in rows:
        day = row['day']
        if (
            set(row) != {'kind', 'unit', 'day', *tenors}
            or row['kind'] != kind
            or day in result
            or kind not in ('nominal', 'real')
            or row['unit'] != 'percent'
            or any(type(row[k]) not in (int, float) or not math.isfinite(row[k]) for k in tenors)
        ):
            raise ValueError('curve schema or coverage')
        result[day] = {k: round(row['10y'] - row[k], 4) for k in sorted(tenors - {'10y'})}
    if not sessions or set(result) != set(sessions):
        raise ValueError('missing session')
    return result


def earthquakes(events, start, stop, expected, telemetry):
    if (
        telemetry is not True
        or type(expected) is not int
        or len(events) != expected
        or instant(stop) <= instant(start)
    ):
        raise ValueError('coverage unknown')
    seen = set()
    count = 0
    for e in events:
        aliases = set(e['aliases'])
        if (
            set(e) != {'aliases', 'id', 'origin', 'magnitude', 'scale', 'cleared'}
            or e['cleared'] is not True
            or e['id'] not in aliases
            or aliases & seen
            or not e['scale']
            or type(e['magnitude']) not in (int, float)
            or not math.isfinite(e['magnitude'])
        ):
            raise ValueError('unresolved contributor, event or scale')
        seen.update(aliases)
        count += instant(start) <= instant(e['origin']) < instant(stop) and e['magnitude'] >= 6
    return count


def pager(products, events, cutoff):
    """Keep the last issue for each event and product. No product means unknown."""
    latest = {}
    for p in products:
        if (
            set(p) != {'event', 'product', 'issued', 'tier'}
            or p['event'] not in events
            or p['tier'] not in ('green', 'yellow', 'orange', 'red', 'retracted')
        ):
            raise ValueError('invalid product')
        if instant(p['issued']) > instant(cutoff):
            continue
        old = latest.get(p['event'])
        if old and (p['product'] != old['product'] or p['issued'] <= old['issued']):
            raise ValueError('ambiguous product revision')
        latest[p['event']] = p
    if set(latest) != set(events) or not latest:
        return None
    return sum(p['tier'] in ('orange', 'red') for p in latest.values())


def ciss(rows, key, sessions, available):
    """Return only the change in the reviewed daily series."""
    if len(rows) != len(sessions) or len(rows) < 2:
        raise ValueError('incomplete CISS')
    for row, day in zip(rows, sessions):
        if (
            set(row) != {'key', 'day', 'issued', 'frequency', 'value'}
            or row['frequency'] != 'daily'
            or row['key'] != key
            or row['day'] != day
            or instant(row['issued']) > instant(available)
            or type(row['value']) not in (int, float)
            or not math.isfinite(row['value'])
        ):
            raise ValueError('incomparable CISS')
    return round(rows[-1]['value'] - rows[-2]['value'], 6)
