"""Offline KEV catalog parser and retrieval-linked observations.

parse_catalog validates bytes; valid_catalog is the Store.record validator.
observations binds verified bytes to a successful store record. weekly_count
requires an explicitly attested coverage interval. No function makes requests.
"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import re


@dataclass(frozen=True)
class Catalog:
    title: str
    version: str
    released_at: datetime
    entries: tuple


@dataclass(frozen=True)
class Observation:
    cve_id: str
    date_added: date
    retrieval_id: int
    sha256: str
    first_seen_at: datetime
    source_release_at: datetime
    snapshot_mode: str
    vintage: str


def _instant(value):
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("invalid timestamp") from exc
    else:
        raise ValueError("timestamp required")
    if dt.utcoffset() is None or (isinstance(value, str) and dt.utcoffset() != timezone.utc.utcoffset(dt)):
        raise ValueError("UTC timestamp required")
    return dt.astimezone(timezone.utc)


def _date(value):
    if not isinstance(value, str):
        raise ValueError("date must be text")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("invalid date") from exc
    if parsed.isoformat() != value:
        raise ValueError("noncanonical date")
    return parsed


def _unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result


def parse_catalog(data):
    """Return a complete Catalog or raise ValueError; optional fields are kept."""
    if not isinstance(data, bytes):
        raise ValueError("bytes required")
    try:
        doc = json.loads(data.decode("utf-8"), object_pairs_hook=_unique)
        if not isinstance(doc, dict) or not {"title", "catalogVersion", "dateReleased", "count", "vulnerabilities"} <= doc.keys():
            raise ValueError("missing catalog fields")
        if not all(isinstance(doc[k], str) and doc[k].strip() for k in ("title", "catalogVersion")):
            raise ValueError("invalid metadata")
        released = _instant(doc["dateReleased"])
        entries = doc["vulnerabilities"]
        if type(doc["count"]) is not int or not isinstance(entries, list) or not entries or doc["count"] != len(entries):
            raise ValueError("incomplete catalog")
        seen = set()
        for item in entries:
            if not isinstance(item, dict) or not isinstance(item.get("cveID"), str) or not re.fullmatch(r"CVE-[0-9]{4}-[0-9]{4,}", item["cveID"]):
                raise ValueError("invalid CVE")
            if item["cveID"] in seen:
                raise ValueError("duplicate CVE")
            seen.add(item["cveID"])
            if _date(item.get("dateAdded")) > released.date():
                raise ValueError("addition after release")
        return Catalog(doc["title"], doc["catalogVersion"], released, tuple(entries))
    except (UnicodeError, json.JSONDecodeError, TypeError, KeyError) as exc:
        raise ValueError("invalid catalog") from exc


def valid_catalog(data):
    try:
        parse_catalog(data)
        return True
    except ValueError:
        return False


def observations(data, record, *, snapshot_mode, vintage, cutoff=None):
    """Bind bytes to store provenance. as_of requires first-seen by cutoff.

    snapshot_mode is current or archive; vintage is as-of or retrospective. Cutoff accepts an aware datetime or UTC string.
    A release timestamp alone never proves availability before first-seen.
    """
    catalog = parse_catalog(data)
    if snapshot_mode not in {"current", "archive"} or vintage not in {"as-of", "retrospective"}:
        raise ValueError("invalid mode")
    if not isinstance(record, dict) or record.get("source_id") != "cisa_kev" or record.get("status") != "ok" or type(record.get("retrieval_id")) is not int or record["retrieval_id"] <= 0:
        raise ValueError("invalid retrieval")
    digest = hashlib.sha256(data).hexdigest()
    if record.get("sha256") != digest or type(record.get("length")) is not int or record["length"] != len(data):
        raise ValueError("snapshot hash mismatch")
    first = _instant(record.get("first_seen_at"))
    release = _instant(record.get("source_release_at"))
    if release != catalog.released_at or release > first:
        raise ValueError("release provenance mismatch")
    if vintage == "as-of":
        limit = _instant(cutoff)
        if first > limit or release > limit:
            raise ValueError("snapshot unavailable at cutoff")
    return tuple(Observation(item["cveID"], _date(item["dateAdded"]), record["retrieval_id"], digest, first, release, snapshot_mode, vintage) for item in catalog.entries)


def compare_catalogs(older, newer):
    """Report IDs added, removed, revised and date-corrected between snapshots."""
    before = {x["cveID"]: x for x in older.entries}
    after = {x["cveID"]: x for x in newer.entries}
    shared = before.keys() & after.keys()
    return {"added": sorted(after.keys() - before.keys()),
            "removed": sorted(before.keys() - after.keys()),
            "revised": sorted(k for k in shared if before[k] != after[k]),
            "date_corrected": sorted(k for k in shared if before[k]["dateAdded"] != after[k]["dateAdded"])}


def weekly_count(items, start, end, *, coverage_start, coverage_end):
    """Count distinct additions in [start,end), only with attested full coverage.

    Coverage is supplied by a reviewed source contract or manifest; it is never
    inferred from the earliest catalog date or a successful parse alone.
    """
    dates = (start, end, coverage_start, coverage_end)
    if not all(type(x) is date for x in dates) or start.weekday() != 0 or end != start + timedelta(days=7) or not coverage_start <= start < end <= coverage_end:
        raise ValueError("week not covered")
    if not items or any(not isinstance(item, Observation) for item in items):
        raise ValueError("valid observations required")
    provenance = {(x.retrieval_id, x.sha256, x.snapshot_mode, x.vintage) for x in items}
    if len(provenance) != 1 or len({x.cve_id for x in items}) != len(items):
        raise ValueError("mixed or duplicate observations")
    if coverage_end > items[0].source_release_at.date():
        raise ValueError("coverage extends beyond release")
    return sum(start <= x.date_added < end for x in items)
