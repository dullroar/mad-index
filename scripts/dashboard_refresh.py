"""Run me when: rehearsing a hosted refresh or packaging reviewed Pages files.

Only trusted main code runs. Data refs and job outputs contain no executable files.
"""

from base64 import b64decode, b64encode
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys

if __package__:
    from . import dashboard as d, dashboard_publish as pub
else:
    import dashboard as d
    import dashboard_publish as pub

DATA = 'dashboard-src/daily.json'
BRANCH = 'daily-data'
LIMIT = 85_000
# Each new permission requires reviewed code and tests. Never route from catalog.json.
MONITORS = frozenset()
COLLECTORS = {'cisa-kev': d.daily.catalog_days}


def encode(value):
    raw = json.dumps(value, allow_nan=False, separators=(',', ':'), sort_keys=True).encode()
    if len(raw) > LIMIT:
        raise ValueError('aggregate limit')
    return raw


def decode(raw):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError('duplicate key')
        return result

    if not 0 < len(raw) <= LIMIT:
        raise ValueError('aggregate limit')
    return json.loads(raw, object_pairs_hook=unique)


def revision(value):
    if not isinstance(value, str) or not re.fullmatch('[a-f0-9]{40}', value):
        raise ValueError('expected exact revision')
    return value


def trusted(env, active=True):
    if (
        env.get('GITHUB_REPOSITORY') != pub.MAD
        or env.get('GITHUB_REF') != 'refs/heads/main'
        or env.get('MAD_STOP') == 'true'
        or active
        and env.get('MAD_ACTIVE') != 'true'
    ):
        raise PermissionError('not enabled on trusted main')
    return revision(env['GITHUB_SHA'])


class Remote(pub.GitHub):
    def data(self, sha):
        tree = self.api(pub.MAD, 'git/trees/' + revision(sha) + '?recursive=1')
        if tree['truncated'] or [(e['path'], e['mode'], e['type']) for e in tree['tree']] != [
            ('dashboard-src', '040000', 'tree'),
            (DATA, '100644', 'blob'),
        ]:
            raise ValueError('unexpected data tree')
        file = tree['tree'][-1]
        if not 0 < file['size'] <= LIMIT:
            raise ValueError('data size')
        blob = self.api(pub.MAD, 'git/blobs/' + revision(file['sha']))
        if blob['encoding'] != 'base64' or blob['sha'] != file['sha']:
            raise ValueError('invalid blob')
        raw = b64decode(blob['content'])
        if len(raw) != file['size']:
            raise ValueError('partial data')
        rows = decode(raw)
        d.daily.project(rows)
        return rows

    def advance(self, base, rows):
        entry = dict(path=DATA, mode='100644', type='blob', content=encode(rows).decode())
        tree = self.api(pub.MAD, 'git/trees', dict(tree=[entry]))
        new = self.api(
            pub.MAD,
            'git/commits',
            dict(message='Update provisional observations', tree=tree['sha'], parents=[base]),
        )
        sha = revision(new['sha'])
        if self.data(sha) != rows or self.head(pub.MAD, BRANCH) != base:
            raise ValueError('unexpected data change')
        result = self.api(pub.MAD, 'git/refs/heads/' + BRANCH, dict(sha=sha, force=False), method='PATCH')
        if result['object']['sha'] != sha:
            raise ValueError('data ref did not advance')
        return sha

    def deployed(self, outputs):
        urls = [d.URL + name for name in d.OUTPUTS]
        read = d.daily.Reader(urls, {'dullroar.github.io'}, budget=3 * d.MAX_BYTES)
        try:
            return all(read(d.URL + name) == outputs[name] for name in d.OUTPUTS)
        except (OSError, ValueError):
            return False


def current(api, main, data=None):
    if api.head(pub.MAD, 'main') != main or data and api.head(pub.MAD, BRANCH) != data:
        raise ValueError('head moved, rebuild on current main')


def checked_monitor(new):
    old = json.loads((d.SOURCE / 'monitor.json').read_bytes())
    d.monitor.validate(new)
    for name in old:
        if new[name] == old[name]:
            continue
        if name not in MONITORS or new[name]['asof'] < old[name]['asof']:
            raise PermissionError('unapproved monitor change')
        for key, previous in old[name]['series'].items():
            after = new[name]['series'][key]
            if name != 'tracker':
                previous, after = previous['points'], after['points']
            if not previous.keys() <= after.keys():
                raise ValueError('lost published dates')
    return old


