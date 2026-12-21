# Source decisions and qualification queue

Read this with the [plan](plan.md). No source is enabled by a plan entry.
Preserve existing [source decisions](../../docs/validation/source-research.md)
and the [basket hold](../completion/records/m2-07.md). Record later changes
as dated decisions with links to the exact dataset and applicable terms.

## Review each use separately

- Identify the publisher, upstream contributors, region actually observed,
  version, license, exclusions, credit and change notice. Separate retrieval,
  automation, retention, transformation, derived publication, downstream
  use and replay. Stop the affected route if evidence changes.
- Consider US government public domain, CC0, CC BY 4.0, UK and Canada OGL,
  MIT and approved non-commercial feeds on Actions. Apply the terms to
  the exact dataset. Carry a license label on every derived row, including
  exports. Give the credit and source link. A non-commercial label does
  not settle restrictions on purpose, changes or third-party material.
- Freeze fields, units, denominator, geography, missingness rules, update
  cadence, expected release delay, calendar, archive and revision limits.
  Check outages, changing methods, reporting pauses and duplicate sources.
  Use the original provider where possible. Document any mirror.
- Before a probe, set hosts, exact requests, dates, maximum pages, bytes,
  duration, costs and stop conditions. Record authorized evidence outside
  Git. Require an explicit publication decision. For live-only routes
  record first-seen dates prospectively where permitted. Never claim an
  earlier cutoff from later snapshots. A separate archive does not extend
  the 2023–25 reference.

## Phase 1 inputs

Use the seven measures and coverage rules in [SPEC](../../SPEC.md).
For Interim, require reviewed public projections from independent,
permitted inputs. The retrospective eight-week file contains no provider
history. Never import a private study or assume the local publisher can
produce new public weeks by itself.

| Area | What to confirm before publishing context |
| --- | --- |
| FIN | OFR contribution fields, comparable sessions, units and attribution. No vendor constituents. |
| CYB | Complete KEV vintage, unique additions, ransomware field semantics, vendor ties and unknowns. |
| LOG | STB carrier rights and complete operating week. Keep port measures separate. |
| HAZ | OpenFEMA pagination, declaration dates, geographic overlap, incident types and full notice. |
| GEO | Daily GPR split definitions, attribution and common release. Country series have a different cadence. |
| ENE | Survey vintage, matching regional series and signed changes. Exclude vendor spot prices. |
| HLT | Hospital reporting by measure. Keep RSV unranked. Regional NHSN requires a different query. |

Review the existing reference aggregates for disclosure and comparability.
Use only approved outputs. Keep original snapshots and receipts outside
Git. Restrict bulk statistical exports where required.

## Source choices for this release

- Move WTI, Brent and VIX to Link only. Do not pursue licenses or an
  EIA inquiry. Prefer survey prices, inventories and OFR's own volatility
  contribution. Keep Auth0 link-only. Its public history alone cannot
  establish automated access or comparable regional coverage.
- Retire ACLED from active public research. Keep the M2 evidence intact.
  Prioritize UCDP Candidate for slower conflict context. Preserve the
  difference between dated releases and event dates.
- Skip ReliefWeb, AGSI+ and GDACS for new public work. Preserve the
  [GDACS evidence](../../docs/validation/rights/gdacs.md) and sealed
  mixed-date receipts. No JRC request. Defer ENTSO-E and its token.
  Start grid research with SMARD, NESO and Elexon. Check each dataset,
  local time changes, resolution, license and archive.
- Include a Bank of Japan launch notification after checking the exact
  terms. Plan a written IODA data-rights request alongside RIPE Atlas and
  RIS research. Keep communication and personal details outside Git.
  These are future operator actions. Neither contact has been made.

### Shipping and privacy

Prioritize `imf_passage` as a Candidate for lagged context. Freeze
Suez, Hormuz, Bab el-Mandeb, Panama and Malacca by verified identifier
and boundary. Check both directions. Separate tanker and container
counts. Never sum transits and port calls. Establish the actual roster
from the service before claiming coverage. The reviews differ on its size.

