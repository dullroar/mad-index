"""Aggregate one selected normalized snapshot without inferring coverage."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
import re

from .records import Selection, Snapshot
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


def aggregate(selection, metric, start, *, evaluated_at, config_hash, calendar=None,
              coverage_start=None, coverage_end=None):
    """Compute one complete week. Coverage bounds are inclusive/exclusive dates.

    KEV coverage must be independently attested, not inferred from events.
    `selection` must come from normalized snapshot selection; cutoff is fixed
    by the requested week. Values and missingness never mix across snapshots.
    """
    end, cutoff = bounds(start, evaluated_at)
    if not isinstance(selection, Selection) or metric not in ("CYB-01", "FIN-01", "HAZ-KP-01"):
        raise ValueError("invalid selection or metric")
    if not isinstance(config_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", config_hash):
        raise ValueError("invalid config hash")
    if selection.vintage not in ("as-of", "retrospective"):
        raise ValueError("invalid vintage")
    if selection.vintage == "as-of" and selection.cutoff != cutoff:
        raise ValueError("selection cutoff mismatch")
    source = {"CYB-01": "cisa_kev", "FIN-01": "ofr_fsi", "HAZ-KP-01": "gfz_kp"}[metric]
    unit = {"CYB-01": "cve-count", "FIN-01": "fsi-index", "HAZ-KP-01": "kp-ge-7-hours"}[metric]
    snap = selection.snapshot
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
