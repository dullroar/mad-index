"""Run me when: I rebuild the public HTML sample from the cleared weekly series."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
from html import escape
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from provisional_study import REPO, number
from mad_index.resilience import DOMAINS
from mad_index.score.composite import arithmetic_summary

PUBLIC = ("CYB-01", "HAZ-KP-NOW-01", "GEO-GPR-01")
LABEL = {**DOMAINS, "GEO-GPR-01": "GEO", "HAZ-KP-NOW-01": "Hazard"}
HIGH = 90
SAMPLE = REPO / "sample-dashboard.html"
SERIES = REPO / "docs/validation/sample-series.json"
CONTEXT = REPO / "docs/validation/geo-context.json"
CSS = REPO / "docs/validation/dashboard.css"
KEV = "https://www.cisa.gov/known-exploited-vulnerabilities-catalog"
GFZ = "https://kp.gfz.de/en/"
GPR = "https://www.matteoiacoviello.com/gpr.htm"
ESA = "https://www.esa.int/nl/articles/esa-monitoring-january-2026-space-weather-event"
NVD = "https://nvd.nist.gov/vuln/data-feeds"


def monday(day):
    day = date.fromisoformat(day)
    return (day - timedelta(days=day.weekday())).isoformat()


def contexts(events):
    notes = {}
    for event in events:
        week = monday(event["date"])
        if week in notes or not event["text"].strip() or len(event["text"]) > 200:
            raise ValueError("expected one short context per GEO week")
        link(event["url"], event["source"])
        notes[week] = event
    return notes


def link(url, label):
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname:
        raise ValueError("evidence link must use HTTPS")
    return f'<a href="{escape(url)}">{escape(label)}</a>'


def project(weeks, entries):
    """Construct a new allowlisted series. Never copy a full component or composite."""
    vendors = defaultdict(Counter)
    for item in entries:
        vendors[monday(item["dateAdded"])][item["vendorProject"]] += 1
    result = {}
    for row in weeks:
        week = row["week"]
        if monday(week) != week or week in result:
            raise ValueError("unexpected week")
        out = {}
        for key in PUBLIC:
            value = row["components"][key]
            rank, raw = number(value["percentile"]), number(value["raw"])
            if rank is None:
                out[key] = None
                continue
            if raw is None or not 0 <= rank <= 100:
                raise ValueError("invalid observation")
            out[key] = dict(rank=str(rank), observed=str(raw))
            if key == "CYB-01" and rank >= HIGH:
                by_vendor = vendors[week]
                if by_vendor.total() != raw:
                    raise ValueError("catalog and study disagree")
                out[key]["vendors"] = sorted(by_vendor.items(), key=lambda x: (-x[1], x[0]))[:2]
        result[week] = out
    return result


def fmt(x):
    return "NA" if x is None else f"{float(x):.1f}"


def explanation(key, week, item, notes):
    raw = Fraction(item["observed"])
    if key == "CYB-01":
        vendors = " and ".join(f"{escape(name)} ({n})" for name, n in item["vendors"])
        return (f'CISA added {raw} known exploited vulnerabilities, including entries for {vendors}. '
                + link(KEV, "CISA KEV"))
    if key == "HAZ-KP-NOW-01":
        extra = (" A solar eruption reached Earth on January 19. " + link(ESA, "ESA")
                 if week == "2026-01-19" else "")
        return f'Geomagnetic activity reached Kp 7 or above for {raw} hours. {link(GFZ, "GFZ")}{extra}'
    if key == "GEO-GPR-01":
        note = notes.get(week)
        if not note:
            return f'The seven-day mean of the newspaper attention index was {fmt(raw)}. {link(GPR, "GPR")}'
        return (f'{escape(note["text"])} {link(note["url"], note["source"])}'
                f' <small>Weekly GPR {fmt(raw)}</small>')
    if key == "FIN-01":
        return f'The OFR financial stress index averaged {fmt(raw)} across eligible trading days.'
    if key == "NET-BGP-VIS-01":
        return f'BGP visibility fell at least 10% below its baseline in {float(raw)*100:.2f}% of eligible country-hours.'
    if key == "LOG-STB-01":
        return f'Terminal dwell averaged {fmt(raw)} hours across the four rail systems.'
    raise ValueError("unknown metric")


def high_link(week, label, rank, detail, footnotes):
    tag = f"{week}-{label.lower()}"
    title = escape(f"{week} · {label} · {fmt(rank)}")
    footnotes.append(
        f'<li id="note-{tag}" tabindex="-1"><a class="return" href="#cell-{tag}" '
        f'aria-label="Return to {title}">{title} ↑</a><div>{detail}</div></li>')
    return (f'<a class="high" href="#note-{tag}" id="cell-{tag}" '
            f'aria-label="{title}. Read note {len(footnotes)}">{fmt(rank)}<sup>{len(footnotes)}</sup></a>')


def table(head, rows, label):
    headers = "".join(f'<th scope="col">{escape(k)}</th>' for k in head)
    return (f'<div class="scroll" tabindex="0" role="region" aria-label="{escape(label)}">'
            f'<table><thead><tr>{headers}</tr></thead><tbody>\n' + "\n".join(rows) + '\n</tbody></table></div>')


def tr(title, cells, attrs=""):
    return f'<tr{attrs}><th scope="row">{escape(title)}</th>' + "".join(f'<td>{x}</td>' for x in cells) + '</tr>'


def weekly(series, notes, private=None):
    metrics = tuple(DOMAINS) if private is not None else PUBLIC
    rows, footnotes, bands = [], [], []
    for week in sorted(series, reverse=True):
        items = series[week]
        ranks, cells, high = [], [], []
        for key in metrics:
            item = items[key]
            if item is None:
                cells.append("NA")
                continue
            rank = Fraction(item["rank"])
            ranks.append(rank)
            if rank >= HIGH:
                high.append(LABEL[key])
                cells.append(high_link(week, LABEL[key], rank, explanation(key, week, item, notes), footnotes))
            else:
                cells.append(fmt(rank))
        totals = arithmetic_summary(ranks, len(DOMAINS))
        score = (fmt(totals["value"]) if totals["value"] is not None
                 else fmt(totals["lower"]) + "–" + fmt(totals["upper"]))
        peak = max(ranks, default=None)
        peak_cell = fmt(peak)
        if high:
            leader = next(k for k in metrics if items[k] and Fraction(items[k]["rank"]) == peak)
            peak_cell = f'<a href="#note-{week}-{LABEL[leader].lower()}">{peak_cell}</a>'
        cells.extend([score, peak_cell, str(totals["breadth"])])
        if private is not None:
            r = private[week]
            cells.append(escape(" · ".join([r["observability"], *r["flags"], *r["alerts"]])))
        rows.append(tr(week, cells, f' id="week-{week}" data-high="{len(high)}"'))
        bands.append((week, high))
    head = ["Week of", *(LABEL[k] for k in metrics), "Score or bounds" if private is not None else "Bounds",
            "Peak", "At 90+"]
    if private is not None:
        head.append("Observations and alerts")
    return table(head, rows, "Weekly stress ranks"), footnotes, bands


def timeline(bands):
    links = []
    for week, high in reversed(bands):
        tip = f"{week} · " + (", ".join(high) if high else "No ranks at 90 or above")
        links.append(f'<a href="#week-{week}" title="{tip}" aria-label="{tip}" '
                     f'style="--n:{len(high)}"></a>')
    return ('<div class="timeline" aria-label="High ranks each week">' + "".join(links) +
            '</div><div class="axis"><span>Jan 5</span><span>Number of high ranks by week</span><span>Dec 7</span></div>')


def render(series, notes, private=None):
    if set(series) != {(date(2026, 1, 5) + timedelta(weeks=i)).isoformat() for i in range(49)}:
        raise ValueError("expected the 49 study weeks")
    sample = private is None
    by_week = None if sample else {r["week"]: r for r in private["weeks"]}
    weekly_table, footnotes, bands = weekly(series, notes, by_week)
    multi = sum(len(high) >= 2 for _, high in bands)
    active = sum(bool(high) for _, high in bands)
    mode = "Public sample" if sample else "Private study"
    scope = ("Finance, Internet and Logistics are withheld. Each can range from 0 to 100. "
             "Together they widen the six-domain bounds by 50 points."
             if sample else "Scores require all six domains. Missing ranks widen the bounds. "
             "Partial coverage and service alerts appear alongside the ranks.")
    cards = [("Weeks observed", len(bands)), ("Ranks of 90 or higher", len(footnotes)),
             ("Weeks with a high", active), ("Weeks with multiple highs", multi)]
    numbers = "".join(f'<div><dt>{title}</dt><dd>{n}</dd></div>' for title, n in cards)
    note_list = "\n".join(footnotes)
    more = "" if sample else private_sections(by_week) + trials(private)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MAD Index | Stress and observability · {mode}</title>
<style>
{CSS.read_text(encoding='utf-8').strip()}
</style>
</head>
<body><main>
<header id="top"><div class="kicker">MAD INDEX &nbsp; / &nbsp; {mode} &nbsp; / &nbsp; 2026</div>
<h1>Stress and observability</h1>
<p>January 5 – December 13, 2026 · Weekly retrospective · MAD-resilience-1</p></header>
<nav aria-label="Dashboard"><a href="#weekly">Weekly ranks</a><a href="#notes">High-rank notes</a>
{'' if sample else '<a href="#evidence">Additional evidence</a>'}<a href="#method">Method and sources</a></nav>
<dl>{numbers}</dl>
{timeline(bands)}
<section id="weekly"><h2>Weekly stress</h2>
<p><strong>Follow any highlighted rank of 90 or higher</strong> to see the evidence for that domain.
Try <a href="#week-2026-03-16">March 16</a> for three high ranks in one week.</p>
<p>{scope}</p>
<p>Peak and the count at 90+ use visible ranks only. A rank of 100 exceeds every eligible reference week.</p>
{weekly_table}</section>
<section id="notes"><h2>What happened that week?</h2>
<p>Each link returns to its own cell. Cyber counts catalog additions. Hazard counts hours of strong geomagnetic activity.
GEO tracks newspaper coverage. Its dated events provide context. The index cannot say how much any single event contributed.</p>
<ol>{note_list}</ol></section>
{more}
<footer id="method"><h2>Method and sources</h2>
<p><strong>Ranks measure historical stress.</strong> A score of 100 says nothing about the probability of
a future event. The reference runs from January 2, 2023 through December 28, 2025. A tie counts half. Each domain carries one sixth
of the score. Bounds use unrounded ranks and allow every unshown value to range from 0 to 100.</p>
<p>Weekly counts use the {link(KEV, "CISA Known Exploited Vulnerabilities catalog")}
({link("https://github.com/cisagov/kev-data/blob/develop/LICENSE", "CC0")}).
The addition date can differ from the first exploitation date.</p>
<p>Hazard counts three-hour intervals at Kp ≥7 from {link(GFZ, "GFZ German Research Centre for Geosciences")}
nowcasts, expressed in hours. See {link("https://doi.org/10.5880/Kp.0001", "the data")} and
{link("https://doi.org/10.1029/2020SW002641", "Matzka et al. (2021)")}.</p>
<p>GEO uses the seven-day mean of the {link(GPR, "daily Geopolitical Risk Index")} by
Dario Caldara and Matteo Iacoviello (2022). GFZ and GPR data are used under
{link("https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0")}. MAD groups the observations by week
and converts each measure to a percentile. Revised data may differ from the original releases.</p>
<a href="#top">Back to top ↑</a></footer></main></body></html>
"""

