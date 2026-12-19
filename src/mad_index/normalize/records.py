"""Normalize verified complete snapshots without changing prior records.

load_snapshot reads a specific Store retrieval and calls the source adapter.
select_snapshot chooses one entire snapshot, never individual late rows.
changes compares two snapshots and returns immutable revision/retraction events.
"""
from dataclasses import dataclass
from datetime import date, datetime, timezone, timedelta
from decimal import Decimal
import re
import hashlib
import json

from ..collect import kev, ofr, gfz_kp, ioda_bgp, stb_rail, ucdp_ged
from ..collect.weekly_evidence import WeeklyMeasurement
from fractions import Fraction

SCOPED = {
    "ioda_bgp": (ioda_bgp, "IODA-BGP-visibility-v1", "country-hour-shortfall-share"),
    "stb_rail": (stb_rail, "STB-EP724-system-dwell-v1", "rail-system-dwell-hours"),
    "ucdp_ged": (ucdp_ged, "UCDP-GED-26.1", "ged-record-count"),
}


@dataclass(frozen=True)
class Observation:
    source_id: str
    source_key: str
    observed_date: date
    value: Decimal | Fraction | int | None
    unit: str
    retrieval_id: int
    sha256: str
    config_hash: str
    source_version: str
    snapshot_mode: str
    source_release_at: datetime | None
    first_seen_at: datetime
    quality: str
    reason: str | None
    change: str = "observed"
    previous_retrieval_id: int | None = None
    content_hash: str | None = None


@dataclass(frozen=True)
class Snapshot:
    source_id: str
    retrieval_id: int
    sha256: str
    config_hash: str
    source_version: str
    snapshot_mode: str
    source_release_at: datetime | None
    first_seen_at: datetime
    vintage: str
    quality: str
    reason: str | None
    observations: tuple[Observation, ...]


@dataclass(frozen=True)
class WeeklySnapshot(Snapshot):
    measurements: tuple[WeeklyMeasurement, ...]
    latest_page_receipt: datetime | None


@dataclass(frozen=True)
class Selection:
    snapshot: Snapshot | None
    quality: str
    reason: str | None
    vintage: str
    cutoff: datetime | None


def measurement_hash(m):
    evidence = [m.start.isoformat(), str(m.value), m.expected_count, m.valid_count, m.reason, m.coverage_start.isoformat(), m.coverage_end.isoformat(), m.diagnostics, [d.isoformat() for d in m.missing_dates]]
    return hashlib.sha256(json.dumps(evidence, separators=(",", ":")).encode()).hexdigest()


def _utc(value):
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("invalid timestamp") from exc
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("aware timestamp required")
    return value.astimezone(timezone.utc)


