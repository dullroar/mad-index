# IODA source review

metric: NET-01
reviewed-on: 2026-12-19
probe: blocked
evidence: IODA API v2 documentation, Georgia Tech feature notes and CAIDA project and privacy documents; denominator and use rights remain unverified.

## Publisher documentation

The [IODA API v2 documentation](https://api.ioda.inetintel.cc.gatech.edu/v2/), reviewed 2026-12-19, lists outage events and alerts, raw and event signals, entity metadata and data sources. It documents paths `/v2/outages/events`, `/v2/signals/raw/{entityType}/{entityCode}` and `/v2/entities/query`. This review did not call these paths. The documentation page identifies version 2.0.0. It does not establish in this review the full response schema, units, interval boundaries, open-event handling, pagination, rate limits or authentication requirements. A successful response must not be assumed complete.

The [CAIDA project overview](https://www.caida.org/projects/ioda/) describes near-real-time inference of large outages using BGP, active probing and background radiation. It says the service moved to Georgia Tech in August 2021. A country-level alert is inferred from monitored signals. It is not a count of disconnected people or all service outages. Coverage, geolocation, source changes and false positives and negatives can affect comparisons. The [IODA interface update](https://ioda.inetintel.cc.gatech.edu/reports/ioda-integrates-google-usage-data-and-adds-enhancements-to-the-user-interface/) explicitly notes false positives and negatives in the alert system.

The [IODA time slicer note](https://ioda.inetintel.cc.gatech.edu/reports/time_slicer/) states a 90-day API limit in that feature's context. The [data download note](https://ioda.inetintel.cc.gatech.edu/reports/ioda-markup/) states a 90-day chart CSV selection limit. Neither proves a complete historical archive or the limits of every endpoint. Verify 2023–2025 and later history, revisions, ingestion lag and monitoring breaks with authorized evidence. The [older CAIDA proposal, section 4](https://www.caida.org/funding/otf-censorshipoutages/otf-censorshipoutages_proposal/) mentions registered access to historical and additional datasets; do not assume this describes current Georgia Tech access.

## Interval and denominator decision

NET-01 requires a fixed country roster, the union of valid country-level affected intervals intersected with valid monitored intervals, and observed country-hours including healthy hours. Require at least 90% of potential roster-hours and 80% for each included country. An empty event result alone is not evidence of healthy monitoring. Signal availability, sampling gaps, detection capability, changes in monitors and entity coverage must support a reproducible definition of valid monitored hours. That evidence is not established here. No defensible roster or denominator has been qualified; withhold NET-01.

For any later authorized qualification, verify interval timestamp units and time zone, inclusive and exclusive bounds, ongoing and unbounded events, overlap, duplicates, revisions and clipping at UTC week boundaries. Check event and signal pagination, truncation, retrieval completeness and absence of telemetry separately. Do not add overlapping country, region and ASN records. A true zero requires a complete event query and independent evidence of eligible monitoring. Missing or unclear coverage is missing, not zero.

## Use rights

The [CAIDA IODA privacy plan, page 2](https://www.caida.org/funding/paridine-iodanp/paridine-iodanp-privacyplan.pdf), reviewed 2026-12-19, describes public aggregated alerts and public and restricted dataset agreements. It does not establish which agreement applies to the present Georgia Tech API or authorize every intended use. Do not sign or accept an agreement in this step. The registry remains candidate. These are separate use dispositions, not an approval of the source.

| Use | Disposition | Reason |
| --- | --- | --- |
| Bounded retrieval probe | Blocked pending operator authorization | Applicable terms, protocol and authorization must be established. |
| Routine retrieval | Blocked | Source qualification is incomplete. |
| Local retention | Blocked pending rights clarification | Applicable retention terms are not established. |
| Transformation | Blocked pending rights clarification | Applicable processing rights are not established. |
| Aggregate publication | Blocked pending rights clarification | Public access alone does not establish publication rights. |
| Example fixtures | Blocked pending rights clarification | Redistributable source examples are not approved; synthetic fixtures can be used. |
| Raw redistribution | Blocked pending rights clarification | The applicable disclosure rules are unresolved. |
| Offline replay | Blocked pending rights and history | Retention and access to comparable historical snapshots remain unresolved. |

## Go/no-go

Go only after the operator authorizes a bounded probe and review establishes the applicable rights, a fixed defensible country roster, healthy and affected monitoring intervals, completeness and stable historical coverage. Validate field semantics and missingness with permitted samples. If the source cannot establish healthy hours, withhold the metric or obtain a reviewed, versioned method change. Do not infer coverage from silence or substitute a different denominator.

## M2 use decisions

Reviewed 2026-12-19. These project dispositions do not grant rights or authorize access. The [API documentation](https://api.ioda.inetintel.cc.gatech.edu/v2/docs) identifies Georgia Tech's IODA HTTP API 2.0.0. Its terms, credential requirements, rate limits and restrictions on AI access remain unresolved. The [data download announcement](https://ioda.inetintel.cc.gatech.edu/reports/ioda-markup/), 2023-11-29, describes analysis and CSV access, but is not a license for all uses. The [journalist brochure announcement](https://ioda.inetintel.cc.gatech.edu/reports/inside-our-new-brochure-journalists-guide-to-ioda-2/), 2025-05-21, describes reporting and analysis. Neither establishes the terms for this project or all underlying signals.

| Use | Decision |
| --- | --- |
| Retrieval | Blocked until applicable terms and a bounded operator authorization are recorded. |
| Retention | Unresolved; block new retention until terms and duration are approved. |
| Transformation | Unresolved; block processing of acquired data until approved. |
| Aggregate publication | Unresolved; block publication until explicit rights are established. |
| Examples | Unresolved for source-derived examples; use synthetic fixtures. |
| Redistribution | Unresolved; block raw redistribution. |
| Replay | Unresolved; block source replay until retention and historical rights are established. |

## NET-01 coverage test

Proposed sample roster, fixed before access: Canada (CA), Germany (DE), Japan (JP), Kenya (KE), and Brazil (BR). This is a qualification sample, not an approved production roster. The operator must verify entity identifiers, stable geographic definitions and representative selection before freezing any production roster. No evidence yet qualifies any of these countries. A five-country week has 840 potential country-hours; 90% requires at least 756 valid hours, and each country needs at least 134.4 of 168 hours. These are potential counts, not observed coverage estimates.

Independent signal telemetry must establish valid monitoring in both healthy and affected periods, using a reviewed rule for signal availability and detection capability. The [IODA technical report](https://ioda.inetintel.cc.gatech.edu/reports/technical-multi-stakeholder-report-on-internet-shutdowns-the-case-of-iran-amid-autumn-2022-protests/), 2022, describes BGP updates at five-minute intervals and active probes at least every ten minutes. That description does not prove historical continuity, current cadence, a healthy-hour rule or availability for the roster. The API lists raw signals, events, entity metadata and data sources; their schema, units, revision history, lag, pagination, limits and access conditions remain unverified. Confirm monitoring changes and source breaks separately. The [Google integration note](https://ioda.inetintel.cc.gatech.edu/reports/ioda-integrates-google-usage-data-and-adds-enhancements-to-the-user-interface/) describes an added signal and false positives and negatives; do not assume a constant detection system.

For each UTC Monday-to-Monday week, verify timestamp units, zone, half-open bounds, event types, open ends and revisions. Deduplicate and union country-level affected intervals, clip to valid monitored intervals and week boundaries, and cap each country at monitored hours. Do not combine region or ASN intervals as country events. Verify complete pages and explicit end markers against documented semantics; a response without proof of completeness is unknown. A successful empty event result is zero only with complete retrieval and independent eligible telemetry. Failed requests, missing telemetry and late revisions are distinct; record each and do not fill with zero. Stop and withhold NET-01 if either coverage threshold, stable roster or reproducible healthy-hour rule fails. A method change needs separate review and versioning.

## Bounded probe

Proposal only; no request is authorized here. After rights and operator approval, use the five-country roster and two fixed complete UTC weeks: 2025-12-01 00:00 through 2025-12-08 00:00 (recent non-test development sample), and 2023-01-02 00:00 through 2023-01-09 00:00 (older sample). These windows do not establish 2023-2025 archive completeness or as-of availability. Do not inspect 2026 holdout outcomes. The m2-01 vintage audit requires independently dated publication evidence: a later retrieval timestamp or hash alone cannot establish earlier availability.

Plan at most 20 requests and 20 response pages total, including redirects and retries; at most 20,000,000 transferred bytes, 30 minutes elapsed, and $0 charges. No automatic retries. Stop before a charge, if cost is unknown, or on authentication, changed terms, unexpected host, format, pagination or limit. Stop before any ceiling is exceeded. An endpoint that needs more pages is incomplete, not a pass. Record actual UTC receipt times, hashes, request parameters, bytes, failures and costs outside Git, within approved retention limits. Preserve originals only if permitted.

For each country and window, request documented country events and independent raw telemetry only if the exact query and terms are approved. Verify entity metadata and data-source descriptions within the same cap. Compare the expected 840 potential hours per window with independently evidenced valid hours and calculate the two thresholds above. Inspect healthy and affected intervals, duplicate and overlapping records, missing samples, open ends and UTC clipping. A pass requires complete permitted responses, documented semantics, stable detection, evidence for healthy hours and both coverage thresholds. A failed request, ambiguous schema, truncated history, unexplained monitoring break or unproven rights stops qualification and leaves the source withheld. Record revisions as later knowledge, not proof of an earlier vintage.