def collect(api, main, now, clock=None):
    if not COLLECTORS and not MONITORS:
        raise PermissionError('no hosted grants')
    data = revision(api.head(pub.MAD, BRANCH))
    current(api, main, data)
    old = api.data(data)
    additions = []
    errors = {}
    for key, adapter in COLLECTORS.items():
        spec = d.daily.ROUTES[key]
        read = d.daily.Reader([spec['terms'], spec['endpoint']], spec['hosts'])
        try:
            raw = d.daily.acquire(key, read)
            received = clock() if clock else now
            rows = adapter(raw, received, old)
            for row in rows:
                if row['series'] != key:
                    raise ValueError('unexpected source')
                d.daily.validate(row)
            additions.extend(rows)
            now = max(now, received)
        except PermissionError:
            raise PermissionError('hosted permission review needed') from None
        except (OSError, ValueError, KeyError, TypeError):
            errors[key] = 'content'
    stamp = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    proposed = d.daily.roll(old, additions, stamp)
    monitor = json.loads((d.SOURCE / 'monitor.json').read_bytes())
    if MONITORS:
        readers = {}
        for name in MONITORS:
            pair = d.monitor.FEEDS[name]
            reader = d.daily.Reader(pair, {d.daily.urlsplit(u).netloc for u in pair})
            readers.update(dict.fromkeys(pair, reader))
        monitor, _ = d.monitor.collect(
            monitor, now, None, lambda url: readers[url](url), authorized=MONITORS, failures=errors
        )
        if 'permission' in errors.values():
            raise PermissionError('monitor permission review needed')
    checked_monitor(monitor)
    d.build(feeds=monitor, daily_rows=proposed)
    if errors and not additions and monitor == json.loads((d.SOURCE / 'monitor.json').read_bytes()):
        raise ValueError('no successful changes after source failure')
    return dict(data=data, daily=proposed, monitor=monitor, failed=bool(errors))


def promote(api, main, base, rows, now):
    current(api, main, base)
    old = api.data(base)
    d.daily.project(rows)
    if old == rows:
        return base
    first = d.daily.retention_start(rows, now.date())
    retained = [r for r in old if r['through'] >= str(first)]
    added = rows[len(retained) :]
    if (
        not COLLECTORS
        or any(r['series'] not in COLLECTORS for r in added)
        or d.daily.roll(old, added, now.strftime('%Y-%m-%dT%H:%M:%SZ')) != rows
    ):
        raise ValueError('lost or unauthorized daily history')
    d.build(daily_rows=rows, revisions=dict(main=main, daily=base))
    current(api, main, base)
    return api.advance(base, rows)


def weekly(api, main, monitor):
    current(api, main)
    if checked_monitor(monitor) == monitor:
        return
    files = pub.outputs(feeds=monitor)
    files[pub.MONITOR] = (json.dumps(monitor, indent=2) + '\n').encode()
    current(api, main)
    api.propose(pub.MAD, 'main', main, files, 'Review Health and Shipping updates')


def package(api, main, active, folder):
    current(api, main)
    outputs = d.build()
    d.publish_files(outputs, d.OUTPUT.parent, True)
    sha = None
    if active:
        if not COLLECTORS and not MONITORS:
            raise PermissionError('no authorized publication')
        sha = revision(api.head(pub.MAD, BRANCH))
        outputs = d.build(daily_rows=api.data(sha), revisions=dict(main=main, daily=sha))
        current(api, main, sha)
        matches = api.deployed(outputs)
        current(api, main, sha)
        if matches:
            return False, sha
    d.publish_files(outputs, folder, False)
    d.publish_files(outputs, folder, True)
    current(api, main, sha)
    return True, sha


def output(name, value):
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='ascii') as target:
        print(name + '=' + value, file=target)


def run(action, env):
    main = trusted(env, action not in ('package', 'verify'))
    api = Remote('gh', action == 'daily')
    now = datetime.now(timezone.utc)
    if action == 'collect':
        result = collect(api, main, now, lambda: datetime.now(timezone.utc))
        output('data', result['data'])
        output('daily', b64encode(encode(result['daily'])).decode())
        output('failed', str(result['failed']).lower())
    elif action == 'daily':
        payload = decode(b64decode(env['CANDIDATE'], validate=True))
        promote(api, main, revision(env['BASE']), payload, now)
    elif action == 'package':
        deploy, sha = package(api, main, env.get('MAD_ACTIVE') == 'true', Path(env['RUNNER_TEMP']) / 'public')
        output('deploy', str(deploy).lower())
        output('daily', sha or '')
    elif action == 'verify':
        sha = revision(env['BASE']) if env.get('MAD_ACTIVE') == 'true' else None
        current(api, main, sha)
    else:
        raise ValueError('unknown job')


if __name__ == '__main__':
    try:
        run(sys.argv[1], os.environ)
    except Exception as exc:
        # Never log provider text, job payloads, arguments, tokens or local paths.
        sys.exit('Refresh stopped: ' + type(exc).__name__)
