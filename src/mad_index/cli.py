"""Local CLI. Exit 0 complete, 2 incomplete, 3 invalid, 4 operational failure."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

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
    try:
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
                release_id, artifacts, state = run(store, registry, method, manifest)
            finally:
                store.close()
            folder = Path(args.output) / release_id
            files = {"manifest.json": canonical(manifest), **{("report." + {"json": "json", "csv": "csv", "markdown": "md"}[key]) if key in ("json", "csv", "markdown") else key + ".json": value for key, value in artifacts.items()}}
            hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
            files["hashes.json"] = canonical(hashes)
            if args.command in ("replay", "validate-release"):
                if not folder.is_dir() or any(not (folder / name).is_file() or (folder / name).read_bytes() != data for name, data in files.items()):
                    raise ValueError("release mismatch")
            else:
                folder.mkdir(parents=True, exist_ok=True)
                for name, data in files.items():
                    path = folder / name
                    try:
                        with path.open("xb") as stream:
                            stream.write(data)
                    except FileExistsError:
                        if path.read_bytes() != data:
                            raise ValueError("immutable artifact conflict")
            status = {"status": state, "release_id": release_id, "hashes": hashes}
            code = 0 if state == "complete" else 2
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        status = {"status": "invalid", "reason": "invalid_input"}
    except (OSError, PermissionError):
        status = {"status": "operational_failure", "reason": "storage_or_access"}
        code = 4
    if args.status:
        try:
            Path(args.status).write_bytes(canonical(status) + b"\n")
        except OSError:
            return 4
    print(json.dumps(status, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
