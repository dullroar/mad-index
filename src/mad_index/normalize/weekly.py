"""Aggregate one selected normalized snapshot without inferring coverage."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
import re

from .records import Selection, Snapshot, WeeklySnapshot, SCOPED, measurement_hash
from .weeks import bounds
from ..collect import ofr


@dataclass(frozen=True)
class Weekly:
    metric: str
    start: date
    end: date
    cutoff: datetime
    vintage: str
    unit: str
    value: int | Fraction | None
    quality: str
    reason: str | None
    expected_count: int | None
    valid_count: int
    retrieval_id: int | None
    sha256: str | None
    config_hash: str
    source_version: str | None
    calendar_id: str | None
    excluded: tuple
    first_seen_at: datetime | None
    source_release_at: datetime | None
    snapshot_mode: str | None
    missing_dates: tuple
    coverage_start: date | None
    coverage_end: date | None


@dataclass(frozen=True)
class ScopedWeekly(Weekly):
    diagnostics: tuple


SCOPED_METRICS = {
    "NET-BGP-VIS-01": ("ioda_bgp", "country-hour-shortfall-share"),
    "LOG-STB-01": ("stb_rail", "rail-system-dwell-hours"),
    "GEO-UCDP-WEEK-01": ("ucdp_ged", "ged-record-count"),
}


def validate_scoped_week(w):
    """Reject inconsistent scoped values, coverage, and diagnostics."""
    if not isinstance(w, ScopedWeekly) or w.metric not in SCOPED_METRICS or w.unit != SCOPED_METRICS[w.metric][1]:
        raise ValueError("invalid scoped metric")
    if type(w.start) is not date or w.start.weekday() != 0 or w.end != w.start + timedelta(days=7) or w.vintage not in ("as-of", "retrospective"):
        raise ValueError("invalid scoped week")
    if type(w.expected_count) is not int or type(w.valid_count) is not int or w.expected_count < 0 or not 0 <= w.valid_count <= w.expected_count:
        raise ValueError("invalid scoped counts")
    if not isinstance(w.diagnostics, tuple) or any(not isinstance(x, tuple) or len(x) != 2 or not isinstance(x[0], str) or type(x[1]) is not int or x[1] < 0 for x in w.diagnostics):
        raise ValueError("invalid diagnostics")
    d = dict(w.diagnostics)
    if len(d) != len(w.diagnostics):
        raise ValueError("duplicate diagnostics")
    if w.value is None:
        if w.quality != "missing" or not isinstance(w.reason, str) or not w.reason:
            raise ValueError("invalid missing scoped week")
    elif w.quality not in ("valid", "provisional_valid") or (w.quality == "provisional_valid" and not w.reason) or w.vintage != "retrospective":
        raise ValueError("invalid scoped quality")
    if w.value is not None and w.quality == "valid" and w.reason is not None:
        raise ValueError("valid scoped value has reason")
    if w.calendar_id is not None or w.excluded or w.missing_dates:
        raise ValueError("unexpected scoped evidence")
    if not d:
        expected = {"NET-BGP-VIS-01": 840, "LOG-STB-01": 4, "GEO-UCDP-WEEK-01": 0}[w.metric]
        if w.value is not None or w.coverage_start is not None or w.coverage_end is not None or w.valid_count != 0 or w.expected_count != expected:
            raise ValueError("unavailable evidence must be empty")
        return
    if w.vintage != "retrospective":
        raise ValueError("scoped as-of not qualified")
    sid = SCOPED_METRICS[w.metric][0]
    earliest = {"ioda_bgp": datetime(2025, 12, 29, tzinfo=timezone.utc), "stb_rail": datetime(2025, 12, 27, tzinfo=timezone.utc), "ucdp_ged": datetime(2026, 1, 1, tzinfo=timezone.utc)}[sid]
    if (not date(2023, 1, 2) <= w.start < date(2025, 12, 29) or type(w.retrieval_id) is not int or w.retrieval_id <= 0
            or not isinstance(w.sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", w.sha256)
            or not isinstance(w.config_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", w.config_hash)
            or w.source_version != SCOPED[sid][1] or w.snapshot_mode != "archive" or w.source_release_at is not None
            or not isinstance(w.first_seen_at, datetime) or w.first_seen_at.utcoffset() is None
            or w.first_seen_at < earliest):
        raise ValueError("invalid scoped provenance")
    if w.metric == "NET-BGP-VIS-01":
        countries = ("CA", "DE", "JP", "KE", "BR")
        if set(d) != {f"{c}_{kind}_hours" for c in countries for kind in ("eligible", "shortfall")} or w.expected_count != 840 or (w.coverage_start, w.coverage_end) != (w.start, w.end):
            raise ValueError("invalid network evidence")
        eligible = [d[f"{c}_eligible_hours"] for c in countries]
        short = [d[f"{c}_shortfall_hours"] for c in countries]
        if any(a > 168 or b > a for a, b in zip(eligible, short)) or sum(eligible) != w.valid_count:
            raise ValueError("invalid network counts")
        complete = w.valid_count >= 756 and all(x >= 135 for x in eligible)
        if (type(w.value) not in (int, Fraction) or w.value != Fraction(sum(short), w.valid_count) if complete else w.value is not None) or (not complete and w.reason != "insufficient_coverage"):
            raise ValueError("invalid network result")
    elif w.metric == "LOG-STB-01":
        if set(d) != {"BNSF", "CSXT", "NS", "UP"} or any(x not in (0, 1) for x in d.values()) or w.expected_count != 4 or sum(d.values()) != w.valid_count or (w.coverage_start, w.coverage_end) != (w.start - timedelta(days=2), w.start + timedelta(days=5)):
            raise ValueError("invalid rail evidence")
        if w.valid_count == 4:
            if type(w.value) not in (int, Fraction) or w.value < 0:
                raise ValueError("invalid rail value")
        elif w.value is not None or w.reason != "missing_carriers":
            raise ValueError("invalid rail missingness")
    else:
        if set(d) != {"contained", "cross_week_overlap_count"} or (w.coverage_start, w.coverage_end) != (date(2023, 1, 2), date(2025, 12, 29)) or w.valid_count != d["contained"] or w.expected_count != sum(d.values()):
            raise ValueError("invalid conflict evidence")
        complete = 5 * w.valid_count >= 4 * w.expected_count
        if (type(w.value) is not int or w.value != w.valid_count) if complete else (w.value is not None or w.reason != "temporal_coverage_below_80_percent"):
            raise ValueError("invalid conflict result")


def aggregate(selection, metric, start, *, evaluated_at, config_hash, calendar=None,
              coverage_start=None, coverage_end=None):
    """Compute one complete week. Coverage bounds are inclusive/exclusive dates.

    KEV coverage must be independently attested, not inferred from events.
    `selection` must come from normalized snapshot selection; cutoff is fixed
    by the requested week. Values and missingness never mix across snapshots.
    """
    end, cutoff = bounds(start, evaluated_at)
    if not isinstance(selection, Selection) or metric not in ("CYB-01", "FIN-01", "HAZ-KP-01", *SCOPED_METRICS):
        raise ValueError("invalid selection or metric")
    if not isinstance(config_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", config_hash):
        raise ValueError("invalid config hash")
    if selection.vintage not in ("as-of", "retrospective"):
        raise ValueError("invalid vintage")
    if selection.vintage == "as-of" and selection.cutoff != cutoff:
        raise ValueError("selection cutoff mismatch")
    source = {"CYB-01": "cisa_kev", "FIN-01": "ofr_fsi", "HAZ-KP-01": "gfz_kp", **{k: v[0] for k, v in SCOPED_METRICS.items()}}[metric]
    unit = {"CYB-01": "cve-count", "FIN-01": "fsi-index", "HAZ-KP-01": "kp-ge-7-hours", **{k: v[1] for k, v in SCOPED_METRICS.items()}}[metric]
    snap = selection.snapshot
    if metric in SCOPED_METRICS:
        def scoped(measurement=None, reason=None):
            expected = {"NET-BGP-VIS-01": 840, "LOG-STB-01": 4, "GEO-UCDP-WEEK-01": 0}[metric]
            m = measurement
            w = ScopedWeekly(metric, start, end, cutoff, selection.vintage, unit, m.value if m else None,
                selection.quality if m and m.value is not None else "missing", (selection.reason if m and m.value is not None else (m.reason if m else reason)),
                m.expected_count if m else expected, m.valid_count if m else 0, snap.retrieval_id if snap else None,
                snap.sha256 if snap else None, config_hash, snap.source_version if snap else None, None, (),
                snap.first_seen_at if snap else None, snap.source_release_at if snap else None, snap.snapshot_mode if snap else None,
                m.missing_dates if m else (), m.coverage_start if m else None, m.coverage_end if m else None, m.diagnostics if m else ())
            validate_scoped_week(w)
            return w
        if selection.vintage == "as-of":
            return scoped(reason=source + "_as_of_unqualified")
        if snap is None:
            return scoped(reason=selection.reason or "no_eligible_snapshot")
        if not isinstance(snap, WeeklySnapshot) or snap.source_id != source or snap.config_hash != config_hash or snap.vintage != "retrospective" or selection.quality != snap.quality:
            raise ValueError("incompatible scoped snapshot")
        earliest = {"ioda_bgp": datetime(2025, 12, 29, tzinfo=timezone.utc), "stb_rail": datetime(2025, 12, 27, tzinfo=timezone.utc), "ucdp_ged": datetime(2026, 1, 1, tzinfo=timezone.utc)}[source]
        if (source == "ucdp_ged" and snap.latest_page_receipt is not None) or (source != "ucdp_ged" and snap.latest_page_receipt is None) or (snap.latest_page_receipt is not None and (snap.latest_page_receipt.utcoffset() != timedelta(0) or not earliest <= snap.latest_page_receipt <= snap.first_seen_at)):
            raise ValueError("invalid page receipt")
        if snap.first_seen_at > evaluated_at:
            return scoped(reason="not_yet_seen")
        matches = [m for m in snap.measurements if m.start == start]
        if len(matches) > 1:
            raise ValueError("duplicate scoped week")
        if matches:
            m = matches[0]
            rows = [o for o in snap.observations if o.source_key == start.isoformat()]
            if len(rows) != 1:
                raise ValueError("missing scoped observation")
            o = rows[0]
            if (o.source_id != source or o.observed_date != start or o.value != m.value or o.unit != unit or o.content_hash != measurement_hash(m)
                    or o.retrieval_id != snap.retrieval_id or o.sha256 != snap.sha256 or o.config_hash != config_hash
                    or o.source_version != snap.source_version or o.first_seen_at != snap.first_seen_at or o.source_release_at != snap.source_release_at
                    or o.snapshot_mode != snap.snapshot_mode or o.quality != ("missing" if m.value is None else snap.quality)
                    or o.reason != (m.reason if m.value is None else snap.reason) or o.change != "observed"):
                raise ValueError("mixed scoped observation")
        return scoped(matches[0] if matches else None, "outside_source_coverage")
    def result(value=None, quality="missing", reason=None, expected=None, valid=0, excluded=(), missing_dates=()):
        if metric == "HAZ-KP-01" and expected is None:
            expected = 56
        if metric == "HAZ-KP-01" and value is None and valid == 0 and not missing_dates:
            missing_dates = tuple(start + timedelta(days=i) for i in range(7))
        return Weekly(metric, start, end, cutoff, selection.vintage, unit, value, quality, reason,
                      expected, valid, snap.retrieval_id if snap else None, snap.sha256 if snap else None,
                      config_hash, snap.source_version if snap else None,
                      calendar.get("id") if isinstance(calendar, dict) and metric == "FIN-01" else None,
                      tuple(excluded), snap.first_seen_at if snap else None,
                      snap.source_release_at if snap else None, snap.snapshot_mode if snap else None,
                      tuple(missing_dates), coverage_start if metric == "CYB-01" else None,
                      coverage_end if metric == "CYB-01" else None)
    if selection.vintage == "as-of" and evaluated_at < cutoff:
        return result(reason="cutoff_not_reached")
    if metric == "HAZ-KP-01" and selection.vintage == "as-of":
        return result(reason="gfz_as_of_unqualified", expected=56)
    if snap is None:
        return result(reason=selection.reason or "no_eligible_snapshot")
    if not isinstance(snap, Snapshot) or snap.source_id != source or snap.config_hash != config_hash or snap.vintage != selection.vintage:
        raise ValueError("incompatible snapshot")
    if selection.quality not in ("valid", "provisional_valid") or snap.quality != selection.quality:
        return result(reason="invalid_quality")
    if snap.first_seen_at > evaluated_at:
        return result(reason="not_yet_seen")
    if selection.vintage == "as-of" and (snap.first_seen_at > cutoff or (snap.source_release_at and snap.source_release_at > cutoff)):
        return result(reason="not_available_at_cutoff")
    rows = snap.observations
    keys = set()
    for row in rows:
        if (row.source_id != source or row.retrieval_id != snap.retrieval_id or row.sha256 != snap.sha256
                or row.config_hash != snap.config_hash or row.source_version != snap.source_version
                or row.snapshot_mode != snap.snapshot_mode or row.first_seen_at != snap.first_seen_at
                or row.source_release_at != snap.source_release_at or row.unit != ("kp-index" if metric == "HAZ-KP-01" else unit)
                or row.quality != snap.quality or row.change != "observed" or row.source_key in keys
                or type(row.observed_date) is not date or row.observed_date > snap.first_seen_at.date()
                or (snap.source_release_at is not None and row.observed_date > snap.source_release_at.date())):
            raise ValueError("mixed or duplicate normalized records")
        keys.add(row.source_key)
    if metric == "HAZ-KP-01":
        values = {}
        for row in rows:
            try:
                instant = datetime.strptime(row.source_key, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            except (ValueError, TypeError) as exc:
                raise ValueError("invalid Kp interval") from exc
            if (instant.strftime("%Y-%m-%dT%H:%M:%SZ") != row.source_key or instant.hour % 3
                    or instant + timedelta(hours=3) > snap.first_seen_at
                    or instant.date() != row.observed_date or (row.value is not None and
                    (not isinstance(row.value, Decimal) or not row.value.is_finite() or row.value < 0 or row.value > 9
                     or row.value % 1 not in (Decimal(0), Decimal('.333'), Decimal('.667'))))):
                raise ValueError("invalid Kp observation")
            values[instant] = row.value
        first = datetime.combine(start, datetime.min.time(), tzinfo=timezone.utc)
        expected_slots = [first + timedelta(hours=3 * i) for i in range(56)]
        missing = [instant for instant in expected_slots if values.get(instant) is None]
        if missing:
            return result(reason="missing_kp_slots", expected=56, valid=56-len(missing), missing_dates=tuple(sorted({x.date() for x in missing})))
        return result(3 * sum(values[x] >= 7 for x in expected_slots), selection.quality, selection.reason, 56, 56)
    if metric == "CYB-01":
        if not rows:
            return result(reason="empty_catalog")
        if (type(coverage_start) is not date or type(coverage_end) is not date
                or not coverage_start <= start < end <= coverage_end or snap.source_release_at is None
                or coverage_end > snap.source_release_at.date()):
            return result(reason="coverage_unverified")
        if any(type(row.value) is not int or row.value != 1 or not isinstance(row.source_key, str)
               or not re.fullmatch(r"CVE-[0-9]{4}-[0-9]{4,}", row.source_key) for row in rows):
            raise ValueError("invalid KEV value")
        count = sum(start <= row.observed_date < end for row in rows)
        return result(count, selection.quality, selection.reason, valid=count)
    if any(not isinstance(row.value, Decimal) or not row.value.is_finite() or row.source_key != row.observed_date.isoformat() for row in rows):
        raise ValueError("invalid OFR observation")
    adapted = {"observations": {row.observed_date: row.value for row in rows},
               "retrieval_id": snap.retrieval_id, "first_seen_at": snap.first_seen_at}
    calculation = ofr.weekly(adapted, calendar, start, cutoff=cutoff, vintage=selection.vintage)
    expected = len(calculation["expected"])
    missing = len(calculation["missing"])
    excluded = tuple(sorted(calculation["excluded"].items()))
    if not calculation["eligible"]:
        valid = 0 if calculation["reason"] in ("week_not_complete", "not_available_at_cutoff") else expected - missing
        return result(reason=calculation["reason"], expected=expected, valid=valid, excluded=excluded,
                      missing_dates=calculation["missing"])
    return result(calculation["mean"], selection.quality, selection.reason, expected, expected, excluded)
