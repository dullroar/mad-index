"""Load the fixed experimental method from the JSON subset of YAML 1.2.

The local schema describes the complete accepted method. Registry permissions
are checked separately; routine retrieval is not required for offline replay.
"""
import hashlib
import json
from pathlib import Path
import re

from .registry import permits_use, validate_registry


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def _read(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_object)
    except (OSError, ValueError, UnicodeError) as exc:
        raise ValueError("invalid configuration file") from exc


def _check(value, schema):
    if schema.get("type") == "object":
        if not isinstance(value, dict) or set(value) != set(schema["required"]):
            raise ValueError("invalid method fields")
        for key, child in schema["properties"].items():
            _check(value[key], child)
    elif "const" in schema:
        expected = schema["const"]
        if type(value) is not type(expected) or value != expected:
            raise ValueError("unsupported method value")
    elif schema.get("type") == "string":
        if not isinstance(value, str) or re.fullmatch(schema["pattern"], value) is None:
            raise ValueError("invalid method version")
    else:
        raise ValueError("unsupported schema")


def validate_method(method, registry, schema):
    """Validate method structure and its offline source permissions."""
    _check(method, schema)
    validate_registry(registry)
    sources = {item["source_id"]: item for item in registry["sources"]}
    for metric in method["metrics"]:
        source = sources.get(metric["source_id"])
        if source is None or not all(permits_use(source, use) for use in ("retention", "transformation", "replay")):
            raise ValueError("source unavailable for offline replay")
    return method


def canonical_hash(method):
    """Return SHA-256 of canonical UTF-8 JSON for a validated method."""
    data = json.dumps(method, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def load_method(method_path, registry_path, schema_path):
    method = _read(method_path)
    validate_method(method, _read(registry_path), _read(schema_path))
    return method, canonical_hash(method)


def manifest_method(method, registry, schema):
    """Return the stable method identity to include in an offline run manifest."""
    validate_method(method, registry, schema)
    return {"method_id": method["method_id"], "method_version": method["version"], "method_sha256": canonical_hash(method)}