def private_sections(rows):
    """Keep private diagnostics separate from the public renderer."""
    def rate(a, b):
        return "NA" if not b else f"{100*a/b:.2f}%"

    result = ['<section id="evidence"><h2>Additional evidence</h2>',
              '<p>These observations do not change the six ranks. Sources include OFR FSI, Georgia Tech IODA '
              'and providers, STB EP 724, US BTS and NIST NVD.</p>']
    cyber, notes, air, gaps = [], [], [], []
    for week in sorted(rows, reverse=True):
        r = rows[week]
        c = r["critical"]
        rank = number(r["critical_percentile"])
        cell = fmt(rank)
        if rank is not None and rank >= HIGH:
            detail = (f'{c["critical"]:,} of {c["rated"]:,} rated CVEs scored at least 9.0 '
                      f'({rate(c["critical"], c["rated"])}). {c["unrated"]:,} lacked a rating. {link(NVD, "NIST")}')
            cell = high_link(week, "CVSS", rank, detail, notes)
        cyber.append(tr(week, [str(number(r["components"]["CYB-01"]["raw"])), str(c["published"]),
                               str(c["rated"]), rate(c["rated"], c["published"]), str(c["unrated"]),
                               str(c["critical"]) if c["rated"] else "NA", rate(c["critical"], c["rated"]), cell]))
        f = r["flights"]
        if f:
            full = f["days"] == 7
            air.append(tr(week, [str(f["days"]), str(f["scheduled"]), str(f["cancelled"]),
                                 rate(f["cancelled"], f["scheduled"]) if full else "NA", str(f["delayed"]),
                                 rate(f["delayed"], f["arrivals"]) if full and not f["unknown"] else "NA"]))
        if r["statuses"]["NET-BGP-VIS-01"] == "missing":
            gaps.append(tr(week, [str(r["network"].get(k, 0)) for k in
                                   ("eligible", "missing", "baseline", "all_missing_hours")]))
    result += ["<h3>Internet coverage</h3><p>Each week needs 756 of 840 country-hours and 135 per country. "
               "A gap can also invalidate later observations when fewer than 152 of the previous 168 hours are available.</p>",
               table(["Week", "Eligible", "Sample loss", "No baseline", "Hours lost in all five"], gaps, "Coverage"),
               "<p>The October 26 rail week failed the CSXT completeness review despite all four records arriving.</p>",
               "<h3>US air transport</h3><p>October reporting carriers. Rates require seven days. "
               "Delays of at least 15 minutes use measured arrivals. Cancellations use scheduled flights.</p>",
               table(["Week", "Days", "Scheduled", "Cancelled", "Rate", "Delayed", "Rate"], air, "BTS"),
               "<h3>Cyber cross-check</h3><p>Newly published CVEs by base severity, using CVSS v4.0, then v3.1, then v3.0. "
               "NIST does not endorse or certify this product.</p>",
               table(["Week", "KEV added", "Published", "Rated", "Coverage", "Unrated", "CVSS ≥9",
                      "Critical share", "Count rank"], cyber, "NVD"),
               "<ol>" + "\n".join(notes) + "</ol></section>"]
    return "\n".join(result)


