"""Run me when: validating provisional observations and their revision history.

Daily routes require a separate reviewed contract. No network or trial access.
"""
from datetime import date, datetime, timedelta
import math
import re

ROUTES = {}
DAY = timedelta(days=1)
FIELDS = {'series','through','issued','seen','checked','reviewed','initial','state','value',
          'rank','ties','weeks','license','credit','method','window','expected','expires'}
STATES = ('complete', 'partial', 'late', 'failed', 'retracted', 'missing', 'no release')


def instant(text):
    if not isinstance(text,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',text):
        raise ValueError('expected UTC timestamp')
    return datetime.fromisoformat(text)


def slot(now):
    """Return the latest scheduled UTC slot, independent of actual job start."""
    now = instant(now)
    first = now.replace(hour=13,minute=30,second=0)
    last = first.replace(hour=22)
    return last if now>=last else first if now>=first else last-DAY


def percentile(value, history, expected):
    """A caller supplies one calendar and one window type, with coverage attested."""
    if set(history)!=set(expected) or any(type(x) not in (int,float) or not math.isfinite(x)
                                          for x in history.values()):
        raise ValueError('incomplete history')
    if any(not date(2023,1,2)<=d<date(2025,12,29) for d in history):
        raise ValueError('outside reference')
    weeks = len({d-timedelta(days=d.weekday()) for d in history})
    pool = list(history.values())
    if weeks < 104 or len(set(pool)) < 2:
        return None, None, weeks
    ties = pool.count(value)
    return round(100*(sum(x<value for x in pool)+ties/2)/len(pool),4), ties, weeks


def validate(row):
    if not isinstance(row,dict) or set(row)!=FIELDS or row['series'] not in ROUTES:
        raise ValueError('unapproved daily route or fields')
    spec = ROUTES[row['series']]
    if any(not spec[k] or row[k]!=spec[k] for k in ('license','credit','method','window')):
        raise ValueError('wrong scope or attribution')
    if not all(spec[k] for k in ('meaning','mechanism','footprint','url','unit','limit','tail')):
        raise ValueError('incomplete daily definition')
    day = date.fromisoformat(row['through'])
    first, seen, check, review, expected, expiry = (instant(row[k]) for k in
        ('initial','seen','checked','reviewed','expected','expires'))
    if (str(day)!=row['through'] or not day<=first.date() or not first<=seen<=check<=review
            or expected.date()<day or expiry<=expected
            or row['issued'] is not None and instant(row['issued'])>seen):
        raise ValueError('daily chronology')
    state, value, rank = row['state'],row['value'],row['rank']
    if state not in STATES or type(row['weeks']) is not int or not 0<=row['weeks']<=156:
        raise ValueError('daily coverage')
    if state in ('complete','partial'):
        if (type(value) not in (int,float) or not math.isfinite(value)
                or abs(value)>1e9 or (state=='partial' and value==0)
                or spec['count'] and (value<0 or value%1)
                or state=='complete' and spec['window'] in ('day','seven days') and day>=seen.date()):
            raise ValueError('ineligible daily value')
    elif value is not None:
        raise ValueError('value in unavailable window')
    if rank is None:
        if row['ties'] is not None:
            raise ValueError('ties without rank')
    elif (state!='complete' or not spec['ranked'] or row['weeks']<104
          or type(rank) not in (int,float) or not 0<=rank<=100
          or type(row['ties']) is not int or not 0<=row['ties']<=1092):
        raise ValueError('ineligible daily rank')
    return day


def key(row):
    return row['series'],row['through']


def roll(history, additions, now):
    today = instant(now).date()
    result = [row for row in history if today-timedelta(days=29)<=date.fromisoformat(row['through'])]
    for row in additions:
        if not today-timedelta(days=29)<=validate(row)<=today or instant(row['reviewed'])>instant(now):
            raise ValueError('outside retention')
        previous = next((r for r in reversed(result) if key(row)==key(r)),None)
        if previous and all(previous[k]==row[k] for k in FIELDS-{'checked','seen','reviewed'}):
            continue
        result.append(row)
    project(result)
    return result


def project(rows):
    if not isinstance(rows,list):
        raise ValueError('expected daily history')
    latest, revisions = {}, {}
    newest = None
    for row in rows:
        day = validate(row)
        newest = max(newest or day, day, instant(row['checked']).date())
        old = latest.get(key(row))
        if old:
            if (row['initial']!=old['initial'] or row['reviewed']<=old['reviewed']
                    or row['seen']<old['seen'] or row['checked']<old['checked'] or row==old):
                raise ValueError('invalid revision')
            revisions[key(row)].append(old)
        elif row['initial']!=row['seen']:
            raise ValueError('missing original')
        else:
            revisions[key(row)] = []
        latest[key(row)] = row

    items, crossings = [], set()
    for (series,through),row in sorted(latest.items(),key=lambda item:item[0][::-1]):
        d = date.fromisoformat(through)
        if newest-d>=30*DAY:
            raise ValueError('daily history exceeds retention')
        spec = ROUTES[series]
        def prior(offset):
            old = latest.get((series,str(d-offset*DAY)))
            return old if old and old['state']=='complete' else None
        old = prior(1)
        complete = row['state']=='complete'
        changes = [round(row['value']-prior(n)['value'],4) if complete and prior(n) else None for n in (1,7)]
        alert = None
        if complete:
            if spec['rule']=='crossing' and spec['tail']=='upper' and (row['rank'] or 0)>=95:
                if not old or old['rank'] is None:
                    alert = 'Onset unknown'
                elif old['rank']<95:
                    alert = 'Repeat crossing' if series in crossings else 'Crossing'
                    crossings.add(series)
            elif spec['rule']=='pager' and row['value']>0:
                alert = 'Orange or Red product'
            elif spec['rule']=='kp' and row['value']>=7:
                alert = 'Completed Kp interval at least 7'
        past = revisions[key(row)]
        if past and alert and alert!='Onset unknown':
            alert = 'Correction · '+alert
        changed = bool(past and row['rank'] is not None and past[-1]['rank'] is not None and
                       (abs(row['rank']-past[-1]['rank'])>=2 or (row['rank']>=95)!=(past[-1]['rank']>=95)))
        items.append(dict(row, changes=changes, alert=alert, revisions=past, significant=changed,
                          definition=spec))
    return items


def calendar(items, week, today):
    """Never infer weekly completion from a daily count."""
    monday = week-timedelta(days=week.weekday())
    areas = dict.fromkeys(('FIN','CYB','LOG','HAZ','GEO','ENE','HLT'))
    for row in items:
        spec = row['definition']
        if spec.get('weekly') and spec['window']=='week' and row['through']==str(monday+6*DAY) and row['state']=='complete':
            if row['rank'] is not None and today>monday+6*DAY:
                areas[spec['area']] = row['rank']>=90
    return areas
