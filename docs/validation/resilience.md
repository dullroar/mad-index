# Source resilience and observability

Study version **MAD-resilience-1**, reviewed December 19, 2026.
This is a private retrospective companion to the [provisional study](../../plans/provisional-domains/records/p02.md).
All 49 weekly scores or bounds agree with the frozen results. The two
scheduled studies, their identities and their collection rules stay unchanged.
The public sample below has a separate scope. Routine collection and
release of a production index remain open.

## Sample dashboard and weekly notes

The [public sample](../../sample-dashboard.html) uses the 49 study weeks.
The December 20 sample release covers derived Cyber, Hazard and GEO
observations, their ranks, and the linked notes. Finance, Internet and
Logistics remain private. The sample computes the bounds, peak and breadth
again from the three visible ranks. It never uses the private score or
missingness flags. Withheld values can each range from 0 to 100.
The original six-domain results remain in the private output directory.

The study command below builds the private HTML and refreshes the public
[series](sample-series.json) and root HTML on each successful run.
It needs the original verified CISA catalog in the retained six-domain
replay. To rebuild only the public page, use the commands below.
They need no private files, credentials, network access or external packages.

```sh
python scripts/resilience_dashboard.py
python scripts/resilience_dashboard.py --check
```

The test suite checks that the tracked page matches the cleared series,
[event notes](geo-context.json), [style sheet](dashboard.css) and renderer.
Review both generated diffs before a commit. Keep raw inputs, diagnostic
files and private HTML outside Git.

Each exact rank at or above 90 links to its own week and domain. A return
link goes back to that cell. Separate the measurement from its context.

