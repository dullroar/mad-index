"""Bounded transport injection; no implicit network implementation."""

from urllib.parse import urlsplit
from ..registry import permits_use


def retrieve(store, source, transport, *, url, max_bytes, timeout, **metadata):
    """Perform one authorized request; transport returns (status, bytes, length)."""
    if not permits_use(source, "retrieval"):
        raise PermissionError("retrieval denied")
    if url != source["endpoint"] or urlsplit(url).scheme != "https":
        raise ValueError("endpoint not allowlisted")
    if type(max_bytes) is not int or max_bytes <= 0 or timeout <= 0:
        raise ValueError("invalid bounds")
    try:
        status, data, length = transport(url, max_bytes=max_bytes, timeout=timeout)
        if status != 200:
            return store.record(source, None, request=url, status="failed", failure="http", result_code=status, **metadata)
        if not isinstance(data, bytes) or len(data) > max_bytes or length is None or length != len(data):
            return store.record(source, None, request=url, status="failed", failure="truncated", result_code=status, **metadata)
        return store.record(source, data, request=url, expected_length=length, result_code=status, **metadata)
    except TimeoutError:
        return store.record(source, None, request=url, status="failed", failure="timeout", **metadata)
    except OSError:
        return store.record(source, None, request=url, status="failed", failure="transport", **metadata)
