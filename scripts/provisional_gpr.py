"""Run me when: I compare local provisional daily GPR weekly means.

This offline retrospective adapter does not establish cutoff availability.
Install xlrd==2.0.2 in an isolated environment before reading a workbook.
"""
import argparse
from datetime import date, timedelta
from fractions import Fraction
import json
import math
from pathlib import Path
import re

REFERENCE = (date(2023, 1, 2), date(2025, 12, 29))
HOLDOUT = (date(2026, 1, 5), date(2026, 12, 14))
MAX_BYTES = 12_000_000
HEADERS = ("DAY", "N10D", "GPRD", "GPRD_ACT", "GPRD_THREAT", "date", "GPRD_MA30", "GPRD_MA7", "event", "var_name", "var_label")


def parse_rows(rows):
    """Validate a qualified worksheet and preserve each binary64 value exactly.

    Rows with a blank DAY and GPRD are metadata, not observations. A blank
    GPRD on a dated row is an explicit missing observation.
    """
    rows = iter(rows)
    try:
        header = tuple(next(rows))
    except StopIteration as exc:
        raise ValueError("empty worksheet") from exc
    if header != HEADERS:
        raise ValueError("unexpected workbook header")
    days = {}
    for row in rows:
        if len(row) != len(header):
            raise ValueError("unexpected row width")
        raw_day, raw_value = row[0], row[2]
        if raw_day == "" and raw_value == "":
            continue
        if not isinstance(raw_day, str) or not re.fullmatch(r"[0-9]{8}", raw_day):
            raise ValueError("invalid DAY")
        try:
            day = date(int(raw_day[:4]), int(raw_day[4:6]), int(raw_day[6:]))
        except ValueError as exc:
            raise ValueError("invalid DAY") from exc
        if raw_value != "" and (type(raw_value) not in (float, int) or not math.isfinite(raw_value) or raw_value < 0):
            raise ValueError("invalid GPRD")
        if day in days:
            raise ValueError("duplicate DAY")
        days[day] = None if raw_value == "" else Fraction(raw_value)
    if not days:
        raise ValueError("no observations")
    return days


def parse_xls(data):
    """Read the one-sheet legacy XLS using an explicitly pinned xlrd."""
    if not isinstance(data, bytes) or not 0 < len(data) <= MAX_BYTES:
        raise ValueError("invalid workbook size")
    try:
        import xlrd
    except ImportError as exc:
        raise ValueError("xlrd==2.0.2 is required in an isolated environment") from exc
    if xlrd.__version__ != "2.0.2":
        raise ValueError("xlrd version must be 2.0.2")
    try:
        book = xlrd.open_workbook(file_contents=data, on_demand=True)
        if book.nsheets != 1:
            raise ValueError("expected exactly one worksheet")
        sheet = book.sheet_by_index(0)
        if sheet.name != "Sheet1" or not 2 <= sheet.nrows <= 100_000 or sheet.ncols != len(HEADERS):
            raise ValueError("invalid worksheet dimensions")
        rows = []
        for i in range(sheet.nrows):
            cells = sheet.row(i)
            if i and (cells[0].ctype not in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK, xlrd.XL_CELL_TEXT)
                      or cells[2].ctype not in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK, xlrd.XL_CELL_NUMBER)
                      or any(cells[j].ctype not in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK, xlrd.XL_CELL_TEXT) for j in (9, 10))):
                raise ValueError("unexpected DAY or GPRD cell type")
            rows.append([cell.value for cell in cells])
        return parse_rows(rows)
    except (ValueError, TypeError, IndexError, xlrd.biffh.XLRDError) as exc:
        raise ValueError("invalid GPR workbook") from exc


def weekly(days, start, end):
    """Return exact means only for complete Monday-to-Sunday weeks."""
    if (type(start) is not date or type(end) is not date or start.weekday()
            or end.weekday() or start >= end or (end - start).days > 1092):
        raise ValueError("invalid week range")
    if not isinstance(days, dict) or any(type(d) is not date or (v is not None and (not isinstance(v, Fraction) or v < 0)) for d, v in days.items()):
        raise ValueError("invalid daily observations")
    result = []
    while start < end:
        dates = [start + timedelta(days=i) for i in range(7)]
        missing = [d.isoformat() for d in dates if days.get(d) is None]
        value = None if missing else sum((days[d] for d in dates), Fraction()) / 7
        result.append({"week_start": start.isoformat(), "value": None if value is None else
                       {"numerator": value.numerator, "denominator": value.denominator},
                       "expected_count": 7, "valid_count": 7 - len(missing),
                       "missing_dates": missing, "reason": "missing_days" if missing else None})
        start += timedelta(days=7)
    return tuple(result)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--period", choices=("reference", "holdout"), required=True)
    parser.add_argument("--file", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        days = parse_xls(args.file.read_bytes())
        start, end = REFERENCE if args.period == "reference" else HOLDOUT
        print(json.dumps({"period": args.period, "vintage": "retrospective_unqualified_as_of",
                          "weeks": weekly(days, start, end)}, sort_keys=True))
        return 0
    except (OSError, ValueError) as exc:
        parser.exit(2, f"invalid input: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
