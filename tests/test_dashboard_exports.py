from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET
from scripts import dashboard as d, dashboard_publish as pub
from test_dashboard_public import Fake


class Exports(unittest.TestCase):
    def test_contract(self):
        files = d.build()
        self.assertEqual(files,d.build())
        atom = ET.fromstring(files['feed.xml'])
        envelope = json.loads(files['latest.json'])
        self.assertEqual(envelope['schema'], 'mad-brief/2')
        self.assertEqual(envelope['daily']['items'], [])
        latest = envelope['weekly']
        self.assertEqual(json.loads(atom.findtext('{*}entry/{*}content')),latest)
        self.assertEqual(len(atom.findall('{*}entry')),8)
        self.assertEqual(latest['d'],'2026-12-07')
        self.assertEqual(latest['bounds'],[2,2])
        for row in latest['areas'].values():
            for key in ('credit','source','license','definition'):
                self.assertTrue(row[key])
        self.assertIn(latest['revision'].encode(),files['index.html'])

    def test_credits_travel_with_every_edition(self):
        from hashlib import sha256
        files = d.build()
        html = files['index.html']
        license_text = html.split(b'<pre style="white-space:pre-wrap">MIT License',1)[1].split(b'</pre>',1)[0]
        self.assertEqual(sha256(b'MIT License'+license_text).hexdigest(),
                         'a47f60379efa047547438c3735978b345f78152981dcb2465e054136d57dad07')
        self.assertIn(b'github.com/USDiseaseTracker/USDT/blob/main/data/README.md',html)
        docs = [json.loads(files['latest.json'])['weekly']]
        docs.extend(json.loads(entry.findtext('{*}content'))
                    for entry in ET.fromstring(files['feed.xml']).findall('{*}entry'))
        for doc in docs:
            self.assertIn('Source: CDC',doc['notice'])
            self.assertIn('available free',doc['notice'])
            self.assertIn('ATSDR, HHS',doc['notice'])
            self.assertIn('OpenFEMA',doc['notice'])
            self.assertIn('112(4)',doc['areas']['GEO']['credit'])

    def test_fail_closed(self):
        files = d.build()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            d.publish_files(files,root,False)
            target=root/'feed.xml'
            target.write_bytes(b'bad')
            with self.assertRaises(ValueError):
                d.publish_files(files,root,True)
            target.unlink()
            with self.assertRaises(ValueError):
                d.publish_files(files,root,True)
            target.symlink_to('latest.json')
            with self.assertRaises(ValueError):
                d.publish_files(files,root,False)
            target.unlink()
            with self.assertRaises(ValueError):
                d.publish_files({**files,'feed.xml':b'x'*500000},root,False)
            (root/'extra').touch()
            with self.assertRaises(ValueError):
                d.publish_files(files,root,False)

    def test_partial_and_stale(self):
        api = Fake()
        api.files['dashboards/latest.json'] += b' '
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            pub.refresh(api,Path(tmp),datetime.now(timezone.utc))
        self.assertFalse(api.changes)
        for repo,paths in [(pub.MAD,[pub.PAGE,pub.ROWS]),('dullroar/website',['site/'+pub.PAGE]),('dullroar/website',pub.PUBLIC|{pub.ROWS})]:
            with self.assertRaises(ValueError):
                pub.GitHub('gh',False).propose(repo,'main','a',{k:b'x' for k in paths},'test')

    def test_resume_branch_with_unchanged_feed(self):
        from unittest.mock import patch
        api=pub.GitHub('gh',True)
        files={k:b'new' for k in pub.PUBLIC | {pub.MONITOR}}
        same='dashboards/feed.xml'
        changed=set(files)-{same}
        def read(repo,sha,path):
            return b'new' if sha=='candidate' or path==same else b'old'
        def query(repo,path,payload=None):
            if path.startswith('pulls?'):
                return []
            if path.startswith('git/matching-refs/'):
                return [True]
            if path.startswith('compare/'):
                return dict(status='ahead',files=[dict(filename=k) for k in changed])
            if path=='pulls':
                return dict(html_url='test')
            raise AssertionError(path)
        with patch.object(api,'api',query),patch.object(api,'read',read),patch.object(
                api,'head',lambda repo,ref:'base' if ref=='main' else 'candidate'):
            api.propose(pub.MAD,'main','base',files,'synthetic')
            changed.add('outside')
            with self.assertRaises(ValueError):
                api.propose(pub.MAD,'main','base',files,'synthetic')