def trials(data):
    events = []
    for record in data["events"]:
        e = record["event"]
        h, m = divmod(record["minutes"], 60)
        events.append(tr(f'P{record["tier"]}', [link(e["source"], e["provider"]),
                         escape(e["start"][:16].replace("T", " ")), ("≥" if e.get("minimum") else "") + f"{h}h {m:02}m",
                         escape(e["scope"]), "outage" if e["outage"] else "degradation"]))
    drops = []
    for k, a in data["network_reference"].items():
        b = data["network_comparison"][k]
        drops.append(tr(k+"%", [f'{a["positive"]}/{a["eligible"]}', f'{b["positive"]}/{b["eligible"]}', str(b["distinct"])]))
    comparisons = data["failover"]
    recovered = sum(t["status"] == "backup" for t in comparisons)
    matched = sum(t["matches_revision"] is True for t in comparisons)
    paired = [r for r in data["weeks"] if r["definitive_kp"] is not None]
    hours = sum(r["definitive_hours"] == r["components"]["HAZ-KP-NOW-01"]["raw"] for r in paired)
    same = sum(r["definitive_kp"] == r["components"]["HAZ-KP-NOW-01"]["percentile"] for r in paired)
    return ("<h3>Service incidents</h3><p>P1 means a broad multi-service outage of at least one hour. "
            "P2 covers other outages or multi-service disruptions of at least an hour. P3 covers the rest. "
            "The sample cannot establish uptime. AWS has a minimum window between two updates.</p>"
            + table(["Priority", "Provider", "Start UTC", "Window", "Scope", "Impact"], events, "Service incidents")
            + "<p>The Microsoft incident lasted 23 hours and 50 minutes. Even a 1% routing threshold missed it.</p>"
            + "<h3>BGP sensitivity</h3><p>Weeks with a drop relative to the seven-day median / eligible weeks.</p>"
            + table(["Drop", "Reference", "2026", "Distinct 2026 shares"], drops, "BGP sensitivity")
            + f"<h3>Backup trials</h3><p>The CISA mirror recovered {recovered} of {len(comparisons)} simulated failures. "
            f"{matched} recovered ranks matched the revision. GFZ hours agreed in {hours} of {len(paired)} paired weeks. "
            f"Only {same} ranks agreed exactly because the references differ.</p>")


