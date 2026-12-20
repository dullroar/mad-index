"""Parse the qualified, retrospective STB system-dwell page bundle."""
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction

from .weekly_evidence import WeeklyMeasurement, read_pages

ENDPOINT = "https://opendata.stb.gov/api/explore/v2.1/catalog/datasets/ep724-public-data/records"
FIELDS = "railroad_mark,measure_name_analytics,sub_measure,sub_measure_analytics,fact_value,fact_value_analytics,report_period_start_date_analytics,report_period_end_date_analytics,data_element_num,measure_confidentiality,measure_scale,measure_units"
WHERE = ('measure_name_analytics="average_terminal_dwell_time" AND data_element_num=2 AND sub_measure_analytics="System" AND (railroad_mark="BNSF" OR railroad_mark="CSXT" OR railroad_mark="NS" OR railroad_mark="UP")' " AND report_period_end_date_analytics>=date'2023-01-06' AND report_period_end_date_analytics<date'2025-12-27'")
CARRIERS = ("BNSF", "CSXT", "NS", "UP")
FIELDS_SET = set(FIELDS.split(","))


def _day(value):
    if not isinstance(value, str):
        raise ValueError("invalid date")
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("noncanonical date")
    return parsed


def _number(value, *, text=False):
    if (text and not isinstance(value, str)) or (not text and type(value) not in (int, Decimal)):
        raise ValueError("invalid dwell value")
    try:
        result = Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("invalid dwell value") from exc
    if not result.is_finite() or result < 0:
        raise ValueError("invalid dwell value")
    return result


def parse_weekly(data):
    return parse_period(data, date(2023, 1, 2), date(2025, 12, 29), label_prefix="reference")


def parse_period(data, start: date, end: date, *, label_prefix: str):
    """Parse a bounded Monday-to-Monday period from complete original pages."""
    if (type(start) is not date or type(end) is not date or start.weekday() != 0 or end.weekday() != 0
            or start >= end or (end - start).days > 156 * 7 or not isinstance(label_prefix, str) or not label_prefix):
        raise ValueError("invalid period")
    weeks = (end - start).days // 7
    first = start + timedelta(days=4)
    limit_end = end - timedelta(days=2)
    fixed = WHERE.split(" AND report_period_end_date_analytics>=date'")[0]
    where = fixed + f" AND report_period_end_date_analytics>=date'{first.isoformat()}' AND report_period_end_date_analytics<date'{limit_end.isoformat()}'"
    offsets = range(0, ((weeks * 4 + 99) // 100) * 100, 100)
    pages = read_pages(data, "stb_rail", byte_cap=5_000_000, page_cap=7)
    if set(pages) != {f"{label_prefix}-{n}" for n in offsets}:
        raise ValueError("incomplete reference pages")
    rows = []
    total = None
    for offset in offsets:
        page = pages[f"{label_prefix}-{offset}"]
        expected = {"select": FIELDS, "where": where, "order_by": "report_period_end_date_analytics ASC,railroad_mark ASC", "limit": 100, "offset": offset}
        if page.endpoint != ENDPOINT or page.params != expected or any(type(page.params[k]) is not int for k in ("limit", "offset")):
            raise ValueError("invalid query")
        response = page.data
        if set(response) != {"total_count", "results"} or type(response["total_count"]) is not int or not 0 <= response["total_count"] <= weeks * 4 or not isinstance(response["results"], list):
            raise ValueError("invalid response")
        if total is None:
            total = response["total_count"]
        if total != response["total_count"] or len(response["results"]) != max(0, min(100, total - offset)):
            raise ValueError("incomplete pages")
        rows.extend(response["results"])
    by_week = {}
    previous = None
    for row in rows:
        if not isinstance(row, dict) or set(row) != FIELDS_SET:
            raise ValueError("invalid row")
        carrier = row["railroad_mark"]
        row_start, row_end = _day(row["report_period_start_date_analytics"]), _day(row["report_period_end_date_analytics"])
        if (carrier not in CARRIERS or row_end < first or row_end >= limit_end or row_end.weekday() != 4 or row_end - row_start != timedelta(days=6)
                or row["measure_name_analytics"] != "average_terminal_dwell_time" or row["sub_measure_analytics"] != "System"
                or row["sub_measure"] != "System"
                or type(row["data_element_num"]) is not int or row["data_element_num"] != 2
                or type(row["measure_scale"]) not in (int, Decimal) or row["measure_scale"] != 1
                or not isinstance(row["measure_units"], str) or row["measure_units"].casefold() != "hours"
                or not isinstance(row["measure_confidentiality"], str) or row["measure_confidentiality"].casefold() != "public"):
            raise ValueError("invalid system dwell row")
        value = _number(row["fact_value"], text=True)
        if value != _number(row["fact_value_analytics"]):
            raise ValueError("dwell text differs from numeric value")
        key = (row_end, carrier)
        if previous is not None and key <= previous:
            raise ValueError("duplicate or unordered row")
        previous = key
        by_week.setdefault(row_end, {})[carrier] = value
    result = []
    for index in range(weeks):
        friday = first + timedelta(weeks=index)
        values = by_week.get(friday, {})
        complete = len(values) == 4
        mean = sum((Fraction(v) for v in values.values()), Fraction()) / 4 if complete else None
        result.append(WeeklyMeasurement(friday - timedelta(days=4), mean, 4, len(values), None if complete else "missing_carriers", friday - timedelta(days=6), friday + timedelta(days=1), tuple((c, int(c in values)) for c in CARRIERS)))
    return tuple(result), max(p.receipt_utc for p in pages.values())


def valid_schema(data):
    try:
        parse_weekly(data)
        return True
    except (ValueError, TypeError, KeyError, OverflowError):
        return False
