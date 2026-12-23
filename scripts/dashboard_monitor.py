"""Run me when: updating or replaying the Health and Shipping dashboard analyses.

Keep downloads and receipts in the operator archive. Only publish derived series.
"""
import argparse
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import re
from statistics import median
from urllib.error import HTTPError
from urllib.request import urlopen

if __package__:
    from . import bts_shipping as bts
else:
    import bts_shipping as bts

HOSPITAL = {'inpatient': 'pctinptbedsocc', 'icu': 'pcticubedsocc',
            'covid': 'totalconfc19newadmper100k', 'flu': 'totalconfflunewadmper100k'}
TRACKER = ('measles', 'pertussis', 'meningococcus')
MIN_REPORTING = 80
CDC = ('https://data.cdc.gov/resource/ua7e-t2fy.json?%24select=weekendingdate,jurisdiction,'
       'pctinptbedsocc,pctinptbedsoccperchosprep,pcticubedsocc,pcticubedsoccperchosprep,'
       'totalconfc19newadmper100k,totalconfc19newadmperchosprep,totalconfflunewadmper100k,'
       'totalconfflunewadmperchosprep,totalconfrsvnewadmper100k,totalconfrsvnewadmperchosprep'
       '&jurisdiction=USA&%24order=weekendingdate&%24limit=1000')
USDT = 'https://raw.githubusercontent.com/USDiseaseTracker/USDT/main/'
FEEDS = {
    'hospital': ('https://data.cdc.gov/api/views/ua7e-t2fy', CDC),
    'tracker': (USDT + 'LICENSE', USDT + 'data/USDT_disease_data.csv'),
    'shipping': ('https://data.bts.gov/api/views/y5ut-ibwt',
                 'https://data.bts.gov/api/v3/views/y5ut-ibwt/export.csv?accessType=DOWNLOAD')
}


def monday(end):
    if end.weekday() != 5:
        raise ValueError('expected Saturday')
    return end - timedelta(days=5)


def hospital(raw, last):
    rows = json.loads(raw)
    if len(rows) >= 1000:
        raise ValueError('possible truncated CDC response')
    samples = {k: {} for k in HOSPITAL}
    for row in rows:
        end = datetime.strptime(row['weekendingdate'], '%Y-%m-%dT00:00:00.000').date()
        week = monday(end)
        if row['jurisdiction'] != 'USA' or week in samples['inpatient']:
            raise ValueError('expected unique national weeks')
        if not bts.REFERENCE <= week <= last or date(2024, 5, 1) <= end < date(2024, 11, 7):
            continue
        for key, field in HOSPITAL.items():
            reporting = field.removesuffix('per100k') + 'perchosprep'
            coverage = float(row[reporting]) if reporting in row else None
            value = float(row[field]) if field in row else None
            if ((coverage is not None and not 0 <= coverage <= 100)
                    or (value is not None and (not math.isfinite(value) or value < 0
                                               or field.startswith('pct') and value > 100))):
                raise ValueError('invalid CDC metric')
            samples[key][week] = (value if (coverage or 0) >= MIN_REPORTING else None, coverage)
    result = {}
    for key, series in samples.items():
        base = {w: v for w, (v, _) in series.items() if w < bts.STOP and v is not None}
        points = {}
        # A common origin preserves week-to-week changes in percentage points.
        if key == 'inpatient':
            center = median(Decimal(str(v)) for v in base.values())
        for week, (value, coverage) in sorted(series.items()):
            if week < bts.START:
                continue
            rank = None if value is None else bts.exact_percentile(value, [x for w, x in base.items() if w != week])
            point = [None if rank is None else round(rank, 2), coverage]
            if key == 'inpatient':
                delta = None if value is None else float(round(Decimal(str(value)) - center, 2))
                band = None if rank is None else 'high' if rank >= 90 else 'watch' if rank >= 85 else 'other'
                point.extend([delta, band])
            points[str(week)] = point
        result[key] = dict(reference=len(base), points=points)
    return result


def csv_rows(raw):
    return csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))


class UnexpectedTrackerSource(ValueError):
    """Identify a source change in Actions without logging the provider's value."""