def atomic_write(path, content):
    if path.is_symlink():
        raise ValueError("refuse a redirected dashboard destination")
    tmp = NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with tmp:
            tmp.write(content.encode("utf-8"))
        Path(tmp.name).replace(path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def build(data, entries, out):
    series = project(data["weeks"], entries)
    notes = contexts(json.loads(CONTEXT.read_bytes()))
    public = render(series, notes)
    private = {}
    for row in data["weeks"]:
        week = row["week"]
        items = dict(series[week])
        for key in DOMAINS.keys() - set(PUBLIC):
            c = row["components"][key]
            items[key] = (None if c["percentile"] is None else
                          dict(rank=str(number(c["percentile"])), observed=str(number(c["raw"]))))
        private[week] = items
    full = render(private, notes, data)
    atomic_write(out / "resilience.html", full)
    compact = "{\n" + ",\n".join(f'  "{w}": {json.dumps(series[w], ensure_ascii=False)}'
                                 for w in sorted(series)) + "\n}\n"
    atomic_write(SERIES, compact)
    atomic_write(SAMPLE, public)


def rebuild(check=False):
    text = render(json.loads(SERIES.read_bytes()), contexts(json.loads(CONTEXT.read_bytes())))
    if check:
        if SAMPLE.read_text(encoding="utf-8") != text:
            raise ValueError("stale sample-dashboard.html. Run python scripts/resilience_dashboard.py")
    else:
        atomic_write(SAMPLE, text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    rebuild(parser.parse_args().check)
