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
        if type(value) is not type(expected) or canonical_hash(value) != canonical_hash(expected):
            raise ValueError("unsupported method value")
    elif schema.get("type") == "string":
        if not isinstance(value, str) or re.fullmatch(schema["pattern"], value) is None:
            raise ValueError("invalid method version")
    else:
        raise ValueError("unsupported schema")


_SCHEMAS = {
    "MAD-experimental-2": ("method.schema.json", "a78d88c073addc39d9ef1cd534bc443b3f49beb211724955c24d1fabd7699b49"),
    "MAD-experimental-3": ("experimental-3.schema.json", "015d2edfce97153cc1e90a8ede57d2fb9ca55422d6d69bd8c43a508bc9dc6e28"),
    "MAD-experimental-6": ("experimental-6.schema.json", "632177e903fd6a87562159995790ffd087106a02d75db77f9ffcad24476f3d28"),
}
_REGISTRY_IDS = {
    "MAD-experimental-2": {"cisa_kev", "ofr_fsi", "ioda", "gdacs", "imf_portwatch", "acled"},
    "MAD-experimental-3": {"cisa_kev", "ofr_fsi", "gfz_kp"},
    "MAD-experimental-6": {"cisa_kev", "ofr_fsi", "gfz_kp", "ioda_bgp", "stb_rail", "ucdp_ged"},
}


_METHOD_HASHES = {
    "MAD-experimental-2": "c050fc976d77a4bef6d5936c1bf393ea904194129deefd7af91ded81d30cbf31",
    "MAD-experimental-3": "59128bb60654f646d05045d5d14af185e7e928d669bb5a26a7f6ac00f8e29bec",
    "MAD-experimental-6": "4c55aba758be7176a67340da5e0cd9e371992cea7b99301018574457c63e541a",
}


def validate_roster(method):
    """Validate the complete supported method and return ordered metric IDs.

    This does not validate source rights. Call validate_method for registry use.
    """
    if not isinstance(method, dict) or method.get("method_id") not in _METHOD_HASHES:
        raise ValueError("unsupported method")
    version = method.get("version")
    if not isinstance(version, str) or re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version) is None:
        raise ValueError("invalid method version")
    normalized = dict(method, version="1.0.0")
    if canonical_hash(normalized) != _METHOD_HASHES[method["method_id"]]:
        raise ValueError("unsupported method values")
    return tuple(metric["id"] for metric in method["metrics"])


def validate_method(method, registry, schema):
    """Validate method structure and its offline source permissions."""
    validate_roster(method)
    if canonical_hash(schema) != _SCHEMAS[method["method_id"]][1]:
        raise ValueError("unsupported schema")
    _check(method, schema)
    validate_registry(registry)
    if {item["source_id"] for item in registry["sources"]} != _REGISTRY_IDS[method["method_id"]]:
        raise ValueError("unsupported registry pairing")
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
