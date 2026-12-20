"""Bounded parser for the qualified annual UCDP GED 26.1 CSV archive."""
from collections import Counter
import csv
from contextlib import contextmanager
from datetime import date, timedelta
import io
import re
import zipfile

from .weekly_evidence import WeeklyMeasurement

MEMBER = "GEDEvent_v26_1.csv"
COMPRESSED_LIMIT = 100_000_000
EXPANDED_LIMIT = 500_000_000
QUALIFIED_ROWS = 417_968
FIRST = date(2023, 1, 2)
END = date(2025, 12, 29)
FIELDS = tuple("""id relid year active_year code_status type_of_violence conflict_dset_id conflict_new_id conflict_name dyad_dset_id dyad_new_id dyad_name side_a_dset_id side_a_new_id side_a side_b_dset_id side_b_new_id side_b number_of_sources source_article source_office source_date source_headline source_original where_prec where_coordinates where_description adm_1 adm_2 latitude longitude geom_wkt priogrid_gid country country_id region event_clarity date_prec date_start date_end deaths_a deaths_b deaths_civilians deaths_unknown best high low gwnoa gwnob""".split())
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2} 00:00:00\.000\Z")
_YEARS = {str(y) for y in range(1989, 2026)}
_ID = re.compile(r"[1-9][0-9]*\Z")


def _day(value):
    if not isinstance(value, str) or _DATE.fullmatch(value) is None:
        raise ValueError("invalid event date")
    return date.fromisoformat(value[:10])


@contextmanager
def _csv_limit():
    previous = csv.field_size_limit(2_000_000)
    try:
        yield
    finally:
        csv.field_size_limit(previous)


def _parse(data, *, expected_rows, expected_years):
    """Parse a complete release; smaller expected sets are test-only inputs."""
    if not isinstance(data, bytes) or len(data) > COMPRESSED_LIMIT:
        raise ValueError("invalid compressed size")
    ids, years = set(), set()
    contained, cross = Counter(), Counter()
    count = 0
    try:
        with _csv_limit(), zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) != 1:
                raise ValueError("archive must contain exactly one member")
            member = entries[0]
            if (member.filename != MEMBER or member.is_dir() or member.flag_bits & 1
                    or member.file_size > EXPANDED_LIMIT or member.compress_size > COMPRESSED_LIMIT):
                raise ValueError("invalid archive member")
            with archive.open(member) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as text:
                reader = csv.DictReader(text, strict=True)
                if tuple(reader.fieldnames or ()) != FIELDS:
                    raise ValueError("unexpected CSV schema")
                for row in reader:
                    count += 1
                    if count > expected_rows or None in row or any(value is None for value in row.values()):
                        raise ValueError("invalid row or row count")
                    identifier = row["id"]
                    if not _ID.fullmatch(identifier) or identifier in ids:
                        raise ValueError("invalid or duplicate event ID")
                    ids.add(identifier)
                    if row["year"] not in _YEARS or row["type_of_violence"] not in ("1", "2", "3") or row["date_prec"] not in ("1", "2", "3", "4", "5"):
                        raise ValueError("invalid event classification")
                    year = int(row["year"])
                    first, last = _day(row["date_start"]), _day(row["date_end"])
                    if first.year != year or last.year > 2025 or first > last or (row["date_prec"] == "1" and first != last):
                        raise ValueError("invalid event interval")
                    years.add(year)
                    if first >= END or last < FIRST:
                        continue
                    a = first - timedelta(days=first.weekday())
                    b = last - timedelta(days=last.weekday())
                    if a == b:
                        contained[a] += 1
                    else:
                        week = max(FIRST, a)
                        while week < END and week <= b:
                            cross[week] += 1
                            week += timedelta(days=7)
        if count != expected_rows or years != expected_years:
            raise ValueError("incomplete release")
    except (zipfile.BadZipFile, zipfile.LargeZipFile, UnicodeError, csv.Error, EOFError, OSError, RuntimeError, OverflowError) as exc:
        raise ValueError("invalid archive") from exc
    weeks = []
    for index in range(156):
        week = FIRST + timedelta(weeks=index)
        n, uncertain = contained[week], cross[week]
        total = n + uncertain
        eligible = n * 5 >= total * 4
        weeks.append(WeeklyMeasurement(week, n if eligible else None, total, n,
                                      None if eligible else "temporal_coverage_below_80_percent",
                                      FIRST, END, (("contained", n), ("cross_week_overlap_count", uncertain))))
    return tuple(weeks), None


def parse_weekly(data):
    """Return 156 weekly measurements and no embedded receipt time.

    Only the qualified full v26.1 archive is accepted. Receipt time belongs to
    the Store record. A matching row count is a qualified observed invariant,
    not an independently published UCDP total.
    """
    return _parse(data, expected_rows=QUALIFIED_ROWS, expected_years=set(range(1989, 2026)))


def valid_schema(data):
    """Return whether bytes satisfy the complete qualified release contract."""
    try:
        parse_weekly(data)
        return True
    except (ValueError, TypeError):
        return False
