"""Independent identity oracle for pinned pipeline goldens.

Future six-domain tests can reuse this oracle with their own pinned references.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def package_hash(package):
    files = {p.relative_to(package).as_posix(): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
             for p in sorted(package.rglob("*.py"))}
    return digest(files)


def expected(name, manifest, package):
    golden = json.loads((ROOT / "tests/golden/pipeline" / (name + ".json")).read_bytes())
    references = {d["metric"]: d["reference"]["hash"] for d in golden["domains"]}
    registry = json.loads((ROOT / "sources/registry.yaml").read_text(encoding="utf-8"))
    identity = {"manifest": manifest, "references": references, "registry_sha256": digest(registry),
                "code_sha256": package_hash(package), "schema_version": 1}
    golden["release_id"] = digest(identity)
    golden["manifest_ref"] = digest(manifest)
    golden["correction"] = manifest["correction"]
    return canonical(golden) + b"\n"
