"""Source-isolated immutable snapshots and append-only retrieval records.

Callers must supply a validated registry source and schema validator. No network
access occurs here. Metadata and blobs belong in separate external directories.
"""

import hashlib
import json
import os
import re
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from .registry import permits_use


def utc(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return value.astimezone(timezone.utc).isoformat()


def request_label(url):
    """Keep only scheme and host; discard user info, path, query and fragment."""
    parsed = urlsplit(url)
    if parsed.scheme not in ("https", "http") or not parsed.hostname:
        raise ValueError("invalid request URL")
    # Paths can contain credentials too; retain only the host.
    return parsed.scheme + "://" + parsed.hostname.lower() + "/[redacted]"


class Store:
    def __init__(self, blob_root, history_path):
        self.root = Path(blob_root)
        self.root.mkdir(parents=True, exist_ok=True)
        history_path = Path(history_path)
        history_path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(history_path)
        self.db.execute("CREATE TABLE IF NOT EXISTS retrievals (id INTEGER PRIMARY KEY, record TEXT NOT NULL)")
        self.db.execute("CREATE TRIGGER IF NOT EXISTS no_update BEFORE UPDATE ON retrievals BEGIN SELECT RAISE(ABORT, 'append only'); END")
        self.db.execute("CREATE TRIGGER IF NOT EXISTS no_delete BEFORE DELETE ON retrievals BEGIN SELECT RAISE(ABORT, 'append only'); END")
        self.db.commit()

    def close(self):
        self.db.close()

    def records(self):
        return [dict(json.loads(record), retrieval_id=identifier)
                for identifier, record in self.db.execute("SELECT id, record FROM retrievals ORDER BY id")]

    def _append(self, record):
        with self.db:
            cur = self.db.execute("INSERT INTO retrievals(record) VALUES (?)", (json.dumps(record, sort_keys=True),))
        return cur.lastrowid

    def _path(self, source_id, digest):
        if not re.fullmatch(r"[a-z0-9_]+", source_id) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("invalid source or digest")
        return self.root / source_id / digest

    def read(self, source, digest):
        if not permits_use(source, "replay"):
            raise PermissionError("replay denied")
        data = self._path(source["source_id"], digest).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("corrupt blob")
        return data

    def record(self, source, data, *, run_id, source_version, config_hash,
               retrieved_at, source_release_at, schema, validator, request,
               expected_length=None, expected_hash=None, status="ok", failure=None,
               requested_start=None, requested_end=None, result_code=None, record_count=None):
        """Append one attempt. Failed attempts never expose a blob or observation.

        Offline import uses the same method with retained, authorized bytes and
        original retrieval metadata. It requires retention and transformation,
        not permission for a new network request.
        """
        if not permits_use(source, "retention") or not permits_use(source, "transformation"):
            raise PermissionError("local use denied")
        for value in (run_id, source_version, schema):
            if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", value):
                raise ValueError("invalid provenance identifier")
        if not isinstance(config_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", config_hash):
            raise ValueError("invalid config hash")
        if result_code is not None and (type(result_code) is not int or not 100 <= result_code <= 599):
            raise ValueError("invalid result code")
        if record_count is not None and (type(record_count) is not int or record_count < 0):
            raise ValueError("invalid record count")
        source_id = source["source_id"]
        self._path(source_id, "0" * 64)
        record = {"run_id": run_id, "source_id": source_id, "source_version": source_version,
                  "config_hash": config_hash, "retrieved_at": utc(retrieved_at),
                  "first_seen_at": utc(retrieved_at),
                  "source_release_at": utc(source_release_at) if source_release_at else None,
                  "schema": schema, "request": request_label(request), "status": "failed",
                  "requested_start": utc(requested_start) if requested_start else None,
                  "requested_end": utc(requested_end) if requested_end else None,
                  "result_code": result_code, "record_count": None, "rights": "local allowed",
                  "failure": None, "length": None, "sha256": None, "locator": None}
        # Failure strings come from a fixed vocabulary, never transport exceptions.
        reason = failure if failure in {"timeout", "transport", "http", "truncated", "schema", "corrupt", "storage"} else "transport"
        if result_code is not None and result_code != 200:
            record["failure"] = "http"
            return self._append(record)
        if source_release_at and source_release_at > retrieved_at:
            record["failure"] = "invalid_release_time"
            return self._append(record)
        if status != "ok" or not isinstance(data, bytes):
            record["failure"] = reason
            return self._append(record)
        digest = hashlib.sha256(data).hexdigest()
        if expected_length is not None and len(data) != expected_length:
            record["failure"] = "truncated"
        elif expected_hash is not None and digest != expected_hash:
            record["failure"] = "corrupt"
        else:
            try:
                if validator(data) is not True:
                    raise ValueError("invalid schema")
            except Exception:
                record["failure"] = "schema"
        if record["failure"]:
            return self._append(record)
        path = self._path(source_id, digest)
        temporary = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                    raise ValueError("corrupt existing blob")
            else:
                with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
                    temporary = Path(stream.name)
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
                # Hard link is atomic and never replaces an existing blob.
                try:
                    os.link(temporary, path)
                except FileExistsError:
                    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                        raise ValueError("corrupt existing blob")
            record.update(status="ok", length=len(data), sha256=digest, record_count=record_count,
                          locator=source_id + "/" + digest)
        except (OSError, ValueError):
            record["failure"] = "storage"
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    record.update(status="failed", failure="storage", length=None,
                                  sha256=None, locator=None, record_count=None)
        return self._append(record)
