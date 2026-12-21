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
        latest = json.loads(files['latest.json'])
        self.assertEqual(json.loads(atom.findtext('{*}entry/{*}content')),latest)
        self.assertEqual(len(atom.findall('{*}entry')),8)
        self.assertEqual(latest['d'],'2026-12-07')
        self.assertEqual(latest['bounds'],[2,2])
        for row in latest['areas'].values():
            for key in ('credit','source','license','definition'):
                self.assertTrue(row[key])
        self.assertIn(latest['revision'].encode(),files['index.html'])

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
        for repo,paths in [(pub.MAD,[pub.PAGE,pub.ROWS]),(pub.SITE,[pub.MIRROR,pub.PAGE])]:
            with self.assertRaises(ValueError):
                pub.GitHub('gh',False).propose(repo,'main','a',{k:b'x' for k in paths},'test')
