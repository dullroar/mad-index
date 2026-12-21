from datetime import timedelta
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

from scripts import dashboard as d, dashboard_publish as pub
from test_dashboard_public import Fake


def fixture(day, grants, n=1, full=False):
    releases = []
    for j in range(n):
        stamp = str(day+timedelta(days=11))
        at = stamp+'T18:00:00Z' if not j else stamp+'T19:00:00Z'
        review = stamp+f'T2{j}:00:00Z'
        areas = dict.fromkeys(d.AREAS)
        provenance = {}
        for key in d.AREAS if full else ('CYB',):
            areas[key] = dict(value=4+j,rank=92,band='high',at=at)
            provenance[key] = dict(eligible=True,reference='T7/1:2023-25',snapshot='a'*64,
                                   timing='Reconstructed' if j else 'By cutoff')
            grants[str(day),key,review] = d.slices.digest([areas[key],provenance[key]])
        releases.append(dict(reviewed=review,areas=areas,provenance=provenance))
    return dict(week=str(day),releases=releases)


class Interim(unittest.TestCase):
    def setUp(self):
        self.grants = {}
        self.first = fixture(d.INTERIM[0],self.grants)
        self.last = fixture(d.INTERIM[-1],self.grants,2)

    def test_bounds_and_revision(self):
        original = (d.SOURCE/'trial.json').read_bytes()
        with patch.dict(d.INTERIM_GRANTS,self.grants):
            files = d.build(interim=[self.first,self.last])
            result = json.loads(files['latest.json'])
            doc = result.get('weekly',result)
            self.assertEqual(doc['kind'],'Interim')
            self.assertEqual(doc['cutoff'],'2027-02-26T18:00:00Z')
            self.assertEqual(doc['areas']['CYB']['status'],'Correction')
            self.assertEqual(doc['releases'][0]['areas']['CYB']['value'],4)
            trial = [dict(week='2027-02-22',areas=dict.fromkeys(d.AREAS))]
            self.assertIn(b'Friday edition',d.build(interim=[self.last],trial=trial)['latest.json'])
            for rows in ([self.last,self.first],[self.first]*2,[dict(self.first,week='2027-02-22')],
                         [dict(self.last,week='2026-12-07')]):
                with self.assertRaises(ValueError):
                    d.build(interim=rows)
            release = self.first['releases'][0]
            for bad in [dict(reviewed='2026-12-25T18:00:00Z'),dict(provenance={}),
                        dict(areas=dict.fromkeys(d.AREAS))]:
                with patch.dict(release,bad),self.assertRaises(ValueError):
                    d.build(interim=[self.first])
        self.assertEqual(original,(d.SOURCE/'trial.json').read_bytes())
        self.assertEqual(len(pub.dashboard_trial.FRIDAYS),8)
        with self.assertRaises(ValueError):
            d.build(interim=[self.first])

    def test_publisher_reads_reviewed_interim(self):
        api = Fake()
        api.files[pub.INTERIM] = json.dumps([self.first]).encode()
        with tempfile.TemporaryDirectory() as tmp,patch.dict(d.INTERIM_GRANTS,self.grants):
            now = d.datetime(2026,12,28)
            with self.assertRaises(ValueError):
                pub.refresh(api,Path(tmp),now)
            api.files.update(pub.outputs(version='0123456789abcdef',interim=[self.first]))
            pub.refresh(api,Path(tmp),now)
            self.assertEqual(api.changes,[pub.SITE])

    def test_full_year_size(self):
        interim = [fixture(day,self.grants,full=True) for day in d.INTERIM]
        trial = [dict(week=str(day-timedelta(days=11)),areas={
            k:dict(value=1,rank=92,band='high',at=str(day)+'T18:00:00Z') for k in d.AREAS})
            for day in pub.dashboard_trial.FRIDAYS]
        with patch.dict(d.INTERIM_GRANTS,self.grants):
            outputs=d.build(interim=interim,trial=trial)
            self.assertLess(max(map(len,outputs.values())),500000)
