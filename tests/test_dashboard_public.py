"""Public aggregate checks and a fake publisher. Never contact a provider or GitHub."""
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import dashboard as d, dashboard_publish as pub


class Fake:
    def __init__(self):
        self.files = {pub.PAGE: d.render(version='0123456789abcdef', trial=[]),
                      pub.ROWS: b'[]', pub.MIRROR: b'old'}
        self.changes = []

    def head(self, repo, base):
        return 'a' * 40

    def read(self, repo, commit, name):
        return self.files[name]

    def propose(self, repo, base, commit, files, title):
        self.changes.append(repo)
        self.files.update(files)


class Publication(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(d.render(), d.OUTPUT.read_bytes(),
                         'Rebuild with python scripts/dashboard.py after changing collectors')
        self.assertEqual([d.OUTPUT], list(d.OUTPUT.parent.iterdir()))
        rows = json.loads((d.SOURCE / 'weeks.json').read_bytes())
        obs = [v for row in rows for v in row['areas'].values() if v]
        self.assertEqual(len(obs), 47)
        self.assertEqual(sum(v['band'] == 'high' for v in obs), 7)
        self.assertIsNone(rows[1]['areas']['LOG'])
        self.assertEqual(rows[0]['areas']['CYB']['band'], 'watch')
        self.assertEqual(rows[-1]['areas']['ENE']['rank'], 0)
        self.assertEqual(rows[-1]['areas']['CYB']['value'], 12)
        for text in (b'six.json', b'private trial approved', b'../pilot', b'review.html',
                     b'__DATA__', b'__VERSION__', b'file:', b'localhost'):
            self.assertNotIn(text, d.render())

    def test_new_collector(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            version = d.collector_id(p)
            (p / 'src').mkdir()
            (p / 'src/feed.py').write_bytes(b'new')
            self.assertNotEqual(version, d.collector_id(p))

    def test_reject_extra_or_private_fields(self):
        rows = json.loads((d.SOURCE / 'weeks.json').read_bytes())
        rows[0]['areas']['CYB']['attempts'] = []
        with self.assertRaises(ValueError):
            d.validate(rows)
        rows[0]['areas']['CYB'].pop('attempts')
        rows[1]['areas']['LOG'] = rows[0]['areas']['LOG']
        with self.assertRaises(ValueError):
            d.validate(rows)

    def test_review_then_mirror_once(self):
        api = Fake()
        when = datetime(2027, 3, 5, 19, tzinfo=timezone.utc)
        trial = [dict(week='2027-02-22', areas=dict.fromkeys(d.AREAS))]
        with tempfile.TemporaryDirectory() as tmp, patch.object(pub.dashboard_trial, 'public_weeks', return_value=trial):
            p = Path(tmp)
            pub.refresh(api, p, when)
            self.assertEqual(api.changes, [pub.SITE, pub.MAD])
            self.assertNotEqual(api.files[pub.PAGE], api.files[pub.MIRROR])
            pub.refresh(api, p, when)
            pub.refresh(api, p, when)
            self.assertEqual(api.changes, [pub.SITE, pub.MAD, pub.SITE])
            self.assertEqual(api.files[pub.PAGE], api.files[pub.MIRROR])
            (p / 'STOP').touch()
            with self.assertRaises(PermissionError):
                pub.refresh(api, p, when)

    def test_reject_changed_template(self):
        api = Fake()
        api.files[pub.PAGE] += b'unreviewed'
        with tempfile.TemporaryDirectory() as tmp, patch.object(pub.dashboard_trial, 'public_weeks',
                return_value=[dict(week='2027-02-22', areas=dict.fromkeys(d.AREAS))]):
            with self.assertRaises(ValueError):
                pub.refresh(api, Path(tmp), datetime(2027, 3, 5, 19, tzinfo=timezone.utc))
            self.assertNotIn(pub.MAD, api.changes)
