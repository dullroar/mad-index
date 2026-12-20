"""Parse GFZ Kp snapshots without transport or inferred weekly coverage.

parse_slots(bytes) returns a dict keyed by aware UTC interval starts. Each
Slot retains its exact value and status; eligible is true only for valid
nonnegative definitive values. valid_schema is a Store validator.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
import re


@dataclass(frozen=True)
class Slot:
    start: datetime
    value: Decimal | None
    status: str

    @property
    def eligible(self):
        return self.status == "def" and self.value is not None and self.value >= 0


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _constant(value):
    raise ValueError("nonfinite JSON number")


def parse_slots(data):
    """Parse bytes to start-keyed slots, or raise ValueError on schema drift."""
    if not isinstance(data, bytes):
        raise ValueError("bytes required")
    try:
        doc = json.loads(data.decode("utf-8"), object_pairs_hook=_unique,
                         parse_float=Decimal, parse_int=Decimal, parse_constant=_constant)
        if not isinstance(doc, dict) or set(doc) != {"meta", "datetime", "Kp", "status"}:
            raise ValueError("invalid envelope")
        meta = doc["meta"]
        if not isinstance(meta, dict) or meta.get("license") != "CC BY 4.0" or meta.get("source") != "GFZ Potsdam":
            raise ValueError("invalid metadata")
        times, values, statuses = (doc[k] for k in ("datetime", "Kp", "status"))
        if not all(isinstance(x, list) for x in (times, values, statuses)) or len(times) != len(values) or len(times) != len(statuses):
            raise ValueError("invalid arrays")
        result = {}
        for raw, value, status in zip(times, values, statuses):
            if not isinstance(raw, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00Z", raw):
                raise ValueError("invalid timestamp")
            start = datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            if start.hour % 3 or start in result:
                raise ValueError("off-grid or duplicate interval")
            if status not in ("def", "pre"):
                raise ValueError("unknown status")
            if value is not None:
                if not isinstance(value, Decimal) or not value.is_finite():
                    raise ValueError("invalid value")
                if value >= 0 and (value > 9 or value % 1 not in (Decimal(0), Decimal(".333"), Decimal(".667"))):
                    raise ValueError("out-of-range or invalid Kp")
            result[start] = Slot(start, value, status)
        return result
    except (UnicodeError, json.JSONDecodeError, TypeError, InvalidOperation, OverflowError) as exc:
        raise ValueError("invalid Kp snapshot") from exc


def valid_schema(data):
    """Return whether the snapshot is structurally valid, not week-complete."""
    try:
        parse_slots(data)
        return True
    except ValueError:
        return False
