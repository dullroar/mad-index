"""Run me when: I project elapsed T6 trial weeks for the weekly dashboard.

Read only the approved calendar, fixed references and original editions.
Do not copy private source records or run code from the trial directory.
"""
from datetime import date, datetime, time, timedelta, timezone
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import re

METRICS = {"FIN": "ofr_fsi", "CYB": "cisa_kev", "LOG": "stb_rail",
           "HAZ": "fema_disasters", "GEO": "gpr", "ENE": "eia_diesel"}
FRIDAYS = tuple(date(2027, 3, 5) + timedelta(weeks=i) for i in range(8))
UTC = timezone.utc


def _require(ok):
    if not ok:
        raise ValueError("trial evidence mismatch")


def _unique(pairs):
    result = dict(pairs)
    _require(len(result) == len(pairs))
    return result


def _read(path, expected=""):
    raw = path.read_bytes()
    if expected != "":
        _require(sha256(raw).hexdigest() == expected)
    return json.loads(raw, object_pairs_hook=_unique)


def _utc(value):
    stamp = datetime.fromisoformat(value)
    _require(stamp.utcoffset() == timedelta(0))
    return stamp


def _rounded(x):
    cents = int(abs(x) * 100 + Fraction(1, 2))
    return (-cents if x < 0 else cents) / 100


def _measure(row, attempts, reference, cutoff):
    area = row["area"]
    _require(row["metric"] == METRICS[area] and row["role"] == "primary")
    selected = [a for a in attempts if a.get("selected") is True]
    if row["status"] != "observed":
        _require(row["status"] in {"missing", "invalid", "partial"} and not selected
                 and row["value"] is None and row["rank"] is None)
        return None
    _require(len(selected) == 1 and row["coverage"] == "Complete week" and row["quality"] == "observed")
    proof = selected[0]
    stamp = _utc(proof["at"])
    days_before = {"CYB": 1, "FIN": 2, "LOG": 1, "HAZ": 1, "GEO": 3, "ENE": 2}
    first = datetime.combine(cutoff.date() - timedelta(days=days_before[area]), time(14, 15), UTC)
    _require(first <= stamp <= cutoff and row["source_date"] == str(stamp.date())
             and proof["status"] == "ok" and proof["failure"] is None
             and type(proof["id"]) is int and proof["id"] > 0
             and re.fullmatch("[0-9a-f]{64}", proof["sha256"])
             and proof is [a for a in attempts if a["status"] == "ok"][-1]
             and attempts[-1]["failure"] not in {"schema", "corrupt", "invalid_release_time", "storage"})
    _require(type(row["value"]) is str and type(row["rank"]) is str)
    value = Fraction(row["value"])
    ref = [Fraction(x) for x in reference.values()]
    _require(104 <= len(ref) <= 156 and len(set(ref)) > 1)
    rank = Fraction(50 * sum((x < value) + (x <= value) for x in ref), len(ref))
    _require(rank == Fraction(row["rank"]))
    band = "high" if rank >= 90 else "watch" if rank >= 85 else "other"
    return dict(value=_rounded(value), rank=_rounded(rank), band=band,
                at=stamp.strftime("%Y-%m-%dT%H:%M:%SZ"))


def _project(doc, week, cutoff, asof, seal, cfg, reference):
    built = _utc(doc["built_at"])
    _require(cutoff + timedelta(minutes=15) <= built <= min(asof, cutoff + timedelta(minutes=20))
             and doc["seal"] == seal and doc["urls"] == cfg["routes"][week]
             and set(doc["attempts"]) == METRICS.keys())
    edition = doc["edition"]
    revision = edition.pop("revision_id")
    encoded = json.dumps(edition, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    _require(sha256(encoded).hexdigest() == revision and edition["week"] == week
             and edition["end_exclusive"] == str(cutoff.date() - timedelta(days=4))
             and edition["edition_id"] == "T6-1-" + week
             and _utc(edition["deadline"]) == cutoff and edition["method"] == "T6/1"
             and edition["schema"] == "weekly-monitor/1" and edition["kind"] == "Private operational trial"
             and edition["target"] == 6 and edition["reference_start"] == "2023-01-02"
             and edition["reference_end_exclusive"] == "2025-12-29")
    rows = _unique([(r["area"], r) for r in edition["rows"]])
    _require(rows.keys() == METRICS.keys() | {"NET"} and rows["NET"]["status"] == "No scored measure"
             and rows["NET"]["rank"] is None and rows["NET"]["value"] is None)
    ids = [a["id"] for attempts in doc["attempts"].values() for a in attempts]
    _require(len(ids) == len(set(ids)))
    areas = {a: _measure(rows[a], doc["attempts"][a], reference[a], cutoff) for a in METRICS}
    _require(edition["eligible"] == sum(x is not None for x in areas.values())
             and edition["high"] == sum(x is not None and x["band"] == "high" for x in areas.values()))
    return areas


def public_weeks(pilot: Path, asof: datetime) -> list[dict]:
    """Expose verified original measures only. Show a missed build after its check is due."""
    if asof.utcoffset() is None:
        raise ValueError("aware time required")
    if asof < datetime.combine(FRIDAYS[0], time(18), UTC):
        return []
    runtime = pilot / "runtime"
    seal = os.environ.get("MAD_TRIAL_SEAL", "")
    _require(re.fullmatch("[0-9a-f]{64}", seal) and not (pilot / "STOP").exists())
    cfg = _read(runtime / "seal.json", seal)
    _require(cfg["method"] == "T6/1" and cfg["decision"] == "private trial approved"
             and cfg["fridays"] == list(map(str, FRIDAYS)) and cfg["calendar_addendum"]["daily"] == "14:15")
    digest = cfg["files"]["reference.json"]
    _require(re.fullmatch("[0-9a-f]{64}", digest))
    ref = _read(runtime / "reference.json", digest)
    _require(ref.keys() == METRICS.keys())
    weeks = []
    for day in FRIDAYS:
        cutoff = datetime.combine(day, time(18), UTC)
        if asof < cutoff:
            break
        week = str(day - timedelta(days=11))
        path = pilot / "evidence" / (week + ".original.json")
        if path.is_file():
            areas = _project(_read(path), week, cutoff, asof, seal, cfg, ref)
        elif asof >= cutoff + timedelta(minutes=20):
            areas = dict.fromkeys(METRICS)
        else:
            continue
        weeks.append(dict(week=week, areas=areas))
    return weeks
