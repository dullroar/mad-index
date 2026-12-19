"""Validate JSON-formatted YAML 1.2 registry documents without dependencies.

Only JSON syntax is accepted. Qualification is separate from routine fetching.
"""

import json
from datetime import date
from pathlib import Path

STATES = {"candidate", "approved", "suspended", "retired"}
USES = {"retrieval", "retention", "transformation", "aggregate_publication", "examples", "redistribution", "replay"}
FIELDS = {"id", "publisher", "url", "documentation", "endpoint", "scope", "origin", "schema_units_timestamps_version", "cadence_lag", "history", "missingness_revisions", "bias_dependencies_breaks", "limits_auth", "terms", "attribution", "storage_retention", "review_date", "maintainer", "status", "field_mapping", "denominator", "sample", "gaps", "permissions", "transition"}


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_registry(registry):
    """Reject invalid records and approvals without reviewed use evidence."""
    if not isinstance(registry, dict) or set(registry) != {"version", "sources"} or type(registry["version"]) is not int or registry["version"] != 1 or not isinstance(registry["sources"], list):
        raise ValueError("invalid registry envelope")
    ids = set()
    for item in registry["sources"]:
        if not isinstance(item, dict) or set(item) != FIELDS:
            raise ValueError("invalid source fields")
        if not all(_text(item[k]) for k in FIELDS - {"permissions", "transition"}):
            raise ValueError("source fields must be nonempty text")
        if item["id"] in ids:
            raise ValueError("duplicate source id")
        ids.add(item["id"])
        if item["status"] not in STATES:
            raise ValueError("unknown source state")
        perms = item["permissions"]
        if not isinstance(perms, dict) or set(perms) != USES:
            raise ValueError("invalid permissions")
        for permission in perms.values():
            if not isinstance(permission, dict) or set(permission) != {"decision", "evidence"} or permission["decision"] not in {"allowed", "denied", "unresolved"} or not _text(permission["evidence"]):
                raise ValueError("invalid permission")
            if permission["decision"] == "allowed" and permission["evidence"] in {"unresolved", "none"}:
                raise ValueError("allowed use requires evidence")
        transition = item["transition"]
        if not isinstance(transition, dict) or set(transition) != {"from", "reviewer", "date", "evidence"} or not all(_text(v) for v in transition.values()):
            raise ValueError("invalid transition")
        if item["status"] != "candidate":
            previous = transition["from"]
            allowed = {"approved": {"candidate", "suspended"}, "suspended": {"approved"}, "retired": {"candidate", "approved", "suspended"}}
            if previous not in allowed[item["status"]] or any(transition[k] in {"unresolved", "none"} for k in ("reviewer", "evidence")):
                raise ValueError("reviewed transition required")
            try:
                date.fromisoformat(transition["date"])
            except ValueError as exc:
                raise ValueError("transition date required") from exc
    return registry


def load_registry(path):
    return validate_registry(json.loads(Path(path).read_text(encoding="utf-8")))


def permits_use(source, use):
    """Unknown or unresolved uses fail closed; routine retrieval needs approval."""
    if use not in USES:
        return False
    try:
        validate_registry({"version": 1, "sources": [source]})
        return source["status"] == "approved" and source["permissions"][use]["decision"] == "allowed"
    except (ValueError, TypeError, KeyError):
        return False


def permits_routine_fetch(source):
    return permits_use(source, "retrieval")
