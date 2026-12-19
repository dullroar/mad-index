"""Synthetic contract examples; production adapters remain a later step."""
import copy
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mad_index.registry import load_registry, permits_routine_fetch, permits_use


def kev_count(document, start, end):
    """Illustrate required catalog validation and a complete-week count."""
    if not isinstance(document, dict) or not {"title", "catalogVersion", "dateReleased", "count", "vulnerabilities"} <= document.keys():
        return None
    rows = document["vulnerabilities"]
    if not isinstance(rows, list) or not rows or type(document["count"]) is not int or len(rows) != document["count"]:
        return None
    ids = set()
    try:
        released = datetime.fromisoformat(document["dateReleased"].replace("Z", "+00:00"))
        if released.tzinfo is None or released.utcoffset() != timezone.utc.utcoffset(released):
            return None
        for row in rows:
            ident, raw = row["cveID"], row["dateAdded"]
            if not re.fullmatch(r"CVE-\d{4}-\d{4,}", ident) or ident in ids or date.fromisoformat(raw).isoformat() != raw:
                return None
            ids.add(ident)
        return sum(start <= date.fromisoformat(r["dateAdded"]) < end for r in rows)
    except (ValueError, TypeError, KeyError):
        return None


def ofr_mean(rows, sessions):
    """Illustrate exact values and explicit exclusion of non-session dates."""
    if not rows or not sessions:
        return None
    seen = {}
    try:
        for raw, value in rows:
            d = date.fromisoformat(raw)
            if d.isoformat() != raw or d in seen:
                return None
            number = Decimal(value)
            if not number.is_finite():
                return None
            seen[d] = number
        if not sessions <= seen.keys():
            return None
        return sum((Fraction(seen[d]) for d in sessions), Fraction(0)) / len(sessions)
    except (ValueError, TypeError, InvalidOperation):
        return None


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.sources = {x["source_id"]: x for x in load_registry(ROOT / "sources/registry.yaml")["sources"]}

    def test_contract_links_and_local_rights(self):
        for name in ("cisa_kev", "ofr_fsi"):
            source = self.sources[name]
            contract = ROOT / source["documentation"]
            self.assertTrue(contract.is_file())
            text = contract.read_text(encoding="utf-8")
            self.assertIn(name, text)
            self.assertIn("retrospective", text)
            self.assertIn("first-seen", text)
            for use in ("retention", "transformation", "replay"):
                self.assertTrue(permits_use(source, use))
            for use in ("retrieval", "aggregate_publication", "examples", "redistribution", "unknown"):
                self.assertFalse(permits_use(source, use))
            self.assertFalse(permits_routine_fetch(source))
        for name in ("ioda", "gdacs", "imf_portwatch", "acled"):
            self.assertFalse(permits_routine_fetch(self.sources[name]))
            self.assertEqual(self.sources[name]["status"], "candidate")

    def test_kev_complete_zero_and_invalid(self):
        item = {"cveID": "CVE-2024-1234", "dateAdded": "2024-01-02"}
        catalog = {"title": "synthetic", "catalogVersion": "1", "dateReleased": "2024-01-03T00:00:00Z", "count": 1, "vulnerabilities": [item]}
        start, end = date(2024, 1, 8), date(2024, 1, 15)
        self.assertEqual(kev_count(catalog, start, end), 0)
        self.assertIsNone(kev_count({}, start, end))
        for rows, count in (([], 0), ([item, item], 2), ([item], 2), ([dict(item, dateAdded="bad")], 1)):
            bad = copy.deepcopy(catalog)
            bad.update(vulnerabilities=rows, count=count)
            self.assertIsNone(kev_count(bad, start, end))
        catalog["vulnerabilities"][0]["forensicTriage"] = "synthetic"
        self.assertEqual(kev_count(catalog, start, end), 0)

    def test_ofr_sessions_missing_holiday_and_exact_decimal(self):
        sessions = {date(2025, 1, 8), date(2025, 1, 10)}
        rows = [("2025-01-08", "0"), ("2025-01-09", "99"), ("2025-01-10", "0.1234567890123456789012345678")]
        self.assertEqual(ofr_mean(rows, sessions), Fraction(Decimal("0.1234567890123456789012345678")) / 2)
        self.assertIsNone(ofr_mean(rows[:2], sessions))
        self.assertIsNone(ofr_mean([], sessions))
        self.assertIsNone(ofr_mean(rows + [("2025-01-10", "1")], sessions))
        self.assertIsNone(ofr_mean([("2025-01-08", "NaN")], {date(2025, 1, 8)}))
        self.assertEqual(ofr_mean([("2025-01-08", "0")], {date(2025, 1, 8)}), Fraction(0))
        self.assertEqual(ofr_mean([("2025-01-06", "1"), ("2025-01-07", "0"), ("2025-01-08", "0")], {date(2025, 1, 6), date(2025, 1, 7), date(2025, 1, 8)}), Fraction(1, 3))

    def test_cutoff_and_later_revision_are_distinct(self):
        cutoff = datetime.fromisoformat("2026-12-18T18:00:00+00:00")
        first_seen = datetime.fromisoformat("2026-12-19T16:08:43+00:00")
        self.assertGreater(first_seen, cutoff)
        original = {"value": Decimal("1"), "first_seen": cutoff}
        revised = {"value": Decimal("2"), "first_seen": first_seen}
        eligible = [x for x in (original, revised) if x["first_seen"] <= cutoff]
        self.assertEqual(eligible, [original])
