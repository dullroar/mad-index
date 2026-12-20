"""Run me when: I compare provisional UCDP Candidate weekly event counts.

This is a retrospective comparison, not an as-of or completeness claim.
CSV bytes are supplied by the caller; this module performs no network access.

Source: https://ucdp.uu.se/downloads/olddw.html and
https://ucdp.uu.se/downloads/candidateged/ucdp-candidate-codebook1.5.pdf.
CSV names under https://ucdp.uu.se/downloads/candidateged/ are
GEDEvent_v23_01_23_12.csv (19024878 bytes),
GEDEvent_v24_01_24_12.csv (22016705),
GEDEvent_v25_01_25_12.csv (20801238),
GEDEvent_v26_01_26_09.csv (13065779), and GEDEvent_v26_0_10.csv (1963135).
These are HTTP HEAD sizes observed 2026-12-19, not integrity guarantees.
Proposed acquisition: at most five requests, 100 MB, 30 seconds per request,
ten minutes total, and zero dollars. Obtain adjacent releases under a new cap.
UCDP Candidate is CC BY 4.0: https://creativecommons.org/licenses/by/4.0/.
Credit UCDP and Hegre, Croicu, Eck and Hogbladh (2020),
https://doi.org/10.1177/2053168020935257; identify transformations.
"""
from collections import Counter
import csv
from datetime import date, timedelta
import io
import re

from mad_index.collect.ucdp_ged import FIELDS, _csv_limit, _day

REFERENCE = {"23.01.23.12": (date(2023, 1, 1), date(2024, 1, 1)),
             "24.01.24.12": (date(2024, 1, 1), date(2025, 1, 1)),
             "25.01.25.12": (date(2025, 1, 1), date(2026, 1, 1))}
HOLDOUT = {"26.01.26.09": (date(2026, 1, 1), date(2026, 10, 1)),
           "26.0.10": (date(2026, 10, 1), date(2026, 11, 1))}
MAX_BYTES = 30_000_000
_ID = re.compile(r"[1-9][0-9]*\Z")
# The publisher's CSV labels differ in capitalization and wording from the
# codebook captions. This exact roster was checked in all five retained files.
STATUSES = frozenset(("Clear", "Check", "Check type of violence", "Check dyad",
                      "Check deaths", "Check incompatibility", "Check vague or biased source",
                      "Check geography"))
RELEVANT = ("date_start", "date_end", "type_of_violence", "date_prec", "code_status")


def weekly(snapshots, *, start, end, period):
    """Return provisional weekly dictionaries for the fixed reference or holdout.

    snapshots maps every fixed release ID to its complete CSV bytes or None.
    The caller must authenticate retained bytes and receipt provenance. Source
    coverage is nominal, not evidence of event completeness or cutoff access.
    Later releases replace earlier records for repeated IDs; changes are exposed
    on every week intersected by either version. Unknown date precision makes
    the intersected week missing. This is not a weekly cutoff claim.
    """
    windows = {"reference": REFERENCE, "holdout": HOLDOUT}.get(period)
    if windows is None or not isinstance(snapshots, dict) or set(snapshots) != set(windows):
        raise ValueError("invalid release roster")
    if not isinstance(start, date) or not isinstance(end, date) or start.weekday() or end.weekday() or end <= start or (end-start).days > 1092:
        raise ValueError("invalid weekly interval")
    ids, revisions = {}, []
    for version, (lo, hi) in windows.items():
        data = snapshots[version]
        if data is None:
            continue
        if not isinstance(data, bytes) or len(data) > MAX_BYTES:
            raise ValueError("invalid source size")
        release_ids = set()
        try:
            with _csv_limit(), io.TextIOWrapper(io.BytesIO(data), encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream, strict=True)
                if tuple(reader.fieldnames or ()) != FIELDS:
                    raise ValueError("unexpected candidate schema")
                for row in reader:
                    if None in row or any(v is None for v in row.values()):
                        raise ValueError("invalid CSV row")
                    ident = row["id"]
                    if not _ID.fullmatch(ident) or row["type_of_violence"] not in ("1", "2", "3") or row["date_prec"] not in ("0", "1", "2", "3", "4", "5") or row["code_status"] not in STATUSES:
                        raise ValueError("invalid event")
                    if ident in release_ids:
                        raise ValueError("duplicate event ID within release")
                    release_ids.add(ident)
                    first, last = _day(row["date_start"]), _day(row["date_end"])
                    if row["year"] != str(first.year) or first > last or (row["date_prec"] == "1" and first != last):
                        raise ValueError("invalid event interval")
                    if not (lo <= first < hi or lo <= last < hi):
                        raise ValueError("event outside release period")
                    relevant = (first, last, row["type_of_violence"], row["date_prec"], row["code_status"])
                    if ident in ids:
                        old_version, old = ids[ident]
                        changed = tuple(name for name, before, after in zip(RELEVANT, old, relevant) if before != after)
                        if changed:
                            revisions.append((ident, old_version, version, changed, old[:2], relevant[:2]))
                    ids[ident] = (version, relevant)
        except (UnicodeError, csv.Error, OverflowError) as exc:
            raise ValueError("invalid candidate CSV") from exc
    contained, cross, unknown, checks = Counter(), Counter(), Counter(), Counter()
    for _, (first, last, _, precision, status) in ids.values():
        a, b = first - timedelta(days=first.weekday()), last - timedelta(days=last.weekday())
        week = max(start, a)
        while week < end and week <= b:
            if precision == "0":
                unknown[week] += 1
            if status != "Clear":
                checks[week] += 1
            week += timedelta(days=7)
        if precision == "0":
            continue
        if a == b:
            contained[a] += 1
        else:
            week = max(start, a)
            while week < end and week <= b:
                cross[week] += 1
                week += timedelta(days=7)
    result = []
    week = start
    while week < end:
        next_week = week + timedelta(days=7)
        covered = all(any(data is not None and lo <= week + timedelta(days=i) < hi
                          for version, (lo, hi) in windows.items() for data in (snapshots[version],))
                      for i in range(7))
        n, overlap = contained[week], cross[week]
        eligible = n * 5 >= (n + overlap) * 4
        week_revisions = []
        for ident, before, after, changed, old, new in revisions:
            if any(a < next_week and b >= week for a, b in (old, new)):
                week_revisions.append({"id": ident, "before_version": before,
                                       "selected_version": after, "changed_fields": changed})
        result.append({"start": week.isoformat(), "end": next_week.isoformat(),
                       "value": n if covered and eligible and not unknown[week] else None,
                       "reason": ("source_period_unavailable" if not covered else
                                  "undocumented_date_precision" if unknown[week] else
                                  None if eligible else "temporal_coverage_below_80_percent"),
                       "contained": n if covered else None,
                       "cross_week_overlap_count": overlap if covered else None,
                       "unknown_precision_count": unknown[week] if covered else None,
                       "check_status_count": checks[week] if covered else None,
                       "revision_count": len(week_revisions),
                       "revisions": tuple(week_revisions),
                       "nominal_source_coverage": covered,
                       "provisional": True,
                       "limitation": "future_or_adjacent_endpoints_may_revise_overlap"})
        week = next_week
    return tuple(result)