def tracker(raw, last):
    groups = {key: {} for key in TRACKER}
    corrections = set()
    for r in csv_rows(raw):
        if r['time_unit'] in ('month', 'year'):
            continue
        key = r['disease_name']
        region = r['reporting_jurisdiction']
        end = date.fromisoformat(r['report_period_end'])
        week = monday(end)
        expected = 'confirmed' if key == 'measles' else 'confirmed and probable'
        source = r['data_source']
        if source == 'CDC_MEASLES':
            if key != 'measles' or r['date_type'] != 'cccd':
                raise UnexpectedTrackerSource('unexpected CDC measles definition')
        elif source not in ('USDT', 'NNDSS'):
            raise UnexpectedTrackerSource('unexpected tracker source')
        if (r['time_unit'] != 'week' or key not in groups or r['outcome'] != 'cases'
                or r['confirmation_status'] != expected
                or r['date_type'] not in ('cccd', 'jurisdiction date hierarchy')
                or date.fromisoformat(r['report_period_start']) != end - timedelta(days=6)
                or not re.fullmatch('[A-Z]{2}|NYC', region)):
            raise ValueError('unexpected tracker definition')
        uploaded = datetime.strptime(r['current_upload_timestamp'], '%Y%m%d-%H%M%S').date()
        if not bts.START <= week <= last or uploaded <= end:
            continue
        # Entries can overlap across age, geography and subtype. Never sum them.
        count = int(r['count'])
        positive = groups[key].setdefault(str(week), set())
        if count > 0:
            positive.add(region)
        elif count < 0:
            corrections.add((key, str(week)))
    return {key: {w: [len(codes) or None, (key, w) in corrections]
                  for w, codes in sorted(series.items())} for key, series in groups.items()}


def shipping(raw, last):
    # Keep the first reviewed release independently reproducible.
    current = bts.project(list(csv_rows(raw)), last)
    original = json.loads(bts.TARGET.read_bytes())
    updates = {}
    for key, series in current.items():
        old = original[key]
        if series['reference'] != old['reference'] or not old['points'].keys() <= series['points'].keys():
            raise ValueError('review BTS reference or missing history')
        updates[key] = {w: p for w, p in series['points'].items() if old['points'].get(w) != p}
    return updates


def combine(original, changes):
    if set(changes) != original.keys():
        raise ValueError('unexpected BTS series')
    return {k: dict(s, points={**s['points'], **changes[k]}) for k, s in original.items()}


def valid_percent(n):
    return type(n) in (float, int) and 0 <= n <= 100 and round(n, 2) == n


def validate(data):
    if set(data) != FEEDS.keys():
        raise ValueError('unexpected feeds')
    for name, feed in data.items():
        if (set(feed) != {'series', 'asof', 'sha256'} or not re.fullmatch('[0-9a-f]{64}', feed['sha256'])
                or str(date.fromisoformat(feed['asof'])) != feed['asof']):
            raise ValueError('invalid feed metadata')
        series = feed['series']
        if name == 'shipping':
            continue  # dashboard.validate_shipping checks the combined panels.
        if set(series) != set(HOSPITAL if name == 'hospital' else TRACKER):
            raise ValueError('unexpected health measures')
        for measure, item in series.items():
            if name == 'hospital':
                if (set(item) != {'reference', 'points'} or type(item['reference']) is not int
                        or not 105 <= item['reference'] <= 156):
                    raise ValueError('invalid hospital reference')
                item = item['points']
            if not item or not any(pair[0] is not None for pair in item.values()):
                raise ValueError('empty health measure')
            for key, pair in item.items():
                week = date.fromisoformat(key)
                if (str(week) != key or week.weekday() or week < bts.START
                        or week + bts.WEEK > date.fromisoformat(feed['asof'])
                        or not isinstance(pair, list) or len(pair) != (4 if measure == 'inpatient' else 2)):
                    raise ValueError('invalid health week')
                value, flag = pair[:2]
                if measure == 'inpatient':
                    delta, band = pair[2:]
                    if value is None:
                        if delta is not None or band is not None:
                            raise ValueError('missing inpatient rank')
                    elif (not valid_percent(value) or type(delta) not in (int, float)
                          or not -100 <= delta <= 100 or round(delta, 2) != delta
                          or band != ('high' if value >= 90 else 'watch' if value >= 85 else 'other')):
                        # With at most 156 half-tie observations no rank can round across 85 or 90.
                        raise ValueError('invalid inpatient score')
                if name == 'hospital':
                    if ((flag is not None and not valid_percent(flag)) or
                            (value is not None and (not valid_percent(value) or (flag or 0) < MIN_REPORTING))):
                        raise ValueError('invalid hospital publication')
                elif type(flag) is not bool or value is not None and (type(value) is not int or not 1 <= value <= 60):
                    raise ValueError('invalid tracker publication')


