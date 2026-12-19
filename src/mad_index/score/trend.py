"""Comparisons require identical methods, references and complete weeks."""
from datetime import timedelta
from fractions import Fraction
from .composite import Composite


def summarize(history):
    """Report latest change and strict consecutive four-week mean; preserve gaps."""
    if not history or any(not isinstance(item, Composite) for item in history):
        raise ValueError("composite history required")
    ordered = sorted(history, key=lambda item: item.start)
    if len({item.start for item in ordered}) != len(ordered):
        raise ValueError("duplicate week")
    latest = ordered[-1]
    def identity(item):
        return (item.method_id, item.method_version, item.config_hash, item.vintage, item.target,
                tuple((d.metric, d.reference_hash) for d in item.domains))
    def comparable(item):
        return item.value is not None and item.coverage == item.target and identity(item) == identity(latest)
    change = None
    gap = None
    if latest.value is not None:
        previous = next((item for item in reversed(ordered[:-1]) if comparable(item)), None)
        if previous:
            gap = (latest.start - previous.start).days // 7 - 1
            change = latest.value - previous.value
    tail = ordered[-4:]
    mean = None
    if len(tail) == 4 and all(comparable(item) for item in tail) and all(b.start - a.start == timedelta(days=7) for a, b in zip(tail, tail[1:])):
        mean = sum((item.value for item in tail), Fraction()) / 4
    return {"change": change, "gap_weeks": gap, "four_week_mean": mean,
            "history": tuple((item.start, item.value, item.coverage, item.target) for item in ordered)}
