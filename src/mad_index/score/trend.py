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
        return (item.method_id, item.method_version, item.config_hash, item.vintage, item.target, item.synthetic_test,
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
    domain_trends = {}
    for current in latest.domains:
        def domain_value(item):
            if identity(item) != identity(latest):
                return None
            return next((d.percentile for d in item.domains if d.metric == current.metric), None)
        previous = next((item for item in reversed(ordered[:-1]) if domain_value(item) is not None), None)
        domain_gap = ((latest.start - previous.start).days // 7 - 1) if previous and current.percentile is not None else None
        domain_change = current.percentile - domain_value(previous) if domain_gap is not None else None
        four = next((item for item in ordered if item.start == latest.start - timedelta(weeks=4)), None)
        four_change = current.percentile - domain_value(four) if four and current.percentile is not None and domain_value(four) is not None else None
        tail_values = [domain_value(item) for item in tail]
        domain_mean = (sum(tail_values, Fraction()) / 4 if len(tail) == 4 and all(v is not None for v in tail_values)
                       and all(b.start - a.start == timedelta(days=7) for a, b in zip(tail, tail[1:])) else None)
        domain_trends[current.metric] = {"change": domain_change, "gap_weeks": domain_gap,
                                         "four_week_change": four_change, "four_week_mean": domain_mean}
    return {"change": change, "gap_weeks": gap, "four_week_mean": mean, "domains": domain_trends,
            "history": tuple((item.start, item.value, item.coverage, item.target) for item in ordered)}
