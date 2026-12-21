# Hosted route dispositions on 2026-12-21

## Approved scope

On 2026-12-21 the operator authorized a read-only rehearsal, one
verification repeat and daily checks at 13:30 and 22:30 UTC. Each feed
has one HTTPS terms GET followed by one data GET. Use the exact URLs
below. No accounts, charges, redirects, retries or pagination.
Allow 32,000,000 bytes and 25 seconds total per pair. Stop before
data on a terms mismatch. Keep raw responses out of Git and hosted logs.

### Daily publication

Credit the [CISA Known Exploited Vulnerabilities Catalog](https://github.com/cisagov/kev-data)
under [CC0 1.0](https://github.com/cisagov/kev-data/blob/develop/LICENSE).
The grant covers the database only. Exclude external content and
marks. No endorsement is implied. Use only these mirror requests.

- [Terms](https://raw.githubusercontent.com/cisagov/kev-data/develop/LICENSE) must match SHA-256
  `8dfcf2d0cba33bede386eb470daf2ac08caf6540fc2516baab10dd546f90938a`.
- [JSON](https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json)
  must have a valid UTC issue, matching count, unique IDs and valid
  addition dates. Process in memory. No linked content or raw replay.

The publisher usually updates on US business days when entries change.
Use the catalog dateAdded field as a calendar label. Close UTC days
strictly before the release date. Count distinct IDs in the current
catalog. A zero requires that complete file. Leave later days blank.
Treat the next 22:30 UTC check after a window closes as the update
target. Expire the observation 72 hours after window close.
Keep 30 completed days in the current payload. Git history retains
published aggregates. Append changed counts with the original receipt.
No scores, alerts, geographic claims, trial changes or as-of backfill.
The mirror shares the weekly upstream.

### Hosted weekly review

On 2026-12-21 the operator authorized standard public GitHub runners
for the three exact [FEEDS pairs](../../../scripts/dashboard_monitor.py)
under the same limits above. Check on trusted main. Hold raw bytes in
memory only. Keep the prior local archive. After a read-only preview,
transfer collection to one scheduled job. Only propose changes to the
derived comparisons and their public render. Require human review.
This grant excludes the private studies.

- Source: CDC. Free [NHSN national data](https://data.cdc.gov/d/ua7e-t2fy).
  Require USGOV_WORKS. MAD calculates coverage, occupancy and ranks.
  Use of these data and links implies no endorsement by CDC, ATSDR,
  HHS or the U.S. Government. Follow [CDC guidance](https://www.cdc.gov/other/agencymaterials.html).
- [U.S. Disease Tracker](https://github.com/USDiseaseTracker/USDT)
  and [dataset documentation](https://github.com/USDiseaseTracker/USDT/blob/main/data/README.md).
  Credit Johns Hopkins and partners and the underlying reporting
  jurisdictions. Retain the full [MIT notice](https://github.com/USDiseaseTracker/USDT/blob/main/LICENSE)
  in the offline dashboard. Require SHA-256
  `a47f60379efa047547438c3735978b345f78152981dcb2465e054136d57dad07`.
- [BTS Supply Chain and Freight Indicators](https://data.bts.gov/d/y5ut-ibwt)
  from the Bureau of Transportation Statistics and Maritime Administration.
  Require USGOV_WORKS. No vessel records.

## Original offline review

The decisions above supersede only the named uses below.
The source reviewer applied the [queue](../../../plans/erm-review/sources.md)
to the [existing public uses](erm-fields.md) and the prior
[inventory](../source-research.md). This is an offline disposition.
No new terms check, inquiry, registration or request occurred.

**Withhold each route below.** This applies separately to probes,
automation, retention, replay, new transformations, publication and
redistribution. Approved hosted endpoints and budgets are empty.
Versions, permitted changes, archive duration, revision history,
release lag and contributor rights remain unverified except where the
linked records establish a narrower prior use. Credit the named
publisher and verify the exact required notice before reconsideration.
Record the dated method, version, expected release, grace period,
first receipt, corrections, dependencies, retention and replay limits.
The rights reviewer verifies terms. The operator approves exact requests
and publication separately. A code license cannot authorize a feed.

| Candidate and credit | Coverage and proposed clock | Evidence still required |
| --- | --- | --- |
| [CISA KEV](kev.md) | Catalog additions by UTC day | CC0 database only. Verify release completeness, corrections, automation and dates. The mirror shares data. |
| [US Treasury nominal](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics) | US session | Confirm curve version, session calendar, 10y, 2y and 3m maturities, missing tenors and credit. |
| [US Treasury real](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics) | US session | Verify separate real tenors, units, breaks and archive. Do not substitute nominal data. |
| [USGS ComCat](usgs-comcat.md) | Global UTC earthquake counts | Keep the original exact request budget and no retries. No optional calls. Resolve contributor exclusions, aliases, thresholds and detection coverage first. |
| [USGS PAGER](https://earthquake.usgs.gov/data/pager/faq.php) | Per earthquake product worldwide | Separate authorization and budget. Check issuer rights, product IDs, replacements and retractions. Absence is unknown. |
| [ECB New CISS](https://data.ecb.europa.eu/data/datasets/ciss/data-information) | Euro area, daily | Resolve the [statistics policy](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html) and [notice](https://www.ecb.europa.eu/services/disclaimer/html/index.en.html) for ranks, changes and contributors. Freeze key, lag and calendar. |
| [SEC Item 1.05](https://www.sec.gov/files/rules/final/2023/33-11216.pdf) | US filers, filing day | Check archive completeness, amendments, fair access and disclosure restrictions. No names or narratives. |
| [NOAA SWPC](https://www.spaceweather.gov/products/planetary-k-index) | Planetary, completed three-hour periods | Confirm estimates, forecast exclusions, contributors and revisions. |
| [FIRST EPSS](https://www.first.org/epss/data) | Vulnerability universe, daily | Resolve version, denominator, redistribution and overlap with KEV. |
| [CDC NHSN](https://data.cdc.gov/d/ua7e-t2fy) | US weekly | Confirm hosted use, national release completeness and CDC identifier. No regional query. |
| [USDT](https://github.com/USDiseaseTracker/USDT/tree/main/data) | Reporting jurisdictions, weekly | Retain MIT notice. Verify upstream reports and code-independent data scope. |
| [BTS and MARAD](https://data.bts.gov/d/y5ut-ibwt) | US weekly | Check source identifier, tracking rights and complete panels. No underlying vessel data. |

## Interim and lagged context

The seven [potential projections](erm-fields.md) are global OFR FSI,
KEV, STB EP 724, OpenFEMA v2, daily GPR, EIA diesel and CDC NHSN.
Each is withheld for Interim until the operator supplies a dated
comparable public input, evidence for the specific release and a
reviewed cutoff classification. No trial input may substitute.
Keep the earlier local archive available for replay.

1. Withhold [IMF passage transits](portwatch.md) first. The prior
   [terms review](https://www.imf.org/en/About/copyright-and-terms)
   leaves IMF statistical coverage, transformation notices and UN AIS
   rights unresolved. Verify each boundary, direction, class and day.
2. Withhold [IMF port calls](portwatch.md) separately. Freeze port IDs
   and versions. Both need independent reception evidence. Counts alone
   cannot distinguish outages. No aggregate from partial panels.

All later regional leads remain outside scope. Withhold RIPE Atlas and
RIS until fixed cohorts, data terms and independent coverage are known.
Keep the existing link-only, evidence-only and deferred choices.

## Unsent operator drafts

**IODA** — May we retrieve selected daily network measurements on a
schedule, retain dated snapshots for replay and publish derived visibility
changes with attribution? Please identify the permitted endpoints, rate
limits, contributor restrictions, archive duration and credit text.

**Bank of Japan** — We plan to launch a public experimental comparison
of selected indicators. We will identify your series and release dates
and explain each transformation. Please advise on required notices.

Check exact terms and fill in the selected series and launch date
before any authorized notification. Keep replies outside Git.