def project(name, raw, today):
    last = today - timedelta(days=today.weekday() + 7)
    return {'hospital': hospital, 'tracker': tracker, 'shipping': shipping}[name](raw, last)


def fetch(url):
    with urlopen(url, timeout=25) as response:
        raw = response.read(32_000_001)
    if not 0 < len(raw) <= 32_000_000:
        raise ValueError('unexpected source size')
    return raw


def collect(old, now, archive, read=fetch, *, authorized=(), failures=None):
    """Recalculate independently. Retain a failed feed and report failures to the operator."""
    result = dict(old)
    errors = []
    if archive is not None:
        archive.mkdir(parents=True, exist_ok=True)
    today = now.date()
    for name, (terms, url) in FEEDS.items():
        if archive is None and name not in authorized:
            continue
        stage = 'permission'
        try:
            license_info = read(terms)
            if name == 'tracker':
                if sha256(license_info).hexdigest() != 'a47f60379efa047547438c3735978b345f78152981dcb2465e054136d57dad07':
                    raise ValueError('review USDT license')
            elif json.loads(license_info)['licenseId'] != 'USGOV_WORKS':
                raise ValueError('review government source')
            stage = 'download'
            raw = read(url)
            digest = sha256(raw).hexdigest()
            if archive is not None:
                path = archive / digest
                if not path.exists():
                    path.write_bytes(raw)
                if sha256(path.read_bytes()).hexdigest() != digest:
                    raise ValueError('archive mismatch')
                with (archive / 'receipts.jsonl').open('a', encoding='utf-8') as log:
                    print(json.dumps(dict(checked=now.isoformat(), url=url, sha256=digest)), file=log)
            stage = 'projection'
            series = project(name, raw, today)
            if name in old:
                stage = 'history'
                prior = old[name]['series']
                if prior == series:
                    continue
                before, after = prior, series
                if name == 'shipping':
                    original = json.loads(bts.TARGET.read_bytes())
                    before, after = combine(original, prior), combine(original, series)
                for key in before:
                    a, b = before[key], after[key]
                    if name != 'tracker':
                        a, b = a['points'], b['points']
                    if not a.keys() <= b.keys():
                        raise ValueError('lost published dates')
            candidate = dict(asof=str(today), sha256=digest, series=series)
            if old:
                stage = 'validation'
                validate({**result, name: candidate})
            result[name] = candidate
        except (OSError, ValueError, TypeError, KeyError, IndexError, csv.Error) as exc:
            if failures is not None:
                failures[name] = stage
                # Provider messages can contain raw data, URLs or workflow commands.
                reason = f'HTTP {exc.code:d}' if isinstance(exc, HTTPError) else type(exc).__name__
                print(f'::warning::Weekly {name} failed during {stage} ({reason}). Kept reviewed data.')
            if archive is not None:
                print('Review feed', name, type(exc).__name__)
            errors.append(name)
    validate(result)
    return result, errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Verify the published analyses against archived downloads.')
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    feeds = json.loads((bts.TARGET.parent / 'monitor.json').read_bytes())
    validate(feeds)
    for source, feed in feeds.items():
        content = (args.archive / feed['sha256']).read_bytes()
        if (sha256(content).hexdigest() != feed['sha256']
                or project(source, content, date.fromisoformat(feed['asof'])) != feed['series']):
            parser.error('replay mismatch for ' + source)
        print('Verified', source, feed['asof'])
