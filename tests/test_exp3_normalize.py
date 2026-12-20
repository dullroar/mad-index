"""Synthetic Store-backed GFZ weekly normalization."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest

from mad_index.collect.gfz_kp import valid_schema
from mad_index.normalize.records import Selection, changes, load_snapshot, select_snapshot
from mad_index.normalize.weekly import aggregate
from mad_index.registry import load_registry
from mad_index.store import Store

UTC = timezone.utc
HASH = "a" * 64
START = datetime(2025, 1, 6, tzinfo=UTC)
SEEN = datetime(2025, 2, 1, tzinfo=UTC)


def payload(values, statuses=None):
    return json.dumps({"meta": {"source": "GFZ Potsdam", "license": "CC BY 4.0"},
                       "datetime": [(START + timedelta(hours=3*i)).strftime("%Y-%m-%dT%H:%M:%SZ") for i in range(len(values))],
                       "Kp": values, "status": statuses or ["def"] * len(values)}).encode()


class KpNormalizeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.temp.name) / "blobs", Path(self.temp.name) / "history.sqlite")
        self.source = next(x for x in load_registry("sources/experimental-3.yaml")["sources"] if x["source_id"] == "gfz_kp")

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def snapshot(self, values, statuses=None, seen=SEEN):
        rid = self.store.record(self.source, payload(values, statuses), run_id="synthetic", source_version="1", config_hash=HASH,
                                retrieved_at=seen, source_release_at=None, schema="1", validator=valid_schema,
                                request="https://example.org/")
        return load_snapshot(self.store, self.source, rid, vintage="retrospective")

    def calc(self, snapshot):
        selection = select_snapshot([snapshot], source_id="gfz_kp", config_hash=HASH, vintage="retrospective")
        return aggregate(selection, "HAZ-KP-01", START.date(), evaluated_at=SEEN + timedelta(days=1), config_hash=HASH)

    def test_complete_threshold_zero_and_boundary(self):
        snap = self.snapshot([6.667, 7, 9] + [0] * 53 + [9])
        self.assertEqual((self.calc(snap).value, self.calc(snap).valid_count), (6, 56))
        self.assertEqual(self.calc(self.snapshot([0]*56)).value, 0)
        self.assertEqual(snap.observations[0].source_key, "2025-01-06T00:00:00Z")

    def test_ineligible_and_missing_slots(self):
        snap = self.snapshot([None, -1, 8] + [0] * 53, ["def", "def", "pre"] + ["def"]*53)
        result = self.calc(snap)
        self.assertEqual((result.value, result.expected_count, result.valid_count, result.missing_dates), (None, 56, 53, (date(2025, 1, 6),)))
        self.assertEqual(self.calc(self.snapshot([0]*55)).valid_count, 55)

    def test_revisions_asof_and_provenance(self):
        old = self.snapshot([8] + [0]*55, ["pre"] + ["def"]*55)
        new = self.snapshot([8] + [0]*55, seen=SEEN+timedelta(hours=1))
        self.assertEqual(changes(old, new)[0].change, "revised")
        missing = self.snapshot([None]+[0]*55, seen=SEEN+timedelta(hours=2))
        self.assertEqual(changes(new, missing)[0].change, "revised")
        chosen = select_snapshot([old, new], source_id="gfz_kp", config_hash=HASH, vintage="retrospective")
        self.assertEqual(chosen.snapshot, new)
        cutoff = datetime(2025, 1, 17, 18, tzinfo=UTC)
        asof = select_snapshot([], source_id="gfz_kp", config_hash=HASH, vintage="as-of", cutoff=cutoff)
        self.assertEqual(aggregate(asof, "HAZ-KP-01", START.date(), evaluated_at=SEEN, config_hash=HASH).reason, "gfz_as_of_unqualified")
        row = replace(new.observations[0], retrieval_id=999)
        with self.assertRaises(ValueError):
            self.calc(replace(new, observations=(row,) + new.observations[1:]))
        row = replace(new.observations[0], observed_date=date(2025, 1, 7))
        with self.assertRaises(ValueError):
            self.calc(replace(new, observations=(row,) + new.observations[1:]))

    def test_missing_snapshot_and_same_day_future_interval(self):
        missing = Selection(None, "missing", "no_eligible_snapshot", "retrospective", None)
        result = aggregate(missing, "HAZ-KP-01", START.date(), evaluated_at=SEEN, config_hash=HASH)
        self.assertEqual((result.expected_count, result.valid_count), (56, 0))
        self.assertEqual(result.missing_dates, tuple(START.date() + timedelta(days=i) for i in range(7)))
        snap = self.snapshot([0] * 56, seen=datetime(2025, 1, 12, 22, tzinfo=UTC))
        with self.assertRaises(ValueError):
            self.calc(snap)
