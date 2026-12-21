"""Hosted boundaries with in-memory providers and data refs."""

from base64 import b64encode
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from scripts import dashboard_refresh as r, dashboard as d, dashboard_publish as pub
from test_dashboard_daily import sample, SPEC

MAIN = 'a' * 40
BASE = 'b' * 40
NEW = 'c' * 40
NOW = datetime(2026, 12, 8, 23, tzinfo=timezone.utc)


class Fake:
    def __init__(self):
        self.main = MAIN
        self.base = BASE
        self.history = []
        self.published = None
        self.writes = []
        self.propose = Mock()

    def head(self, repo, branch):
        if repo != pub.MAD or branch not in ('main', r.BRANCH):
            raise AssertionError
        return self.main if branch == 'main' else self.base

    def data(self, sha):
        assert sha == self.base
        return self.history

    def advance(self, base, rows):
        assert base == self.base
        self.writes.append(rows)
        self.history = rows
        self.base = NEW
        return NEW

    def deployed(self, outputs):
        return outputs == self.published


class RegisteredRoute(unittest.TestCase):
    def test_real_registry_and_bounded_repeat(self):
        self.assertEqual(set(r.COLLECTORS), {'cisa-kev'})
        self.assertEqual(set(d.daily.ROUTES), set(r.COLLECTORS))
        api = Fake()
        spec = d.daily.ROUTES['cisa-kev']
        raw = json.dumps(dict(title='Catalog', count=1, catalogVersion='1',
            dateReleased='2026-12-08T20:00:00Z',
            vulnerabilities=[dict(cveID='CVE-2026-1234',dateAdded='2026-12-07')])).encode()
        with patch.object(d.daily,'Reader',return_value=Mock(return_value=b'changed')) as reader:
            with self.assertRaises(PermissionError):
                r.collect(api,MAIN,NOW)
            reader.return_value.assert_called_once_with(spec['terms'])
        with patch.dict(spec,terms_hash=sha256(b'terms').hexdigest()), patch.object(
                d.daily,'Reader',side_effect=lambda *a: Mock(side_effect=[b'terms', raw])):
            for minute in (1, 2):
                result=r.collect(api,MAIN,NOW,lambda: NOW.replace(minute=minute))
                candidate=r.decode(r.encode(result['daily']))
                self.assertFalse(result['failed'])
                self.assertEqual(candidate[-1]['checked'],'2026-12-08T23:01:00Z')
                self.assertEqual(r.promote(api,MAIN,result['data'],candidate,NOW.replace(minute=3)), NEW)
            self.assertEqual(len(api.writes),1)
            self.assertEqual(len(api.history),30)
            api.propose.assert_not_called()


