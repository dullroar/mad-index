"""Run me when: I acquire the approved provisional-domain source batch.

Use Windows curl with certificate verification and frozen HTTPS URLs. Keep raw
data and receipts in a new external directory. No source parse or old data read.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import time


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def capture(protocol_path, destination):
    protocol_bytes = protocol_path.read_bytes()
    protocol = json.loads(protocol_bytes)
    config = protocol["acquisition"]
    inputs = protocol["inputs"]
    if len(inputs) != config["requests"] or sum(i["limit"] for i in inputs) > config["total_bytes"]:
        raise ValueError("invalid acquisition budget")
    destination.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    entries = []
    for item in inputs:
        name, url, limit = item["name"], item["url"], item["limit"]
        if Path(name).name != name or not url.startswith("https://"):
            raise ValueError("invalid acquisition input")
        record = {"name": name, "url": url, "started_at": utc_now(), "limit": limit}
        pending = destination / (name + ".partial")
        headers = destination / (name + ".headers")
        remaining = int(config["total_seconds"] - (time.monotonic() - start))
        if remaining > 0:
            try:
                result = subprocess.run([
                    "curl.exe", "--silent", "--show-error", "--fail", "--proto", "=https",
                    "--max-redirs", "0", "--max-time", str(min(config["per_request_seconds"], remaining)),
                    "--max-filesize", str(limit), "--dump-header", str(headers),
                    "--output", str(pending), "--write-out", "%{http_code}", url,
                ], capture_output=True, text=True, timeout=min(config["per_request_seconds"], remaining) + 5)
                record.update(exit_code=result.returncode, http_status=result.stdout.strip(),
                              error=result.stderr.strip())
                if result.returncode == 0 and result.stdout.strip() == "200" and pending.is_file():
                    count = pending.stat().st_size
                    if 0 < count <= limit:
                        record.update(bytes=count, sha256=hashlib.sha256(pending.read_bytes()).hexdigest())
                        pending.rename(destination / name)
            except subprocess.TimeoutExpired:
                record["error"] = "process_timeout"
        else:
            record["error"] = "batch_time_limit"
        record["received_at"] = utc_now()
        record["accepted"] = "sha256" in record
        entries.append(record)
        print(f"{name}: {record.get('http_status', 'unavailable')} {record.get('bytes', 0)} bytes", flush=True)
        (destination / "receipt.json").write_text(json.dumps({
            "protocol_sha256": hashlib.sha256(protocol_bytes).hexdigest(),
            "entries": entries,
        }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("protocol", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    capture(args.protocol, args.destination)
