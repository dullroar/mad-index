from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import json
from pathlib import Path
import unittest

from mad_index.config import canonical_hash
from mad_index.normalize.weekly import Weekly
from mad_index.score.baseline import build_reference
from mad_index.score.composite import arithmetic_summary, score
from mad_index.score.trend import summarize


class CompositeTests(unittest.TestCase):
    def setUp(self):
        self.method = json.loads(Path("methodology/experimental-2.yaml").read_text())
        self.cfg = canonical_hash(self.method)
        self.start = date(2023, 1, 2)
        self.refs = {}
        for metric in ("CYB-01", "FIN-01"):
            weeks = [self.week(metric, i, i) for i in range(5)]
            self.refs[metric] = build_reference(weeks, method=self.method, metric=metric, synthetic_test=True,
                                                test_period=(self.start, self.start + timedelta(weeks=5)))

    def week(self, metric, index, value):
        start = self.start + timedelta(weeks=index)
        return Weekly(metric, start, start + timedelta(days=7), datetime.combine(start + timedelta(days=11), datetime.min.time(), timezone.utc) + timedelta(hours=18),
                      "retrospective", "cve-count" if metric == "CYB-01" else "fsi-index", value,
                      "missing" if value is None else "valid", "missing_input" if value is None else None,
                      None, 0, 1, "b" * 64, self.cfg, "1", None if metric == "CYB-01" else self.method["calendar"]["id"],
                      (), datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2025, 12, 31, tzinfo=timezone.utc) if metric == "CYB-01" else None, "current", (), None, None)

    def edition(self, i, cyb, fin):
        return score(self.method, [self.week("CYB-01", i, cyb), self.week("FIN-01", i, fin)], self.refs, synthetic_test=True)

    def test_incomplete_and_full(self):
        result = self.edition(6, 4, None)
        self.assertEqual(result.domains[0].percentile, 90)
        self.assertEqual((result.value, result.lower, result.upper), (None, Fraction(45), Fraction(95)))
        self.assertEqual((result.coverage, result.breadth, result.concurrence), (1, 1, "N/A"))
        self.assertEqual(self.edition(6, None, None).upper, 100)
        self.assertEqual(self.edition(6, 4, 4).value, 90)
        self.assertEqual((result.domains[0].baseline_count, result.domains[0].baseline_median), (5, 2))

    def test_generic_six_and_bounds(self):
        result = arithmetic_summary([80], 2)
        self.assertEqual((result["value"], result["lower"], result["upper"]), (None, 40, 90))
        self.assertEqual(arithmetic_summary([90, 90, 90], 6)["concurrence"], "true")
        self.assertEqual(arithmetic_summary([90, 89], 6)["concurrence"], "unknown")
        self.assertEqual(arithmetic_summary([90, 90, 0, 0, 0, 0], 6)["concurrence"], "false")

    def test_mismatch_and_missing_reference(self):
        w = self.week("CYB-01", 6, 1)
        with self.assertRaises(ValueError):
            score(self.method, [replace(w, config_hash="c" * 64), self.week("FIN-01", 6, 1)], self.refs, synthetic_test=True)
        with self.assertRaises(ValueError):
            score(self.method, [w, self.week("FIN-01", 6, 1)], self.refs)
        result = score(self.method, [w, self.week("FIN-01", 6, 1)], dict(self.refs, **{"CYB-01": None}), synthetic_test=True)
        self.assertEqual(result.domains[0].reason, "missing_reference")

    def test_trend_gaps_and_method_identity(self):
        history = [self.edition(i, i % 5, i % 5) for i in range(6, 10)]
        self.assertIsNotNone(summarize(history)["four_week_mean"])
        self.assertIsNotNone(summarize(history)["domains"]["CYB-01"]["four_week_mean"])
        gap = summarize([history[0], history[2], history[3]])
        self.assertIsNone(gap["four_week_mean"])
        gap = summarize([history[0], history[3]])
        self.assertEqual(gap["gap_weeks"], 2)
        changed = replace(history[2], config_hash="c" * 64)
        self.assertIsNone(summarize([history[0], history[1], changed, history[3]])["four_week_mean"])


if __name__ == "__main__":
    unittest.main()
