"""Offline weekly aggregates from the NVD 2.0 annual feeds. Retain no CVE details."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import gzip
import hashlib
import json
import re


def _records(stream, meta):
    # The largest annual file exceeds 600 MB. Decode one object at a time.
    decoder = json.JSONDecoder(parse_float=Decimal)
    digest = hashlib.sha256()
    size = 0

    def chunk():
        nonlocal size
        raw = stream.read(262144)
        size += len(raw)
        if size > int(meta["size"]) or size > 1_000_000_000:
            raise ValueError("NVD size exceeded")
        digest.update(raw)
        return raw

    buf = chunk()
    marker = re.search(rb'"vulnerabilities"\s*:\s*\[', buf)
    if not marker:
        raise ValueError("missing NVD array")
    head = json.loads(buf[:marker.end()] + b"]}")
    if (head["format"], head["version"], head["startIndex"], head["resultsPerPage"]) != (
            "NVD_CVE", "2.0", 0, head["totalResults"]):
        raise ValueError("partial NVD feed")
    from codecs import getincrementaldecoder
    utf8 = getincrementaldecoder("utf-8")()
    text = utf8.decode(buf[marker.end():])
    pos = 0
    for index in range(head["totalResults"]):
        while True:
            match = re.compile(r"\s*,\s*" if index else r"\s*").match(text, pos)
            if match:
                try:
                    record, pos = decoder.raw_decode(text, match.end())
                    break
                except json.JSONDecodeError:
                    pass
            more = chunk()
            if not more or len(text) - pos > 16_000_000:
                raise ValueError("invalid or incomplete NVD record")
            text = text[pos:] + utf8.decode(more)
            pos = 0
        yield record["cve"]
    tail = text[pos:] + utf8.decode(chunk(), final=True)
    if (not re.fullmatch(r"\s*]\s*}\s*", tail) or size != int(meta["size"])
            or digest.hexdigest() != meta["sha256"].lower()):
        raise ValueError("NVD roster or checksum mismatch")


def rating(metrics):
    """Choose the highest available version, then Primary, then NVD, then source ID."""
    for key, version in (("cvssMetricV40", "4.0"), ("cvssMetricV31", "3.1"), ("cvssMetricV30", "3.0")):
        candidates = {}
        for record in metrics.get(key, []):
            data = record["cvssData"]
            score = data["baseScore"]
            if (data["version"] != version or type(score) not in (Decimal, int)
                    or not 0 <= score <= 10 or record["type"] not in ("Primary", "Secondary")):
                raise ValueError("invalid CVSS metric")
            source = record["source"]
            order = (record["type"] != "Primary", source != "nvd@nist.gov", source)
            if candidates.setdefault(order, score) != score:
                raise ValueError("conflicting source scores")
        if candidates:
            return version, candidates[min(candidates)]
    return None, None


def aggregate(records, start, end):
    weeks = {start + timedelta(days=i): Counter() for i in range(0, (end-start).days, 7)}
    seen = set()
    for record in records:
        published = datetime.fromisoformat(record["published"])
        if published.tzinfo is not None:
            published = published.astimezone(timezone.utc)
        day = published.date()
        if not start <= day < end or record["vulnStatus"] == "Rejected":
            continue
        if record["id"] in seen:
            raise ValueError("duplicate CVE")
        seen.add(record["id"])
        counts = weeks[day - timedelta(days=day.weekday())]
        counts["published"] += 1
        version, score = rating(record["metrics"])
        if score is not None:
            counts["rated"] += 1
            counts[version] += 1
            counts["critical"] += int(score >= 9)
    return {day.isoformat(): {"published": c["published"], "rated": c["rated"],
                              "critical": c["critical"] if c["rated"] else None,
                              "unrated": c["published"] - c["rated"],
                              "versions": {v: c[v] for v in ("4.0", "3.1", "3.0")}}
            for day, c in weeks.items()}


def study(directory):
    receipts = {}

    def records():
        for year in range(2002, 2027):
            lines = (directory / f"nvd-{year}.meta").read_text(encoding="utf-8").splitlines()
            meta = dict(line.split(":", 1) for line in lines if line.strip())
            path = directory / f"nvd-{year}.json.gz"
            # NVD only republishes changed years. Old ID years can predate the study end.
            changed = datetime.fromisoformat(meta["lastModifiedDate"]).date()
            if (path.stat().st_size != int(meta["gzSize"])
                    or (year >= 2023 and changed < date(2026, 12, 14))):
                raise ValueError(f"stale or truncated NVD feed {year}")
            with gzip.open(path) as stream:
                yield from _records(stream, meta)
            receipts[str(year)] = meta

    weeks = aggregate(records(), date(2023, 1, 2), date(2026, 12, 14))
    return {"feeds": receipts, "weeks": weeks}
