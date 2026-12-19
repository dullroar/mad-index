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
