# ACLED rights and source review

metric: GEO-01
reviewed-on: 2026-12-19
probe: blocked
evidence: Publisher terms and documentation linked below; no account, feed request or sample.

Disposition: candidate; no-go for GEO-01 until the operator resolves access, rights, roster and history. This review is not an authorization. The registry remains candidate. Do not sign in, accept terms or probe under this record.

## Publisher evidence

- [EULA, sections 1.2, 3.1-3.4 and 7](https://acleddata.com/eula), reviewed 2026-12-19: use depends on terms and applicable licenses; public-sector and commercial entities may need separate licenses. External materials incorporating data must be transformative and not permit reconstruction. Direct access to licensed content and credential sharing are restricted. Scraping and crawling the site are prohibited. Automated access is limited to the designated API and its rules. Section 7 places additional AI/ML restrictions, including written consent for content used as model training, embeddings or knowledge-base input. Obtain a project-specific interpretation before any AI system handles licensed data.
- [Content Usage Terms](https://acleddata.com/contentusage), reviewed 2026-12-19: restrictions include competing or substitute products and services for others without authorization. Whether this proposed index falls within a restriction is unresolved. [Attribution Policy](https://acleddata.com/attributionpolicy), last updated 2026-11-05, requires prominent attribution and access date for the living dataset.
- [API getting started](https://acleddata.com/api-documentation/getting-started): the documented core endpoint is `https://acleddata.com/api/acled/`; myACLED registration is required and programmatic access uses OAuth. CSV and JSON are documented. Default query result limit is 5,000 rows; pagination is required for complete larger results. Applicable request-rate and account-level limits remain unverified. No credentials were used.
- [Access FAQ](https://acleddata.com/faq/how-can-i-access-and-use-acled-data), updated 2023-11-01: updates are generally Monday and Tuesday. EULA section 3.4 reserves changes and does not guarantee a regular cadence. Confirm actual lag, access tier and cutoff availability before use.
- [Codebook, data columns and event types](https://acleddata.com/methodology/acled-codebook): `event_id_cnty` is a stable event identifier, `event_date` is the event date, and `time_precision` describes date precision. The proposed measure counts unique events in Battles, Explosions/Remote violence and Violence against civilians, not all political violence or severity. ACLED may combine incidents into one event.
- [Keeping data updated](https://acleddata.com/methodology/keeping-acled-data-updated) and [historical revision FAQ](https://acleddata.com/faq/historical-acled-data-ever-revised): events can be added, revised, merged or removed; identifiers persist through updates. Historical backcoding occurs and revisions can reach back within country coverage. Current values alone do not establish historical as-of availability. Preserve original permitted vintages and handle deleted records explicitly.

## Use decisions

| Use | Decision and condition |
| --- | --- |
| Retrieval and bounded probe | Blocked. Account eligibility, applicable license, rate limits, explicit operator authorization and project-specific terms must be resolved first. |
| Local retention | Blocked pending applicable license, permitted duration, storage controls and treatment of backups. |
| Transformation | Blocked pending license and confirmation that the intended index is permitted. |
| Aggregate publication | Blocked pending confirmation that the specific output is permitted, transformative, non-reconstructible and properly attributed; commercial or organizational terms may differ. |
| Examples and fixtures | ACLED-derived examples blocked pending explicit rights. Fully synthetic examples may be used without ACLED content. |
| Raw redistribution | Blocked: EULA section 3.3 restricts direct access to licensed content. |
| Replay | Blocked for source data until retention and each reviewer's access rights are established. A reviewer without rights cannot receive raw inputs; document the reproducibility limit. |

## Qualification gaps and go/no-go

No fixed geographic roster is approved. Establish a documented country roster with consistent source coverage for the reference period and prospective weeks; inspect country-level coverage start dates, changes in reporting, coverage bias and relevant classification changes. Verify permitted 2023-2025 history, 2026 observations, expected weekly release and revision/deletion handling. Establish whether archived as-of vintages exist; otherwise label any reconstruction retrospective. No sample, response schema, pagination completeness or historical availability was tested.

Go only after the owner resolves the applicable license and intended output with ACLED where needed, authorizes a bounded probe, and reviewers confirm account access, complete retrieval, stable event identity, the three event classes, roster coverage, revision handling and permitted replay. Otherwise keep GEO-01 excluded and report the gap. Do not substitute another feed without a reviewed method change.

## M2 use decisions

The [EULA effective 1 November 2026, sections 1–3, 7, 11 and 13–15](https://acleddata.com/eula), [Content Usage Terms](https://acleddata.com/contentusage) and [Attribution Policy](https://acleddata.com/attributionpolicy) were reviewed on 2026-12-19. EULA section 3.1 grants a conditional noncommercial license, including internal use and transformative, non-reconstructible external materials; it does not establish that this index qualifies. Section 11 prohibits competitive uses, including use of derived insights. Obtain project-specific confirmation where applicability is uncertain. Section 3.3 prohibits credential sharing and unauthorized direct content access. Section 7 restricts AI training, testing, development and related uses; training data, embeddings or knowledge-base input require express prior written consent. Automated interaction is limited to the designated API and applicable rules. Do not send licensed records to an AI worker or model.

The [myACLED access FAQ, access levels](https://acleddata.com/myacled-faqs), reviewed 2026-12-19, lists Open as real-time aggregates, Research as aggregates plus lagged event data, and Partner and Enterprise as weekly disaggregated events. The [data structure FAQ, latent data](https://acleddata.com/faq-codebook-tools), reviewed the same date, specifies a rolling 12-month Research delay. Open aggregates cannot establish unique event counts. Research delay cannot meet the weekly cutoff. Even Partner or Enterprise does not prove an actual account has the needed geography, history, rights or cutoff availability.

The authorized account holder must determine the applicable entity license, review and accept terms only if authorized, verify the assigned tier and limits, and obtain any required license and project-specific permissions from ACLED. Confirm the exact use, deterministic API processing, retention, replay and external output. No account holder action is performed here. If licensed and separately authorized, only the account holder or authorized operator may run deterministic processing through the designated API, within the verified license and rate limits. Keep credentials, raw records, restricted logs and snapshots away from workers and AI systems. An API permission is not permission for AI use or public output.

| Use | Decision |
| --- | --- |
| Retrieval | Blocked until the authorized account holder verifies tier, license, API rules, cost and operator authorization. |
| Retention | Blocked until scope, duration, storage and deletion duties are confirmed. |
| Transformation | Blocked until the proposed deterministic computation and competitive-use restriction are resolved. |
| Aggregate publication | Blocked until the specific output is approved as permitted, transformative, non-reconstructible and attributed. |
| Examples | Source-derived examples blocked; fully synthetic examples remain available. |
| Redistribution | Raw access or redistribution blocked except as expressly permitted by the applicable license. |
| Replay | Blocked until permitted snapshots, retention and reviewer access are established. |

EULA section 13.3 requires cessation and prompt deletion on termination, subject to written exceptions, and may require an attestation. Section 14 governs confidentiality and destruction; section 15 requires use and disclosure records for three years after use ends and provides audit rights. Confirm how audit records can be kept without retaining prohibited content. Section 3.6 permits suspension or withdrawal. These duties limit immutable storage and reproducibility; do not promise indefinite raw retention.

## GEO-01 coverage test

The [API getting started guide](https://acleddata.com/api-documentation/getting-started), reviewed 2026-12-19, identifies the API and OAuth access; [endpoint documentation](https://acleddata.com/api-documentation/acled-endpoint) describes filters. Confirm the actual tier, pagination, rate limits, schema and response behavior before use. The [codebook](https://acleddata.com/methodology/acled-codebook) describes event IDs, dates, time precision and event types. Count distinct `event_id_cnty` for Battles, Explosions/Remote violence and Violence against civilians. An event date is not a publication or receipt time. Capture actual release and receipt times separately and apply the Friday 18:00 UTC cutoff.

Freeze a country roster only after documented coverage starts, reporting continuity and class definitions support the whole reference and prospective period. Exclude unsupported geography and stop for review; do not silently change the basket. The [coverage information](https://www.acleddata.com/curated-data-files/) says coverage years vary by country. The update and historical revision documentation linked above describes additions, revisions and removals. Compare permitted vintages for late reports, backcoding, merges, deletions and changed classifications. A current response cannot prove what was available at a past cutoff. Label later reconstruction retrospective; demonstrate as-of availability with permitted original vintage evidence.

Pass only when the licensed tier meets the cutoff, the roster and all three classes have supported coverage, unique identities and complete pages reconcile, revision and retraction handling works, and rights permit each intended use. A verified zero needs a complete successful query; a failed page, missing telemetry or late release is not zero. Stop on a coverage break, unknown class or timestamp, missing page, changed terms, restriction, cost uncertainty or unsupported vintage. Record the failure without releasing the affected metric.

## Bounded probe

This proposal requires separate operator authorization and the permissions above. Use fixed UTC Monday-to-Monday event windows 2025-11-03 to 2025-11-10 and 2023-02-06 to 2023-02-13. The former is a recent non-test window; neither opens 2026 holdout outcomes. Select a documented, eligible country before the run and record the selection and filters. A single country and two windows cannot prove global or full reference coverage. Check release and receipt times, IDs, classes, revisions and permitted prior snapshots; a current historical download is retrospective.

Allow at most 20 requests total, including authentication, pages and retries, and at most 10 data pages of 100 records each. Cap total response bytes at 2,000,000, each request at 30 seconds and elapsed time at 10 minutes. The monetary charge cap is $0; stop before access if the account, request or license may incur a charge or its cost is unknown. Do not exceed publisher limits or increase these caps without new approval. Stop if pagination needs more pages or the endpoint cannot support the cap. Confirm end-of-results using documented metadata and reconcile counts; a short page alone does not prove completeness.

The operator records request parameters without credentials, response status, page count, bytes, UTC receipt time and hashes in protected external evidence, subject to the license. Retain source snapshots only if permitted. Record unsuccessful requests and discrepancies. No account, data query or sample was accessed for this review.