Verify the dataset links to the [IMF special terms for statistical data](https://www.imf.org/en/About/copyright-and-terms)
and document downstream terms, attribution, transformations and upstream
AIS rights for each product. Retain [the independent coverage test](../../docs/validation/rights/portwatch.md).
Treat a tracking outage as missing. Test incomplete pages, quota errors,
roster changes and release lag. Do not silently substitute a late
snapshot for Friday evidence or fill a rail gap.

Move `imf_ports` to Candidate behind chokepoints. Freeze the port
roster, test boundary changes and verify each port-day before any
aggregate. A missing port prevents a full-panel total. Keep a new
aggregate distinct from a provider series.

Move `hhs_breach` to Evidence only. Prioritize SEC Item 1.05. Do not
retrieve names, narratives or breach rows for this release.

## Phase 2 qualification order

A candidate can supply unscored context only after review. Permit each
route independently. A held source cannot block an unrelated feed.

| Priority | Candidate | Required evidence and test |
| --- | --- | --- |
| First | KEV, Treasury nominal and real curves | Verify complete releases, terms and source dates. Test missing sessions, corrected additions and tenor changes. Compare 10y–3m and 10y–2y separately. |
| First | USGS ComCat | Follow the [bounded proposal](../../docs/validation/rights/usgs-comcat.md) for counts. Reconcile counts, aliases and boundary times. Keep distinct aftershocks. Show clustering separately if justified. |
| First | USGS PAGER | Separate permission and request budget. Match event and product IDs. Track Orange and Red issue times, updates and retractions. An absent product is unknown. |
| First | ECB euro-area New CISS | Specify key, calendar and lag. Distinguish [daily New CISS, weekly CISS and monthly SovCISS](https://data.ecb.europa.eu/data/datasets/ciss/data-information). Resolve the [statistics policy](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html) on modification and third parties against the [site notice](https://www.ecb.europa.eu/services/disclaimer/html/index.en.html) on declaring calculations before releasing a rank. |
| Next | SEC 8-K Item 1.05 | Count disclosures by filing date. Check amendments, duplicates and complete coverage. No issuer names or inference about incident dates. |
| Next | NOAA SWPC and FIRST EPSS | Separate completed Kp intervals from warnings, G, S and R scales. Verify EPSS terms, model revision and denominator. Do not count KEV overlap as independent support. |

## Later regional research

The following groups preserve both reviews' leads. They require a new
decision on scope before adding adapters. Start with a regional view
for Global, Americas, EMEA and APAC. Expose country coverage and gaps,
with separate US and North American detail. Never imply coverage of
a region from one country.

| Area | First comparison | Additional leads and checks |
| --- | --- | --- |
| Finance | Bank of Japan, Bank of England, Bank of Canada, RBA, SOFR and IORB | NFCI, ANFCI and SF Fed news sentiment need specific terms and vintage review. Check calendar effects and third-party inputs. |
| Cyber and Network | RIPE Atlas and RIS fixed cohorts, IODA and Cloudflare Radar | Compare coverage across routing, probing, cloud, DNS and timing. Review ENISA EUVD, NVD and GNSS sources. A provider outage notice is evidence for that scope only. |
| Logistics | PortWatch chokepoints then ports, UK ONS, Transport Canada, German truck mileage | US barge and lock delays, flights, cancellations and freight releases. Separate demand from disruption and common AIS sources. |
| Hazards | UK flood warnings, Canadian wildfire counts, JMA and US Drought Monitor | NOAA alerts, NICT, BOM, FIRMS, EFFIS and Copernicus. Separate satellite detections, warnings, requests and losses. Use live-only notices as context until an archive qualifies. |
| Geopolitics and trade | OFAC, EU and UK actions, UCDP Candidate, EPU | Federal Register rules, TPU and country GPR. Count actions and releases. Never publish identifiers or treat monthly data as daily. |
| Energy and power | SMARD and UK grids, EIA-930, physical stocks and refinery use | Australian AEMO, gas storage surveys and load forecast errors. Normalize intervals, signs and seasonal comparisons. |
| Health | NWSS, UKHSA, RKI and WHO DON | Review surveillance revisions, ECDC, PHAC and FluView. For DON test only counts and dates after resolving purpose and alteration restrictions against the [applicable WHO terms](https://www.who.int/about/policies/publishing/copyright). Do not reproduce notices. |

Keep food, climate, labor and slow macro indicators as contextual leads.
Check methodology breaks, service retirements and government reporting
gaps. Prefer independent sources over extra views of the same release.
Test the loss of a shared provider across all affected areas.
