"""Run me when: the signed-in publisher checks for reviewed dashboard changes.

Use the GitHub CLI's existing identity. Read only named paths on default branches.
Never execute downloaded code. Open review PRs, with no direct default-branch writes.
"""
import argparse
from base64 import b64decode
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

if __package__:
    from . import dashboard, dashboard_trial
else:
    import dashboard
    import dashboard_trial

MAD = 'dullroar/mad-index'
SITE = 'dullroar/website'
PAGE = 'dashboards/index.html'
MIRROR = 'site/' + PAGE
ROWS = 'dashboard-src/trial.json'
MONITOR = 'dashboard-src/monitor.json'
INTERIM = 'dashboard-src/interim.json'
PUBLIC = {'dashboards/' + name for name in dashboard.OUTPUTS}
ALLOWED = {MAD: PUBLIC | {ROWS, MONITOR}, SITE: {MIRROR}}


def outputs(**options):
    return {'dashboards/'+k: v for k,v in dashboard.build(**options).items()}


class GitHub:
    def __init__(self, executable, submit):
        self.executable = executable
        self.submit = submit

    def api(self, repo, path, payload=None, *, method='POST'):
        if method != 'POST' and (method != 'PATCH' or repo != MAD or path != 'git/refs/heads/daily-data'
                                 or not payload or set(payload) != {'sha', 'force'} or payload['force'] is not False):
            raise PermissionError('unexpected ref update')
        cmd = [self.executable, 'api', '--hostname', 'github.com', 'repos/' + repo + '/' + path]
        if payload is not None:
            if not self.submit:
                raise PermissionError('read-only mode')
            cmd.extend(['--method', method, '--input', '-'])
        proc = subprocess.run(cmd, input=json.dumps(payload).encode() if payload is not None else None,
                              capture_output=True, timeout=40)
        if proc.returncode:
            raise RuntimeError('GitHub request failed for ' + repo + '/' + path.split('?')[0])
        return json.loads(proc.stdout)

    def head(self, repo, base):
        return self.api(repo, 'commits/' + base)['sha']

    def read(self, repo, commit, name):
        if name not in ALLOWED[repo] and (repo != MAD or name != INTERIM):
            raise ValueError('unexpected file')
        item = self.api(repo, 'contents/' + name + '?ref=' + commit)
        if item['type'] != 'file' or item['encoding'] != 'base64' or not 0 < item['size'] < 500000:
            raise ValueError('unexpected file type or size')
        data = b64decode(item['content'])
        if len(data) != item['size'] or 'target' in item or 'submodule_git_url' in item:
            raise ValueError('unexpected content size or type')
        return data

    def propose(self, repo, base, commit, files, title):
        if (set(files) != ALLOWED[repo] and not (repo == MAD and set(files) in
                (PUBLIC | {ROWS}, PUBLIC | {MONITOR}))) or any(
                not 0 < len(data) < dashboard.MAX_BYTES for data in files.values()):
            raise ValueError('unexpected publication scope')
        print(repo, title)
        if not self.submit:
            return
        # One outstanding proposal per repository. A later check catches up after merge.
        branch = 'dashboard/refresh-' + sha256(files[next(k for k in files if k.endswith('.html'))]).hexdigest()[:16]
        for pr in self.api(repo, 'pulls?state=open&per_page=100&base=' + base):
            if pr['head']['ref'].startswith('dashboard/refresh-') and pr['head']['repo']['full_name'] == repo:
                print('Review pending', pr['html_url'])
                return
        if self.api(repo, 'pulls?state=closed&head=dullroar:' + branch):
            print('Already reviewed this version')
            return
        if not self.api(repo, 'git/matching-refs/heads/' + branch):
            tree = self.api(repo, 'git/commits/' + commit)['tree']['sha']
            entries = [dict(path=k, mode='100644', type='blob', content=v.decode('utf-8'))
                       for k, v in files.items()]
            new = self.api(repo, 'git/trees', dict(base_tree=tree, tree=entries))
            revision = self.api(repo, 'git/commits', dict(message=title, tree=new['sha'], parents=[commit]))
            self.api(repo, 'git/refs', dict(ref='refs/heads/' + branch, sha=revision['sha']))
        else:
            # Resume an interrupted branch creation only for the intended exact change.
            candidate = self.head(repo, branch)
            diff = self.api(repo, 'compare/' + commit + '...' + candidate)
            changed = {k for k,v in files.items() if self.read(repo, commit, k) != v}
            if (not changed or diff['status'] != 'ahead' or {f['filename'] for f in diff['files']} != changed
                    or any(self.read(repo, candidate, k) != v for k, v in files.items())):
                raise ValueError('review existing refresh branch')
        if self.head(repo, base) != commit:
            raise ValueError('default branch moved')
        pr = self.api(repo, 'pulls', dict(title=title, head=branch, base=base,
                      body='Review the weekly dashboard update. Check coverage, dates and gaps. '
                           'This change includes only the public dashboard files. '
                           'The website copy follows the merged MAD page.'))
        print(pr['html_url'])


def refresh(api, pilot, now, archive=None):
    if (pilot / 'STOP').exists():
        raise PermissionError('operator stop')
    main = api.head(MAD, 'main')
    page = api.read(MAD, main, PAGE)
    old = json.loads(api.read(MAD, main, ROWS))
    feeds = json.loads(api.read(MAD, main, MONITOR))
    version = re.search(rb'Public collector revision .{1,4} ([0-9a-f]{16})<', page)
    if not version:
        raise ValueError('unknown public page version')
    build = version[1].decode('ascii')
    interim = json.loads(api.read(MAD, main, INTERIM))
    reviewed = outputs(version=build, trial=old, feeds=feeds, interim=interim)
    if any(api.read(MAD, main, path) != content for path, content in reviewed.items()):
        raise ValueError('page changed, update the local publisher')
    if (pilot / 'STOP').exists():
        raise PermissionError('operator stop')
    website = api.head(SITE, 'master')
    if api.read(SITE, website, MIRROR) != page:
        api.propose(SITE, 'master', website, {MIRROR: page}, 'Sync the reviewed MAD dashboard from ' + main[:10])
    due = now.date() >= dashboard_trial.FRIDAYS[0]
    if not due and archive is None:
        return
    dashboard.validate(old, True)
    rows = dashboard_trial.public_weeks(pilot, now) if due else old
    dashboard.validate(rows, True)
    if rows[:len(old)] != old:
        raise ValueError('published weeks changed or disappeared')
    files = {}
    if rows != old:
        files[ROWS] = (json.dumps(rows, indent=2) + '\n').encode()
    updated, errors = dashboard.monitor.collect(feeds, now, archive) if archive is not None else (feeds, [])
    if updated != feeds:
        files[MONITOR] = (json.dumps(updated, indent=2) + '\n').encode()
    if files:
        files.update(outputs(version=build, trial=rows, feeds=updated, interim=interim))
        if (pilot / 'STOP').exists():
            raise PermissionError('operator stop')
        api.propose(MAD, 'main', main, files, 'Refresh MAD dashboard readings for ' + str(now.date()))
    if errors:
        raise RuntimeError('review feeds: ' + ', '.join(errors))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', type=Path, required=True)
    parser.add_argument('--archive', type=Path, help='check Health and Shipping and retain files outside Git')
    parser.add_argument('--gh', default='gh')
    parser.add_argument('--submit', action='store_true')
    args = parser.parse_args()
    refresh(GitHub(args.gh, args.submit), args.pilot, datetime.now(timezone.utc), args.archive)