def load_snapshot(store, source, retrieval_id, *, vintage, cutoff=None, snapshot_mode="current", quality="valid", reason=None):
    """Read one stored retrieval, verify identity and normalize adapter output.

    quality is valid or provisional_valid. Provisional input requires a reason.
    The caller must establish source-specific freshness/coverage separately.
    """
    if vintage not in ("as-of", "retrospective"):
        raise ValueError("invalid vintage")
    if quality not in ("valid", "provisional_valid") or (quality == "valid" and reason is not None) or (quality == "provisional_valid" and (not isinstance(reason, str) or not reason.strip())):
        raise ValueError("invalid quality")
    limit = _utc(cutoff) if cutoff is not None else None
    if vintage == "as-of" and limit is None:
        raise ValueError("cutoff required")
    if type(retrieval_id) is not int or retrieval_id <= 0:
        raise ValueError("invalid retrieval id")
    matches = [r for r in store.records() if r.get("retrieval_id") == retrieval_id]
    if len(matches) != 1:
        raise ValueError("retrieval not found")
    record = matches[0]
    sid = source.get("source_id")
    if sid not in ("cisa_kev", "ofr_fsi", "gfz_kp", *SCOPED) or record.get("source_id") != sid or record.get("status") != "ok":
        raise ValueError("invalid retrieval source or status")
    if not isinstance(record.get("config_hash"), str) or not re.fullmatch(r"[0-9a-f]{64}", record["config_hash"]) or not isinstance(record.get("source_version"), str) or not record["source_version"]:
        raise ValueError("invalid provenance")
    first = _utc(record.get("first_seen_at"))
    release = _utc(record["source_release_at"]) if record.get("source_release_at") else None
    if release is not None and release > first:
        raise ValueError("release after first seen")
    if vintage == "as-of" and (first > limit or (release is not None and release > limit)):
        raise ValueError("snapshot unavailable at cutoff")
    data = store.read(source, record["sha256"])
    if sid in SCOPED:
        earliest = {"ioda_bgp": datetime(2025, 12, 29, tzinfo=timezone.utc), "stb_rail": datetime(2025, 12, 27, tzinfo=timezone.utc), "ucdp_ged": datetime(2026, 1, 1, tzinfo=timezone.utc)}[sid]
        if vintage != "retrospective" or snapshot_mode != "archive" or record["source_version"] != SCOPED[sid][1] or release is not None or first < earliest:
            raise ValueError("invalid scoped provenance")
        measurements, latest = SCOPED[sid][0].parse_weekly(data)
        if (sid == "ucdp_ged" and latest is not None) or (sid != "ucdp_ged" and latest is None) or (latest is not None and (latest.utcoffset() != timedelta(0) or not earliest <= latest <= first)):
            raise ValueError("page receipt after store receipt")
        if not isinstance(measurements, tuple) or len(measurements) != 156 or any(not isinstance(m, WeeklyMeasurement) or m.start != date(2023, 1, 2) + timedelta(weeks=i) for i, m in enumerate(measurements)):
            raise ValueError("invalid weekly measurements")
        common = dict(source_id=sid, retrieval_id=retrieval_id, sha256=record["sha256"], config_hash=record["config_hash"], source_version=record["source_version"], snapshot_mode=snapshot_mode, source_release_at=release, first_seen_at=first, quality=quality, reason=reason)
        rows = []
        for m in measurements:
            # The fingerprint includes the entire typed weekly evidence.
            item_common = dict(common, quality="missing" if m.value is None else quality, reason=m.reason if m.value is None else reason)
            rows.append(Observation(source_key=m.start.isoformat(), observed_date=m.start, value=m.value, unit=SCOPED[sid][2], content_hash=measurement_hash(m), **item_common))
        return WeeklySnapshot(vintage=vintage, observations=tuple(rows), measurements=measurements, latest_page_receipt=latest, **common)
    if sid == "cisa_kev":
        adapted = kev.observations(data, record, snapshot_mode=snapshot_mode, vintage=vintage, cutoff=limit)
        catalog = kev.parse_catalog(data)
        fingerprints = {entry["cveID"]: hashlib.sha256(json.dumps(entry, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest() for entry in catalog.entries}
        rows = [(item.cve_id, item.date_added, 1, "cve-count", fingerprints[item.cve_id]) for item in adapted]
    elif sid == "ofr_fsi":
        if snapshot_mode not in ("current", "archive"):
            raise ValueError("invalid snapshot mode")
        adapted = ofr.linked_snapshot(data, record)
        rows = [(day.isoformat(), day, value, "fsi-index", None) for day, value in adapted["observations"].items()]
    else:
        if snapshot_mode not in ("current", "archive"):
            raise ValueError("invalid snapshot mode")
        slots = gfz_kp.parse_slots(data)
        rows = []
        for instant, slot in slots.items():
            fingerprint = hashlib.sha256(json.dumps([slot.status, str(slot.value) if slot.value is not None else None], separators=(",", ":")).encode()).hexdigest()
            rows.append((instant.strftime("%Y-%m-%dT%H:%M:%SZ"), instant.date(), slot.value if slot.eligible else None, "kp-index", fingerprint))
    common = dict(source_id=sid, retrieval_id=retrieval_id, sha256=record["sha256"], config_hash=record["config_hash"], source_version=record["source_version"], snapshot_mode=snapshot_mode, source_release_at=release, first_seen_at=first, quality=quality, reason=reason)
    items = tuple(Observation(source_key=key, observed_date=day, value=value, unit=unit, content_hash=fingerprint, **common) for key, day, value, unit, fingerprint in rows)
    return Snapshot(vintage=vintage, observations=items, **common)


def select_snapshot(snapshots, *, source_id, config_hash, vintage, cutoff=None):
    """Choose KEV by publisher release, then first-seen and retrieval ID.

    For OFR, use publisher release ordering only when all eligible snapshots
    have release times; otherwise use first-seen and retrieval ID.

    Supply only snapshots returned by load_snapshot. Missing is explicit. Snapshot
    vintage and configuration must match; an as-of cutoff never accepts late data.
    """
    if source_id not in ("cisa_kev", "ofr_fsi", "gfz_kp", *SCOPED) or vintage not in ("as-of", "retrospective") or not isinstance(config_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", config_hash):
        raise ValueError("invalid selection")
    limit = _utc(cutoff) if cutoff is not None else None
    if vintage == "as-of" and limit is None:
        raise ValueError("cutoff required")
    if source_id == "gfz_kp" and vintage == "as-of":
        return Selection(None, "missing", "gfz_as_of_unqualified", vintage, limit)
    if source_id in SCOPED and vintage == "as-of":
        return Selection(None, "missing", source_id + "_as_of_unqualified", vintage, limit)
    candidates = []
    for item in snapshots:
        if not isinstance(item, Snapshot):
            raise ValueError("invalid snapshot")
        if item.source_id == source_id and item.config_hash == config_hash and item.vintage == vintage and (vintage != "as-of" or (item.first_seen_at <= limit and (item.source_release_at is None or item.source_release_at <= limit))):
            candidates.append(item)
    if not candidates:
        return Selection(None, "missing", "no_eligible_snapshot", vintage, limit)
    use_release = source_id == "cisa_kev" or all(x.source_release_at is not None for x in candidates)
    if use_release and any(x.source_release_at is None for x in candidates):
        raise ValueError("missing source release")
    chosen = max(candidates, key=lambda x: ((x.source_release_at if use_release else x.first_seen_at), x.first_seen_at, x.retrieval_id))
    return Selection(chosen, chosen.quality, chosen.reason, vintage, limit)


def changes(older, newer):
    """Return added/revised/retracted observations linked to both retrievals."""
    if not isinstance(older, Snapshot) or not isinstance(newer, Snapshot) or older.source_id != newer.source_id or older.config_hash != newer.config_hash:
        raise ValueError("incompatible snapshots")
    if older.source_id == "cisa_kev":
        if older.source_release_at is None or newer.source_release_at is None or (older.source_release_at, older.first_seen_at, older.retrieval_id) >= (newer.source_release_at, newer.first_seen_at, newer.retrieval_id):
            raise ValueError("backwards publisher version")
    elif older.source_release_at is not None and newer.source_release_at is not None:
        if (older.source_release_at, older.first_seen_at, older.retrieval_id) >= (newer.source_release_at, newer.first_seen_at, newer.retrieval_id):
            raise ValueError("backwards publisher version")
    elif (older.first_seen_at, older.retrieval_id) >= (newer.first_seen_at, newer.retrieval_id):
        raise ValueError("backwards retrieval order")
    before = {x.source_key: x for x in older.observations}
    after = {x.source_key: x for x in newer.observations}
    from dataclasses import replace
    events = []
    for key in sorted(before.keys() | after.keys()):
        if key not in before:
            events.append(replace(after[key], change="added", previous_retrieval_id=older.retrieval_id))
        elif key not in after:
            events.append(replace(before[key], value=None, retrieval_id=newer.retrieval_id, sha256=newer.sha256, source_version=newer.source_version, source_release_at=newer.source_release_at, first_seen_at=newer.first_seen_at, quality="missing", reason="retracted_from_snapshot", snapshot_mode=newer.snapshot_mode, change="retracted", previous_retrieval_id=older.retrieval_id))
        elif (before[key].observed_date, before[key].value, before[key].content_hash) != (after[key].observed_date, after[key].value, after[key].content_hash):
            events.append(replace(after[key], change="revised", previous_retrieval_id=older.retrieval_id))
    return tuple(events)