class Refresh(unittest.TestCase):
    def setUp(self):
        self.api = Fake()
        self.spec = dict(
            SPEC,
            terms='https://example.org/license',
            endpoint='https://example.org/data',
            terms_hash=sha256(b'approved').hexdigest(),
            hosts={'example.org'},
        )
        self.enterContext(patch.dict(d.daily.ROUTES, {'test': self.spec}))
        self.enterContext(patch.dict(r.COLLECTORS, {'test': lambda raw, now, old: [sample(1)]}, clear=True))

    def test_off_switch_and_moved_heads(self):
        env = dict(GITHUB_REPOSITORY=pub.MAD, GITHUB_REF='refs/heads/main', GITHUB_SHA=MAIN)
        self.assertEqual(r.trusted(env, False), MAIN)
        with self.assertRaises(PermissionError):
            r.trusted(env)
        env['MAD_ACTIVE'] = 'true'
        for bad in (
            dict(MAD_STOP='true'),
            dict(GITHUB_REF='refs/heads/topic'),
            dict(GITHUB_REPOSITORY='fork'),
        ):
            with self.assertRaises(PermissionError):
                r.trusted({**env, **bad})
        with self.assertRaises(ValueError):
            r.trusted(dict(env, GITHUB_SHA='missing'))
        for main, base in [(MAIN, NEW), (NEW, BASE)]:
            with self.assertRaises(ValueError):
                r.promote(self.api, main, base, [sample(1)], NOW)
        self.assertEqual(self.api.writes, [])

    def test_permission_and_mixed_success(self):
        get = Mock(return_value=b'changed')
        with patch.object(d.daily, 'Reader', return_value=get), self.assertRaises(PermissionError):
            r.collect(self.api, MAIN, NOW)
        get.assert_called_once_with(self.spec['terms'])
        secret = b'unreviewed-response'
        with (
            patch.object(
                d.daily,
                'Reader',
                side_effect=[
                    Mock(side_effect=[b'approved', secret]),
                    Mock(side_effect=[b'approved', OSError()]),
                ],
            ),
            patch.dict(r.COLLECTORS, {'other': Mock()}),
            patch.dict(d.daily.ROUTES, {'other': self.spec}),
        ):
            result = r.collect(self.api, MAIN, NOW)
        self.assertTrue(result['failed'])
        self.assertEqual(result['daily'], [sample(1)])
        self.assertNotIn(secret, r.encode(result['daily']))
        with self.assertRaises(ValueError):
            r.promote(self.api, MAIN, BASE, [sample(0, license='')], NOW)

    def test_daily_retry_and_mirror_isolation(self):
        history = [sample(1)]
        self.assertEqual(r.promote(self.api, MAIN, BASE, history, NOW), NEW)
        self.assertEqual(r.promote(self.api, MAIN, NEW, history, NOW), NEW)
        self.assertEqual(len(self.api.writes), 1)
        with self.assertRaises(ValueError):
            r.promote(self.api, MAIN, NEW, [], NOW)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(r.package(self.api, MAIN, False, root / 'mirror'), (True, None))
            for attempt in ('failed', 'retry'):
                self.assertEqual(r.package(self.api, MAIN, True, root / attempt), (True, NEW))
            combined = {p.name: p.read_bytes() for p in (root / 'retry').iterdir()}
            self.assertEqual(set(combined), set(d.OUTPUTS))
            self.assertNotEqual(combined['index.html'], (root / 'mirror/index.html').read_bytes())
            self.assertEqual((root / 'mirror/index.html').read_bytes(), d.OUTPUT.read_bytes())
            self.assertEqual(
                json.loads(combined['latest.json'])['weekly'],
                json.loads((root / 'mirror/latest.json').read_bytes())['weekly'],
            )
            self.api.published = combined
            self.assertEqual(r.package(self.api, MAIN, True, root / 'unchanged'), (False, NEW))
            self.api.main = NEW
            self.assertTrue(r.package(self.api, NEW, True, root / 'merge')[0])
            self.assertEqual(
                json.loads((root / 'merge/latest.json').read_bytes())['daily']['items'][0]['value'], 2
            )
        self.api.propose.assert_not_called()

    def test_review_only(self):
        feeds = json.loads((d.SOURCE / 'monitor.json').read_bytes())
        r.weekly(self.api, MAIN, feeds)
        self.api.propose.assert_not_called()
        feeds['hospital']['asof'] = '2026-12-28'
        with self.assertRaises(PermissionError):
            r.weekly(self.api, MAIN, feeds)
        with patch.object(r, 'MONITORS', {'hospital'}):
            r.weekly(self.api, MAIN, feeds)
            self.assertEqual(set(self.api.propose.call_args.args[3]), pub.PUBLIC | {pub.MONITOR})
            feeds['hospital']['series']['icu']['points'].popitem()
            with self.assertRaises(ValueError):
                r.weekly(self.api, MAIN, feeds)
        self.assertEqual(self.api.writes, [])

    def test_tree_and_fast_forward(self):
        api = r.Remote('gh', True)
        directory = dict(path='dashboard-src', mode='040000', type='tree')
        file = dict(path=r.DATA, mode='100644', type='blob', sha=BASE, size=2)
        for files in [
            [directory, dict(file, mode='120000')],
            [directory, file, file],
            [],
            [directory, dict(file, size=r.LIMIT + 1)],
            [directory, dict(file, path='other')],
        ]:
            with (
                patch.object(api, 'api', return_value=dict(truncated=False, tree=files)),
                self.assertRaises(ValueError),
            ):
                api.data(BASE)
        with patch.object(
            api,
            'api',
            side_effect=[
                dict(truncated=False, tree=[directory, file]),
                dict(encoding='base64', sha=BASE, content=b64encode(b'[]')),
            ],
        ):
            self.assertEqual(api.data(BASE), [])
        with (
            patch.object(
                api, 'api', side_effect=[dict(sha=MAIN), dict(sha=NEW), dict(object=dict(sha=NEW))]
            ) as call,
            patch.object(api, 'head', return_value=BASE),
            patch.object(api, 'data', return_value=[]),
        ):
            self.assertEqual(api.advance(BASE, []), NEW)
            self.assertEqual(call.call_args.args[2], dict(sha=NEW, force=False))
            self.assertEqual(call.call_args_list[1].args[2]['parents'], [BASE])
        for bad in (b'{"key":1,"key":2}', b'x' * (r.LIMIT + 1)):
            with self.assertRaises(ValueError):
                r.decode(bad)

    def test_workflow_boundaries(self):
        folder = d.ROOT / '.github/workflows'
        refresh = (folder / 'dashboard-refresh.yml').read_text()
        pages = (folder / 'dashboard-pages.yml').read_text()
        self.assertIn('30 13,22 * * *', refresh)
        self.assertIn("vars.MAD_REFRESH_ACTIVE == 'true'", refresh)
        self.assertNotIn('write', refresh.split('  daily:\n')[0])
        self.assertEqual(refresh.count('contents: write'), 1)
        self.assertNotIn('pull-requests: write', refresh)
        self.assertNotIn('  weekly:', refresh)
        self.assertFalse(r.MONITORS)
        self.assertIn('uses: ./.github/workflows/dashboard-pages.yml', refresh)
        self.assertIn('dashboard_refresh.py verify', pages)
        for workflow in (refresh, pages):
            self.assertIn('mad-dashboard-pages', workflow)
            self.assertIn('MAD_REFRESH_STOP', workflow)
            self.assertNotIn('upload-artifact@', workflow)
            self.assertNotIn('pull_request_target', workflow)
