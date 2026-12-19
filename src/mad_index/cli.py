"""Local CLI. Exit 0 complete, 2 incomplete, 3 invalid, 4 operational failure."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import os
import shutil
import sqlite3
import tempfile

from .config import load_method
from .pipeline import canonical, run
from .registry import load_registry, permits_use
from .store import Store


def _read(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def _matches(folder, files):
    return folder.is_dir() and {p.name for p in folder.iterdir()} == set(files) and all((folder / n).is_file() and (folder / n).read_bytes() == data for n, data in files.items())


def _publish(folder, files):
    folder.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        if folder.exists():
            if not _matches(folder, files):
                raise ValueError("immutable artifact conflict")
            return
        temporary = Path(tempfile.mkdtemp(prefix=".staging-", dir=folder.parent))
        for name, data in files.items():
            (temporary / name).write_bytes(data)
        try:
            os.rename(temporary, folder)
        except OSError:
            if not folder.exists():
                raise
            if not _matches(folder, files):
                raise ValueError("immutable artifact conflict")
    finally:
        if temporary is not None and temporary.exists():
            shutil.rmtree(temporary)


def _files(manifest, artifacts):
    files = {"manifest.json": canonical(manifest), **{("report." + {"json": "json", "csv": "csv", "markdown": "md"}[key]) if key in ("json", "csv", "markdown") else key + ".json": value for key, value in artifacts.items()}}
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    files["hashes.json"] = canonical(hashes)
    return files, hashes


def _verify_prior(root, correction, manifest, store, registry, method):
    if correction is None:
        return
    prior_id = correction["supersedes"]
    if len(prior_id) != 64 or any(c not in "0123456789abcdef" for c in prior_id):
        raise ValueError("invalid prior release")
    prior = root / prior_id
    if not prior.is_dir():
        raise ValueError("prior release missing")
    hashes = _read(prior / "hashes.json")
    if (not isinstance(hashes, dict) or any(Path(name).name != name for name in hashes)
            or {p.name for p in prior.iterdir()} != set(hashes) | {"hashes.json"}):
        raise ValueError("invalid prior release")
    if any(hashlib.sha256((prior / name).read_bytes()).hexdigest() != digest for name, digest in hashes.items()):
        raise ValueError("prior release altered")
    identity = _read(prior / "identity.json")
    if hashlib.sha256(canonical(identity)).hexdigest() != prior_id:
        raise ValueError("invalid prior identity")
    old = identity["manifest"]
    if any(old[key] != manifest[key] for key in ("version", "config_sha256", "week_start", "vintage", "reference_inputs", "reference_coverage_start", "reference_coverage_end")):
        raise ValueError("incompatible prior release")
    actual_id, artifacts, _ = run(store, registry, method, old)
    expected, _ = _files(old, artifacts)
    if actual_id != prior_id or not _matches(prior, expected):
        raise ValueError("prior release does not replay")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="mad-index")
    parser.add_argument("command", choices=["validate-config", "collect", "normalize", "build-baseline", "score", "render", "validate-release", "replay"])
    parser.add_argument("--method", default="methodology/experimental-2.yaml")
    parser.add_argument("--schema", default="methodology/method.schema.json")
    parser.add_argument("--registry", default="sources/registry.yaml")
    parser.add_argument("--manifest")
    parser.add_argument("--blobs")
    parser.add_argument("--history")
    parser.add_argument("--output")
    parser.add_argument("--status")
    parser.add_argument("--source")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args(argv)
    status = {"status": "invalid", "release_id": None}
    code = 3
    status_safe = True
    try:
        if args.status:
            target = Path(args.status).resolve()
            protected = [args.method, args.schema, args.registry, args.manifest, args.history]
            if any(value and target == Path(value).resolve() for value in protected):
                status_safe = False
                raise ValueError("status overlaps input")
            if args.blobs and target.is_relative_to(Path(args.blobs).resolve()):
                status_safe = False
                raise ValueError("status inside blobs")
            if args.output:
                root = Path(args.output).resolve()
                if target.is_relative_to(root) and len(target.relative_to(root).parts) >= 2:
                    status_safe = False
                    raise ValueError("status inside output artifact")
        method, cfg = load_method(args.method, args.registry, args.schema)
        registry = load_registry(args.registry)
        if args.command == "validate-config":
            status = {"status": "complete", "config_sha256": cfg}
            code = 0
        elif args.command == "collect":
            source = next((s for s in registry["sources"] if s["source_id"] == args.source), None)
            if source is None or not permits_use(source, "retrieval"):
                raise ValueError("collection denied")
            raise ValueError("no network transport configured")
        else:
            if not all((args.manifest, args.blobs, args.history, args.output)):
                raise ValueError("manifest, store and output required")
            if args.command == "replay" and not args.offline:
                raise ValueError("replay requires --offline")
            if not Path(args.history).is_file() or not Path(args.blobs).is_dir():
                raise OSError("store unavailable")
            manifest = _read(args.manifest)
            store = Store(args.blobs, args.history)
            try:
                _verify_prior(Path(args.output), manifest.get("correction"), manifest, store, registry, method)
                release_id, artifacts, state = run(store, registry, method, manifest)
            finally:
                store.close()
            folder = Path(args.output) / release_id
            if args.status and Path(args.status).resolve().is_relative_to(folder.resolve()):
                status_safe = False
                raise ValueError("status inside release")
            files, hashes = _files(manifest, artifacts)
            if args.command in ("replay", "validate-release"):
                if not _matches(folder, files):
                    raise ValueError("release mismatch")
            elif args.command != "render":
                stage = {"normalize": ["normalized.json"], "build-baseline": ["reference_" + m["id"] + ".json" for m in method["metrics"]], "score": ["score.json"]}[args.command]
                stage_id = hashlib.sha256(canonical(manifest)).hexdigest()
                _publish(Path(args.output) / "stages" / stage_id / args.command, {name: files[name] for name in stage})
            else:
                _publish(folder, files)
            status = {"status": state, "release_id": release_id, "hashes": hashes}
            code = 0 if state == "complete" else 2
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        status = {"status": "invalid", "reason": "invalid_input"}
    except (OSError, PermissionError, sqlite3.DatabaseError):
        status = {"status": "operational_failure", "reason": "storage_or_access"}
        code = 4
    if args.status and status_safe:
        try:
            Path(args.status).write_bytes(canonical(status) + b"\n")
        except OSError:
            return 4
    print(json.dumps(status, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
