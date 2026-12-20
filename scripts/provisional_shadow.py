"""Run me when: I capture one approved private provisional shadow slot.

Use Windows curl with Schannel. Run --dry-run without network. The identity
file pins the protocol, calendar, runner and two parser files. Raw data stay
outside the repository. A claimed slot is never retried or backdated.
"""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import provisional_gfz as gfz
import provisional_gpr as gpr

UTC = timezone.utc
FIRST = datetime(2027, 1, 1, 18, tzinfo=UTC)
SLOTS = tuple(FIRST + timedelta(weeks=i) for i in range(8))
INPUTS = (
    ("gfz-live-previous.wdc", "https://kp.gfz.de/fileadmin/files_for_gfz_cms/pqlyymm.wdc", 100_000),
    ("gfz-live-current.wdc", "https://kp.gfz.de/fileadmin/files_for_gfz_cms/qlyymm.wdc", 100_000),
    ("gpr-daily.xls", "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls", 6_000_000),
)
IDENTITY_FILES = {
    "protocol": "plans/provisional-domains/protocol.json",
    "calendar": "methodology/shadow-calendar-2027.json",
    "runner": "scripts/provisional_shadow.py",
    "gfz_parser": "scripts/provisional_gfz.py",
    "gpr_parser": "scripts/provisional_gpr.py",
}


def now_utc():
    return datetime.now(UTC)


def verify_identity(path, expected_sha256):
    raw = path.read_bytes()
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256) or hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("identity digest mismatch")
    identity = json.loads(raw)
    if not isinstance(identity, dict) or set(identity) != set(IDENTITY_FILES):
        raise ValueError("invalid identity roster")
    for key, filename in IDENTITY_FILES.items():
        if not isinstance(identity[key], str) or not re.fullmatch(r"[0-9a-f]{64}", identity[key]) or hashlib.sha256((REPO / filename).read_bytes()).hexdigest() != identity[key]:
            raise ValueError("frozen file mismatch")
    protocol = json.loads((REPO / IDENTITY_FILES["protocol"]).read_bytes())
    listed = {x["name"]: (x["url"], x["limit"]) for x in protocol["inputs"]}
    if any(listed.get(name) != (url, limit) for name, url, limit in INPUTS):
        raise ValueError("source scope mismatch")
    return identity


def _write(path, value):
    temp = path.with_suffix(".tmp")
    with temp.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")
        stream.flush()
    temp.replace(path)


def fetch(url, destination, limit, timeout):
    """Use the Windows system curl with HTTPS verification and no redirects."""
    headers = destination.with_suffix(destination.suffix + ".headers")
    result = subprocess.run([r"C:\Windows\System32\curl.exe", "--silent", "--show-error", "--fail",
        "--proto", "=https", "--max-redirs", "0", "--max-time", str(timeout),
        "--max-filesize", str(limit), "--dump-header", str(headers), "--output", str(destination),
        "--write-out", "%{http_code}", url], capture_output=True, text=True, timeout=timeout + 2)
    if result.returncode != 0 or result.stdout.strip() != "200" or not destination.is_file():
        raise ValueError("transport_failed")
    raw = destination.read_bytes()
    if not 0 < len(raw) <= limit:
        raise ValueError("response_size_invalid")
    # curl detects an incomplete Content-Length. Require a length as explicit
    # completeness evidence; compressed/chunked unknown bodies are withheld.
    blocks = headers.read_bytes().decode("iso-8859-1").replace("\r\n", "\n").split("\n\n")
    lines = blocks[-2].splitlines() if len(blocks) >= 2 else []
    lengths = [line.split(":", 1)[1].strip() for line in lines if line.lower().startswith("content-length:")]
    if len(lengths) != 1 or not lengths[0].isdigit() or int(lengths[0]) != len(raw):
        raise ValueError("response_length_unverified")
    return raw


def _month_start(day):
    return day.replace(day=1)


def _previous_month(day):
    return (_month_start(day) - timedelta(days=1)).replace(day=1)


def _live_current(raw, month, today):
    """Accept a single partial receipt-day row as zero complete days."""
    try:
        return gfz.parse_wdc(raw, month.year, mode="live", start=month,
                             end=today + timedelta(days=1), as_of=today)
    except ValueError:
        lines = raw.decode("ascii").splitlines()
        if (len(lines) != 1 or not 28 <= len(lines[0]) < 62 or today != month
                or lines[0][:6] != f"{today.year % 100:2d}{today.month:2d}{today.day:2d}"):
            raise
        return {}


