"""Synthetic original trial records only."""
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.dashboard_trial import FRIDAYS, METRICS, public_weeks


def encoded(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(data):
    return sha256(encoded(data)).hexdigest()


class DashboardTrial(unittest.TestCase):
    cutoff = datetime(2027, 3, 5, 18, tzinfo=timezone.utc)
    now = cutoff + timedelta(minutes=20)
    week = "2027-02-22"

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        runtime = self.root / "runtime"
        runtime.mkdir()
        (self.root / "evidence").mkdir()
        self.path = self.root / "evidence" / (self.week + ".original.json")
        self.ref = runtime / "reference.json"
        base = {str(i): str(i) for i in range(150)}
        refs = dict.fromkeys(METRICS, base)
        self.ref.write_bytes(encoded(refs))
        urls = dict.fromkeys(METRICS, "https://example.org/private")
        seal = dict(files={"reference.json":digest(refs)}, routes={self.week:urls},
                    method="T6/1", decision="private trial approved", fridays=list(map(str, FRIDAYS)),
                    calendar_addendum={"daily":"14:15"})
        (runtime / "seal.json").write_bytes(encoded(seal))
        env = patch.dict(os.environ, MAD_TRIAL_SEAL=digest(seal))
        env.start()
        self.addCleanup(env.stop)
        rows = [dict(area=a, metric=m, role="primary", status="missing", rank=None, value=None)
                for a,m in METRICS.items()]
        rows.append(dict(area="NET", status="No scored measure", rank=None, value=None))
        self.edition = dict(schema="weekly-monitor/1", kind="Private operational trial", method="T6/1",
                            week=self.week, end_exclusive="2027-03-01", edition_id="T6-1-" + self.week,
                            deadline=self.cutoff.isoformat(), target=6, eligible=0,
                            high=0, reference_start="2023-01-02", reference_end_exclusive="2025-12-29",
                            rows=rows, note="private")
        self.doc = dict(edition=self.edition, seal=digest(seal), urls=urls,
                        built_at=(self.now-timedelta(minutes=4)).isoformat(),
                        attempts={a:[] for a in METRICS})

    def observe(self, area, value, rank):
        row = next(r for r in self.edition["rows"] if r["area"] == area)
        row.update(value=str(value), rank=str(rank), status="observed", quality="observed", coverage="Complete week",
                   source_date=str(self.cutoff.date()))
        self.edition["eligible"] += 1
        self.edition["high"] += int(Fraction(rank) >= 90)
        self.doc["attempts"][area].append(dict(id=self.edition["eligible"], status="ok",
            failure=None, selected=True, at=self.cutoff.isoformat(), sha256="a"*64))

    def save(self):
        self.edition.pop("revision_id", None)
        self.edition["revision_id"] = digest(self.edition)
        self.path.write_bytes(encoded(self.doc))

    def test_calendar_and_missing_builds(self):
        with self.assertRaises(ValueError):
            public_weeks(self.root, self.now.replace(tzinfo=None))
        self.assertEqual(public_weeks(self.root, self.cutoff-timedelta(seconds=1)), [])
        self.assertEqual(public_weeks(self.root, self.now-timedelta(seconds=1)), [])
        self.assertEqual(public_weeks(self.root, self.now), [dict(week=self.week,areas=dict.fromkeys(METRICS))])
        self.assertEqual(len(public_weeks(self.root,self.now+timedelta(weeks=11))), 8)

    def test_projection(self):
        self.observe("CYB", 135, "271/3")
        self.observe("GEO", 127, "85")
        self.observe("FIN", "-201/200", "0")
        self.observe("LOG", "26901/200", "90")
        self.save()
        actual, = public_weeks(self.root,self.now.astimezone(timezone(timedelta(hours=-7))))
        at = "2027-03-05T18:00:00Z"
        self.assertEqual(actual, dict(week=self.week, areas=dict(
            CYB=dict(value=135,rank=90.33,band="high",at=at),
            GEO=dict(value=127,rank=85,band="watch",at=at),
            FIN=dict(value=-1.01,rank=0,band="other",at=at),
            LOG=dict(value=134.51,rank=90,band="high",at=at), HAZ=None, ENE=None)))

    def test_seal_and_reference(self):
        with patch.dict(os.environ, MAD_TRIAL_SEAL="0"*64), self.assertRaises(ValueError):
            public_weeks(self.root, self.now)
        self.ref.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            public_weeks(self.root,self.now)

    def test_wrong_identity_or_deadline(self):
        for target, field, value in ((self.doc,"seal","a"*64), (self.edition,"week","2027-03-01"),
                                     (self.edition,"method","T7/1"), (self.edition,"deadline",self.now.isoformat()),
                                     (self.edition,"end_exclusive","2027-03-02"),
                                     (self.doc,"built_at",self.cutoff.isoformat())):
            with self.subTest(field=field):
                old, target[field] = target[field], value
                self.save()
                with self.assertRaises(ValueError):
                    public_weeks(self.root,self.now)
                target[field] = old

    def test_missing_or_late_proof(self):
        self.observe("CYB",135,"271/3")
        proof = self.doc["attempts"]["CYB"][0]
        for field, value in (("selected",False), ("at",self.now.isoformat()), ("status","failed"),
                             ("sha256",""), ("at","2027-02-26T17:15:00Z")):
            old, proof[field] = proof[field], value
            self.save()
            with self.assertRaises(ValueError):
                public_weeks(self.root,self.now)
            proof[field] = old

    def test_changed_edition_and_wrong_rank(self):
        self.observe("CYB",135,"90")
        self.save()
        with self.assertRaises(ValueError):
            public_weeks(self.root,self.now)
        self.edition["rows"][1]["rank"] = "271/3"
        self.path.write_bytes(encoded(self.doc))
        with self.assertRaises(ValueError):
            public_weeks(self.root,self.now)
