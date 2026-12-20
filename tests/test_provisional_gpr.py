"""Synthetic validation for the offline provisional GPR adapter."""
from datetime import date, timedelta
from fractions import Fraction
import math
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import provisional_gpr as gpr


def row(day, value):
    return [day, 0, value, 0, 0, 0, 0, 0, "", "", ""]


class ProvisionalGprTests(unittest.TestCase):
    def test_exact_mean_and_missing_dates(self):
        start = date(2023, 1, 2)
        rows = [gpr.HEADERS] + [row((start + timedelta(days=i)).strftime("%Y%m%d"), 0.1 + i) for i in range(7)]
        days = gpr.parse_rows(rows)
        result = gpr.weekly(days, start, start + timedelta(days=7))[0]
        exact = sum((Fraction(0.1 + i) for i in range(7)), Fraction()) / 7
        self.assertEqual(result["value"], {"numerator": exact.numerator, "denominator": exact.denominator})
        self.assertEqual(result["valid_count"], 7)
        del days[start + timedelta(days=2)]
        result = gpr.weekly(days, start, start + timedelta(days=7))[0]
        self.assertIsNone(result["value"])
        self.assertEqual(result["missing_dates"], ["2023-01-04"])
        self.assertEqual(result["valid_count"], 6)

    def test_invalid_source_rows(self):
        good = row("20230102", 1.0)
        for bad in (row("20230230", 1), row("20230102", -1), row("20230102", math.nan),
                    row("20230102", math.inf), row("20230102", True), row("", 1),
                    row(20230102, 1), good[:-1]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                gpr.parse_rows([gpr.HEADERS, bad])
        with self.assertRaises(ValueError):
            gpr.parse_rows([gpr.HEADERS, good, good])
        with self.assertRaises(ValueError):
            gpr.parse_rows([["unexpected"] * 9, good])

    def test_metadata_and_fixed_periods(self):
        days = gpr.parse_rows([gpr.HEADERS, row("20230102", 0.0), row("20230103", ""), row("", "")])
        self.assertEqual(days[date(2023, 1, 2)], 0)
        self.assertIsNone(days[date(2023, 1, 3)])
        self.assertEqual(len(gpr.weekly(days, *gpr.REFERENCE)), 156)
        self.assertEqual(len(gpr.weekly(days, *gpr.HOLDOUT)), 49)
        with self.assertRaises(ValueError):
            gpr.weekly(days, date(2023, 1, 3), date(2023, 1, 9))

    def test_workbook_envelope_and_cell_types(self):
        def cell(value, ctype):
            return SimpleNamespace(value=value, ctype=ctype)
        headers = [cell(value, 1) for value in gpr.HEADERS]
        values = [cell(value, 1 if isinstance(value, str) else 2) for value in row("20230102", 1.5)]
        sheet = SimpleNamespace(name="Sheet1", nrows=2, ncols=11, row=lambda i: [headers, values][i])
        book = SimpleNamespace(nsheets=1, sheet_by_index=lambda _: sheet)
        fake = SimpleNamespace(__version__="2.0.2", XL_CELL_EMPTY=0, XL_CELL_TEXT=1,
                               XL_CELL_NUMBER=2, XL_CELL_BLANK=6,
                               biffh=SimpleNamespace(XLRDError=RuntimeError),
                               open_workbook=lambda **_: book)
        with patch.dict(sys.modules, {"xlrd": fake}):
            self.assertEqual(gpr.parse_xls(b"synthetic")[date(2023, 1, 2)], Fraction(3, 2))
            values[2].ctype = 5  # Excel error cell; its code is not a value.
            with self.assertRaises(ValueError):
                gpr.parse_xls(b"synthetic")
            book.nsheets = 2
            with self.assertRaises(ValueError):
                gpr.parse_xls(b"synthetic")
            fake.__version__ = "1.2.0"
            with self.assertRaises(ValueError):
                gpr.parse_xls(b"synthetic")


if __name__ == "__main__":
    unittest.main()
