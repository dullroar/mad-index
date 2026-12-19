"""Typed weekly calculations and checked containers of original response bytes."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from fractions import Fraction
import base64
import hashlib
import json
from decimal import Decimal
from urllib.parse import urlencode, urlsplit


@dataclass(frozen=True)
class WeeklyMeasurement:
    start: date
    value: int | Fraction | None
    expected_count: int
    valid_count: int
    reason: str | None
    coverage_start: date
    coverage_end: date
    diagnostics: tuple[tuple[str, int], ...] = ()
    missing_dates: tuple[date, ...] = ()


@dataclass(frozen=True)
class Page:
    label: str
    endpoint: str
    params: dict
    receipt_utc: datetime
    sha256: str
    data: dict


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _nonfinite(_):
    raise ValueError("nonfinite JSON")


def _json(data):
    return json.loads(data, object_pairs_hook=_object, parse_float=Decimal,
                      parse_constant=_nonfinite)


def read_pages(data, source_id, *, byte_cap, page_cap):
    """Verify original response digests, receipt identities and scoped metadata.

    Source adapters must separately validate the exact endpoint and parameters,
    response schema, page coverage, and date range.
    """
    if not isinstance(data, bytes) or len(data) > byte_cap * 2 + 1_000_000:
        raise ValueError("invalid bundle size")
    bundle = _json(data)
    if (not isinstance(bundle, dict) or set(bundle) != {"version", "source_id", "pages"}
            or type(bundle["version"]) is not int or bundle["version"] != 1
            or bundle["source_id"] != source_id or not isinstance(bundle["pages"], list)
            or not 0 < len(bundle["pages"]) <= page_cap):
        raise ValueError("invalid bundle envelope")
    pages = {}
    total = 0
    for item in bundle["pages"]:
        if (not isinstance(item, dict) or set(item) != {"label", "url", "params", "receipt_utc", "sha256", "data_base64"}
                or not all(isinstance(item[k], str) and item[k] for k in ("label", "url", "receipt_utc", "sha256", "data_base64"))
                or item["label"] in pages or not isinstance(item["params"], dict)
                or any(type(k) is not str or type(v) not in (str, int) for k, v in item["params"].items())):
            raise ValueError("invalid page evidence")
        parsed = urlsplit(item["url"])
        endpoint = parsed._replace(query="", fragment="").geturl()
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
                or parsed.password is not None or parsed.fragment
                or sorted(parsed.query.split("&")) != sorted(urlencode(item["params"]).split("&"))):
            raise ValueError("page URL and parameters disagree")
        received = datetime.fromisoformat(item["receipt_utc"])
        if received.utcoffset() != timedelta(0):
            raise ValueError("page receipt must be UTC")
        raw = base64.b64decode(item["data_base64"], validate=True)
        total += len(raw)
        if total > byte_cap or hashlib.sha256(raw).hexdigest() != item["sha256"]:
            raise ValueError("page size or digest mismatch")
        payload = _json(raw)
        if not isinstance(payload, dict):
            raise ValueError("invalid page response")
        pages[item["label"]] = Page(item["label"], endpoint, item["params"], received,
                                    item["sha256"], payload)
    return pages
