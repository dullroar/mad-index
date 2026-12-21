"""Run me when: reducing approved weekly reference inputs offline.

Each row contains eligible native readings or None. Never write provider data.
"""
from datetime import date, timedelta
from itertools import combinations
import math
from statistics import correlation, median, quantiles

if __package__:
    from .bts_shipping import exact_percentile
else:
    from bts_shipping import exact_percentile

WEEK = timedelta(weeks=1)
BASE = tuple(date(2023, 1, 2) + WEEK*i for i in range(156))
KEYS = ('FIN', 'CYB', 'LOG', 'HAZ', 'GEO', 'ENE', 'HLT')
APPROVED = {}


def rank(x, peers, minimum=104):
    if x is None or len(peers) < minimum or len(set(peers)) < 2:
        return None
    if minimum == 104:
        return exact_percentile(x, peers)
    return 50 * sum((p < x) + (p <= x) for p in peers) / len(peers)


def seasonal(a, b):
    distance = abs(min(52, a.isocalendar().week) - min(52, b.isocalendar().week))
    return min(distance, 52-distance) <= 2


def describe(series, day, value, *, extrema=False, ratio=False, changes=False):
    peers = {d: series[d] for d in BASE if d != day and series.get(d) is not None}
    pool = list(peers.values())
    fixed = rank(value, pool)
    if fixed is None:
        return {'n': len(pool), 'rank': None}
    cuts = quantiles(pool, n=100, method='inclusive')
    strip = {str(i): cuts[i-1] for i in (10, 25, 50, 75, 85, 90, 95)}
    if extrema:
        strip.update(min=min(pool), max=max(pool))
    center = median(pool)
    mad = median(abs(p-center) for p in pool)
    season = [x for d, x in peers.items() if seasonal(day, d)]
    result = dict(n=len(pool), rank=fixed, strip=strip, ties=pool.count(value),
                  distance=(value-center)/(1.4826*mad) if mad else None,
                  multiple=value/max(pool) if ratio and extrema and max(pool)>0 else None,
                  seasonal_n=len(season), seasonal_rank=rank(value, season, 10),
                  seasonal_delta=value-median(season) if len(season)>=10 else None)
    if changes:
        old = series.get(day-WEEK)
        differences = [abs(x-peers[d-WEEK]) for d,x in peers.items() if d-WEEK in peers]
        result['absolute_change_rank'] = rank(abs(value-old) if old is not None else None, differences)
    return result


def participation(rows):
    if len(rows) < 104:
        return None
    columns = list(zip(*rows))
    if any(len(set(col)) < 2 for col in columns):
        return None
    # Midranks within the same complete subset give Spearman correlations.
    scores = [[rank(x, col) for x in col] for col in columns]
    return len(scores)**2 / sum(correlation(a, b)**2 for a in scores for b in scores)


def summarize(rows, selected):
    if (set(rows) != set(BASE) or type(selected) is not int or not 0 <= selected <= 7
            or any(set(r) != set(KEYS) or any(v is not None and
                (type(v) not in (int, float) or not math.isfinite(v)) for v in r.values())
                   for r in rows.values())):
        raise ValueError('expected fixed seven-area reference')
    hist = [0]*4
    incomplete = dict(definite=0, possible=0, excluded=0)
    pairs = {a+'-'+b: [0,0] for a,b in combinations(KEYS,2)}
    common = []
    lower = upper = 0
    for day, row in rows.items():
        ranks = {k:rank(x, [r[k] for d,r in rows.items() if d != day and r[k] is not None])
                 for k,x in row.items()}
        high = {k:p>=90 for k,p in ranks.items() if p is not None}
        h, missing = sum(high.values()), 7-len(high)
        lower += h >= selected
        upper += h+missing >= selected
        if missing:
            incomplete['definite' if h>=3 else 'possible' if h+missing>=3 else 'excluded'] += 1
        else:
            hist[min(h,3)] += 1
            common.append([ranks[k] for k in KEYS])
        for a,b in combinations(KEYS,2):
            if a in high and b in high:
                item = pairs[a+'-'+b]
                item[0] += high[a] and high[b]
                item[1] += 1
    return dict(histogram=hist, incomplete=incomplete, pairs=pairs, at_least=[lower,upper],
                selected=selected, common=len(common), participation=participation(common))