- Cyber counts CISA KEV additions and shows up to two vendors by count.
  A tie uses alphabetical order. The [CISA database](https://github.com/cisagov/kev-data)
  is CC0. An addition date need not be the first date of exploitation.
- Hazard reports hours at Kp 7 or higher. The January storm also has
  [ESA context](https://www.esa.int/nl/articles/esa-monitoring-january-2026-space-weather-event).
- The [GPR workbook](https://www.matteoiacoviello.com/gpr.htm) has an
  event column, but the retained file has no event labels for 2026.
  The notes use short editorial summaries with dated sources. The event
  or announcement date selects its Monday week. The seven-day mean is the
  measured quantity. The news item provides context only. If a future high
  lacks a reviewed note, show the mean and the index source.
- Credit GFZ and Caldara and Iacoviello for their CC BY 4.0 data.
  The dashboard identifies the transformations, source links and license.
  Private cross-checks include separate notes for high CVSS count ranks.

## Reading the results

Keep the original six equal weights and the January 2, 2023 through
December 28, 2025 reference. Give each missing domain the full possible
range when computing the bounds. Report the highest observed rank and the
number at or above 90. A missing domain can still exceed that peak.

Report incomplete observations even when a metric passes its threshold.
A week with six ranks can have reduced coverage. Across 49 weeks, 44 had
six ranks. Four of those had incomplete Internet observations. The other
five weeks had bounds. Separate a failed request, a source exclusion,
insufficient coverage and a confirmed service incident. Preserve the original
reason and evidence. A common gap calls for investigation. It proves neither
an outage nor normal service.

## Recovery and independent evidence

| Domain | Primary | Candidate recovery path | Additional evidence |
| --- | --- | --- | --- |
| Cyber | CISA KEV additions | [CISA mirror](https://github.com/cisagov/kev-data), historical simulation only | New CVEs rated 9 or higher |
| Finance | OFR Financial Stress Index | Verify another delivery path for the same OFR vintage | Chicago Fed NFCI candidate |
| Hazard | GFZ Kp nowcast | Compare later definitive GFZ values for revisions | NOAA geomagnetic observations candidate |
| Internet | IODA routing visibility | Independently reconstruct the same panel from raw collector data if possible | Service panel below and [RIPE Atlas](https://atlas.ripe.net/) candidate |
| Logistics | STB terminal dwell | Check the same four carrier filings and reporting intervals | Domestic flights, rail traffic and maritime traffic |
| Geopolitical | Daily GPR | Check an independently dated copy of the same workbook | UCDP Candidate as a slower violence measure |

Only the KEV archive has a simulated substitution rule. It applies to a
transport failure in the pinned replay. Match the metric, week, reference,
eligible rank and public push window. The previous and next push must
bracket the cutoff. Preserve actual receipt times. Three of eight simulated
failures recovered a rank. Two matched the later revision exactly.
A source quality exclusion still yields NA. Two delivery paths can share
one upstream failure. For GFZ, 40 of 42 paired raw measurements agreed,
but only two ranks matched exactly under their own references.

Before accepting a substitute, run both sources over the same weeks.
Compare coverage, shared outages, rank differences and crossings of 90.
Record source rights, publication delay, dependencies and evidence for
each cutoff. Freeze acceptance limits before the next evaluation.
Use a separate 156-week reference for a changed metric. Require at least
104 eligible weeks with variation. A new metric requires a version change.
Keep the original score when a separate indicator raises an alert.

## Internet

All four missing weeks had matching coverage across the five countries.
Weeks starting April 27 and November 23 include simultaneous sample loss.
Every current hour was present in the May 4 week. Earlier loss invalidated
625 of 840 country-hours through the seven-day comparison window. In the
November 30 week, sample loss excluded 105 and the baseline excluded 735.
The cause of the gaps remains unknown.

Under the [IODA contract](../../sources/contracts/ioda_bgp.md), none of 45
eligible weeks had qualifying drops. A 5% threshold detected drops in three
weeks and 1% detected drops in eight. A persistent decline can become the
new median. Test a longer fixed pre-event reference and a broader country
panel on fresh data. Neither change can establish application availability.

[Down for Everyone or Just Me](https://downforeveryoneorjustme.com/) shows
recent user reports, a daily graph and previous incident durations for
[Microsoft](https://downforeveryoneorjustme.com/microsoft),
[Cloudflare](https://downforeveryoneorjustme.com/cloudflare),
[Google Cloud](https://downforeveryoneorjustme.com/google-cloud),
[Network Solutions](https://downforeveryoneorjustme.com/network-solutions)
and [AWS](https://downforeveryoneorjustme.com/amazon-aws).
No complete dated weekly archive or approved bulk interface was verified.
Use the public summaries for corroboration only. Do not retain user reports.

For review priority, P1 requires a documented broad outage across multiple
services for at least 60 minutes. P2 requires an outage or multiple affected
services for at least 60 minutes. P3 covers the remainder. Break ties by
outage, multiple services and duration. These thresholds are exploratory.
Merge duplicate evidence by provider and incident. A service incident that
crosses weeks appears in each affected week but has one incident record.
The time window can include intermittent impact. The sample has no complete
uptime denominator. Avoid ranking providers by the number of reports.

- [Microsoft](https://mailservices.isc.upenn.edu/computing/email/penno365/alerts/ms-incidents.html?q=EX1550543)
  reported the November 12–13 Exchange and Microsoft 365 incident. Use one
  window for EX1550543 and MO1550821. The two user report pages showed
  different durations. Even the 1% routing threshold missed it.
- Use the impact timeline in the [Cloudflare review](https://blog.cloudflare.com/cloudflare-outage-february-20-2026/)
  for the February 20 BYOIP event. The summary and timeline differ.
- Use the two [AWS Health](https://health.aws.amazon.com/health/status)
  updates on March 3 about UAE disruption as a minimum observation window.
- Use the closed events in the retained [Google Cloud feed](https://status.cloud.google.com/incidents.json).
  Exclude information notices. Treat these reviewed events as regional.
  A global endpoint label alone does not establish worldwide disruption.
  [August 20](https://status.cloud.google.com/incidents/utF3FMFdQfwBzJcGG6vf)
  illustrates the difference. The provider feed and later review can differ.
- No qualified Network Solutions incident was available for this sample.
  Its coverage stays unknown.

## Logistics and Cyber

The [CSXT exclusion](../decisions/0006-validation-shadow.md) stands even
though all four carrier rows arrived. The [FlightAware daily view](https://www.flightaware.com/live/cancelled/yesterday)
has aggregate delay and cancellation totals. Historical completeness and
access terms remain open. Use the October 2026 [BTS reporting carrier data](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=FGJ)
for the domestic pilot. Group by flight date. Divide cancellations by
scheduled flights and delayed arrivals of at least 15 minutes by arrivals
with a measured status. Separate diversions. Withhold full-week rates
for partial weeks. October 26 has only six days. Monthly release lag limits
use at the Friday cutoff. Expand to contiguous months before calibration.

Use all [NVD 2.0 annual feeds](https://nvd.nist.gov/vuln/data-feeds)
from 2002 through 2026. The ID year can precede publication.
Verify all file sizes, uncompressed hashes, record totals and the frozen
metadata set. Count distinct non-rejected CVEs by UTC publication week.
Use [CVSS base severity](https://nvd.nist.gov/vuln-metrics/cvss) of 9.0
through 10.0. Choose v4.0 before v3.1 before v3.0, then Primary, NVD and
source ID in that order. Exclude v2-only records from the rated denominator.
Keep unrated records visible. Count each CVE once and reject duplicate IDs.
This is a revised snapshot. A score may have arrived after publication.
The critical count reached rank 100 in 25 weeks. Compare the share among
rated CVEs, scoring coverage and publication volume before considering
a change to Cyber. Retain KEV as the exploitation measure.

## Replay

Use the retained private root that holds the original provisional, validation
and six-domain study folders. Keep all inputs and results outside Git.
The new folder `resilience-v1` contains the incident ledger, Google feed,
BTS ZIP and annual `nvd-YYYY.meta` and `nvd-YYYY.json.gz` pairs.
The runner checks the identities before writing to a new output directory.

```sh
python -m unittest discover -s tests -p test_resilience.py -v
python scripts/resilience_study.py "$PRIVATE_ROOT" "$NEW_OUTPUT"
```

Two runs produced the same JSON and Markdown bytes. The JSON SHA-256 was
`fa1f5545cb61c7b547d9a09bc983f722e032872c89d53458f2a25eeb5cd21c87`.
The report includes source links. The JSON retains exact fractions,
coverage, input digests, trial evidence and the critical reference.
Run the comparison again on new elapsed weeks before any release decision.