def capture(root, cutoff, identity_path, identity_sha256, *, clock=now_utc, reader=fetch):
    if cutoff not in SLOTS:
        raise ValueError("unknown slot")
    now = clock()
    if now < cutoff - timedelta(minutes=30):
        return "not_started"
    directory = root / cutoff.date().isoformat()
    try:
        directory.mkdir()
    except FileExistsError:
        return "already_claimed"
    summary = {"cutoff": cutoff.isoformat(), "status": "in_progress", "identity_sha256": identity_sha256,
               "attempts": [], "sources": {}}
    _write(directory / "status.json", summary)
    if now >= cutoff:
        summary["status"] = "missed"
        _write(directory / "status.json", summary)
        return "missed"
    try:
        verify_identity(identity_path, identity_sha256)
        captured = {}
        for name, url, limit in INPUTS:
            verify_identity(identity_path, identity_sha256)
            attempt = {"name": name, "url": url, "limit": limit, "started_at": clock().isoformat(), "status": "failed"}
            summary["attempts"].append(attempt)
            _write(directory / "status.json", summary)
            try:
                remaining = (cutoff - clock()).total_seconds()
                if remaining <= 0:
                    raise ValueError("cutoff_reached")
                raw = reader(url, directory / (name + ".partial"), limit, min(30, remaining))
                received = clock()
                if received >= cutoff:
                    raise ValueError("late_receipt")
                if not isinstance(raw, bytes) or not 0 < len(raw) <= limit:
                    raise ValueError("response_size_invalid")
                partial = directory / (name + ".partial")
                if partial.exists() and partial.read_bytes() != raw:
                    raise ValueError("response_bytes_changed")
                if not partial.exists():
                    partial.write_bytes(raw)
                partial.rename(directory / name)
                attempt.update(status="ok", receipt_utc=received.isoformat(), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
                captured[name] = (raw, received)
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                attempt.update(reason=type(exc).__name__ + ": " + str(exc)[:120], receipt_utc=clock().isoformat())
                partial = directory / (name + ".partial")
                if partial.is_file() and partial.stat().st_size <= limit:
                    damaged = partial.read_bytes()
                    attempt.update(bytes=len(damaged), sha256=hashlib.sha256(damaged).hexdigest(), partial=True)
            _write(directory / "status.json", summary)
        start = (cutoff - timedelta(days=11)).date()
        end = start + timedelta(days=7)
        summary.update(observation_start=start.isoformat(), observation_end_exclusive=end.isoformat())
        try:
            today = cutoff.date()
            month = _month_start(today)
            before = _previous_month(today)
            left, right = {}, {}
            if start < month:
                raw, received = captured[INPUTS[0][0]]
                if received.date() != today:
                    raise ValueError("wrong live receipt date")
                left = gfz.parse_wdc(raw, before.year, mode="live", start=before, end=month, as_of=today)
            if end > month:
                raw, received = captured[INPUTS[1][0]]
                if received.date() != today:
                    raise ValueError("wrong live receipt date")
                right = _live_current(raw, month, today)
            if set(left) & set(right):
                raise ValueError("overlapping live month records")
            days = {**left, **right}
            origin = {d: ("live_previous_month",) for d in left}
            origin.update({d: ("live_current_month",) for d in right})
            weekly = gfz.weekly(days, start, end)[0]
            summary["sources"]["gfz_nowcast"] = {"eligible": weekly["value"] is not None, **weekly,
                "origin": {d.isoformat(): list(v) for d, v in sorted(origin.items()) if start <= d < end}}
        except (KeyError, ValueError, TypeError) as exc:
            summary["sources"]["gfz_nowcast"] = {"eligible": False, "reason": "invalid_or_missing", "detail": type(exc).__name__}
        try:
            raw, received = captured[INPUTS[2][0]]
            days = gpr.parse_xls(raw)
            if any(day > received.date() for day in days):
                raise ValueError("future_observation")
            weekly = gpr.weekly(days, start, end)[0]
            summary["sources"]["gpr"] = {"eligible": weekly["value"] is not None, **weekly}
        except (KeyError, ValueError, TypeError) as exc:
            summary["sources"]["gpr"] = {"eligible": False, "reason": "invalid_or_missing", "detail": type(exc).__name__}
        summary["status"] = "captured"
        summary["finished_utc"] = clock().isoformat()
        summary["qualification"] = "private provisional values; cutoff and revision qualification pending"
        _write(directory / "status.json", summary)
        return "captured"
    except (OSError, ValueError, KeyError, TypeError) as exc:
        summary.update(status="interrupted", error=type(exc).__name__)
        _write(directory / "status.json", summary)
        return "interrupted"


def scheduled(root, identity_path, identity_sha256, *, clock=now_utc, reader=fetch):
    now = clock()
    for cutoff in SLOTS:
        if now >= cutoff:
            capture(root, cutoff, identity_path, identity_sha256, clock=clock, reader=reader)
    active = next((c for c in SLOTS if c - timedelta(minutes=30) <= now < c), None)
    return capture(root, active, identity_path, identity_sha256, clock=clock, reader=reader) if active else "no_active_slot"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--identity", type=Path, required=True)
    parser.add_argument("--identity-sha256", required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--scheduled", action="store_true")
    modes.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if any(not p.is_absolute() or p.resolve().is_relative_to(REPO) for p in (args.root, args.identity)):
        parser.error("root and identity must be absolute external paths")
    if args.dry_run:
        print(json.dumps([c.isoformat() for c in SLOTS]))
        return 0
    args.root.mkdir(parents=True, exist_ok=True)
    result = scheduled(args.root, args.identity, args.identity_sha256)
    print(result)
    return 1 if result == "interrupted" else 0


if __name__ == "__main__":
    raise SystemExit(main())
