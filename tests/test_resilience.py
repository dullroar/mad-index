"""Synthetic checks for the private resilience study."""
import hashlib
import io
import json
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mad_index.collect import air, critical
from mad_index.resilience import DOMAINS, MIRROR, audit_network, google_events, ranked_events, summarize


class Resilience(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 1, 5, tzinfo=timezone.utc)
        self.components = {key: dict(rank=50, reason=None, evidence={}, week=self.start.date(),
                                     cutoff=self.start + timedelta(days=11)) for key in DOMAINS}
        self.cyber = self.components["CYB-01"]
        self.other = dict(source=MIRROR[0], reference=MIRROR[1], rank=100, eligible=True,
                          week=self.cyber["week"], available_at=self.start + timedelta(days=9),
                          next_push=self.start + timedelta(days=12))

    def test_partial_and_blind(self):
        self.cyber.update(rank=None, reason="collector_failure")
        self.components["LOG-STB-01"].update(rank=None, reason="csxt_completeness_unverified")
        for key in ("FIN-01", "NET-BGP-VIS-01", "GEO-GPR-01"):
            self.components[key]["rank"] = 90
        result = summarize(self.components)
        self.assertEqual((None, Fraction(320, 6), Fraction(520, 6), 3, 90),
                         tuple(result[k] for k in ("value", "lower", "upper", "breadth", "peak")))
        self.assertTrue(result["concurrence_partial"])
        for item in self.components.values():
            item.update(rank=None, reason="provider_unavailable")
        result = summarize(self.components)
        self.assertEqual(("blind", 0, 100, None, []),
                         tuple(result[k] for k in ("observability", "lower", "upper", "peak", "leaders")))

    def test_mirror_is_fenced(self):
        def evaluate(**changes):
            return summarize(self.components, {"CYB-01": dict(self.other, **changes)})
        self.assertEqual(50, evaluate()["value"])
        self.cyber.update(rank=None, reason="collector_failure")
        self.assertEqual(Fraction(350, 6), evaluate()["value"])
        self.assertEqual("degraded", evaluate()["observability"])
        for case in (dict(available_at=self.cyber["cutoff"]), dict(next_push=self.cyber["cutoff"]),
                     dict(source="another"), dict(reference="changed"), dict(eligible=False),
                     dict(week=date(2026, 1, 12)), dict(rank=True), dict(rank=101)):
            with self.subTest(case=case):
                self.assertIsNone(evaluate(**case)["value"])
        self.cyber.update(reason="unverified")
        self.assertIsNone(evaluate()["value"])

    def test_partial_data_remains_visible(self):
        self.cyber.update(rank=100)
        self.components["NET-BGP-VIS-01"]["evidence"] = dict(valid_count=815, expected_count=840)
        r = summarize(self.components)
        self.assertEqual((6, ["Cyber"], "degraded"), (r["coverage"], r["leaders"], r["observability"]))
        self.assertIn("815/840", r["flags"][0])

    def test_lost_baseline_and_sustained_drop(self):
        from types import SimpleNamespace
        values = [100] * (6 * 2016)
        values[4*2016-12*30:4*2016] = [None] * (12*30)
        values[5*2016:] = [90] * 2016
        panel = [dict(entityCode=code, values=values) for code in ("CA", "DE", "JP", "BR", "KE")]
        page = SimpleNamespace(params={"from": (self.start-timedelta(weeks=4)).timestamp()},
                               data={"data": [panel]})
        with patch("mad_index.resilience.read_pages", return_value={"test": page}):
            weeks = audit_network(b"", self.start.date(), self.start.date()+timedelta(weeks=2))
        self.assertEqual(0, weeks["2026-01-05"]["missing"])
        self.assertGreater(weeks["2026-01-05"]["baseline"], 0)
        # A persistent 10% loss stops triggering when the rolling median adapts.
        self.assertEqual(84*5, weeks["2026-01-12"]["drop10"])

    def test_outages(self):
        row = dict(provider="Microsoft", incident="A", source="https://example.org/",
                   start="2026-01-05T00:00:00Z", end="2026-01-05T01:00:00Z",
                   scope="broad", multiple=True, outage=True)
        regional = dict(row, provider="AWS", scope="regional", end="2026-01-07T00:00:00Z")
        short = dict(row, provider="Cloudflare", end="2026-01-05T00:59:00Z")
        self.assertEqual([1, 2, 3], [x["tier"] for x in ranked_events([short, regional, row, row])])
        with self.assertRaises(ValueError):
            ranked_events([row, dict(row, scope="regional")])
        with self.assertRaises(ValueError):
            ranked_events([dict(row, end=row["start"])])
        self.assertEqual([], list(google_events([dict(status_impact="SERVICE_INFORMATION")])))


class Aggregates(unittest.TestCase):
    def test_cvss(self):
        def score(version, n):
            return dict(cvssData=dict(version=version, baseScore=Decimal(n)), source="example", type="Primary")
        metrics = dict(cvssMetricV31=[score("3.1", "9.0")])
        record = dict(id="a", published="2026-01-05T00:00:00Z", vulnStatus="Analyzed", metrics=metrics)
        records = [record, dict(record, id="b", metrics={}),
                   dict(record, id="c", metrics=dict(metrics, cvssMetricV40=[score("4.0", "8.9")])),
                   dict(record, id="d", vulnStatus="Rejected"),
                   dict(record, id="e", published="2026-01-12T00:00:00")]
        def week(rows):
            return critical.aggregate(rows, date(2026, 1, 5), date(2026, 1, 12))["2026-01-05"]
        self.assertEqual((3, 2, 1, 1), tuple(week(records)[k] for k in ("published", "rated", "unrated", "critical")))
        self.assertIsNone(week([records[1]])["critical"])
        with self.assertRaises(ValueError):
            week([record, record])
        with self.assertRaises(ValueError):
            critical.rating(dict(cvssMetricV31=[score("3.1", "11")]))

    def test_feed_integrity(self):
        rows = [{"cve": {"n": 1, "data": "x" * 300000}}, {"cve": {"n": 2}}]
        raw = json.dumps(dict(format="NVD_CVE", version="2.0", resultsPerPage=2, totalResults=2,
                              startIndex=0, vulnerabilities=rows)).encode()
        meta = {"size": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        self.assertEqual([1, 2], [r["n"] for r in critical._records(io.BytesIO(raw), meta)])
        with self.assertRaises(ValueError):
            list(critical._records(io.BytesIO(raw[:-1]), meta))
        with self.assertRaises(ValueError):
            list(critical._records(io.BytesIO(raw), dict(meta, sha256="wrong")))

    def test_air_denominators(self):
        csv = ("FlightDate,Flights,Cancelled,Diverted,ArrDel15\n"
               "2026-10-05,1,1,0,\n2026-10-06,1,0,1,\n2026-10-06,1,0,0,1\n"
               "2026-10-07,1,0,0,0\n2026-10-08,1,0,0,\n")
        w = air.weekly(io.StringIO(csv), 2026, 10)["2026-10-05"]
        self.assertEqual((4, 5, 1, 1, 2, 1, 1), tuple(w[k] for k in
            ("days", "scheduled", "cancelled", "diverted", "arrivals", "delayed", "unknown")))
        with self.assertRaises(ValueError):
            air.weekly(io.StringIO(csv.replace(",1,1,0,", ",1,1,1,")), 2026, 10)
