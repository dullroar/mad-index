# Retained source vintage and calendar audit

Reviewed 2026-12-19. This audit uses the recorded M1 probe and publisher documentation. It does not retrieve new feed data. The [probe](../../plans/archive/prototype/records/probes.md) and [M1 review](../../plans/archive/prototype/records/m1-review.md) describe the retained inputs and limits.

## KEV releases

[CISA's mirror](https://github.com/cisagov/kev-data#readme), reviewed 2026-12-19, identifies cisa.gov as canonical. It says the mirror normally follows changes within minutes. Its [initial data commit](https://github.com/cisagov/kev-data/commit/2dd57cfafb7bfc237b22d9cb0749fe44923d8c3f) is dated 2025-01-27. It cannot prove what was available at earlier cutoffs. A present catalog's `dateAdded` describes an entry, not the time at which a historical snapshot was publicly available. The two recorded snapshots do not prove a complete revision sequence. The earlier snapshot's catalog release date was 2025-01-24; its retrieval was 2026-12-19. These are separate facts, not proof of availability at every intervening cutoff.

For an as-of claim, preserve the exact bytes and hash, source release or independently dated archive publication evidence, and retrieval time. Verify that the archive existed by the cutoff and that the snapshot is complete. A later retrieval or HTTP modification time alone does not establish earlier publication. If availability is not established, use first-seen as the conservative floor or report NA. Label later-data reconstruction retrospective. See the [KEV rights review](rights/kev.md).

## OFR sessions

[OFR's FSI page](https://www.financialresearch.gov/financial-stress-index/), reviewed 2026-12-19, says it calculates the index after each US trading day and publishes data current from two business days prior. It also reports corrections in May 2026 and links revision history. The [2023 factsheet](https://www.financialresearch.gov/press-releases/files/FSI_factsheet.pdf), page 2, describes revisions to 2022-2023 values. Neither an observation date nor a later full-file download establishes an as-of vintage.

The recorded latest file has 748 of 749 expected NYSE sessions for 2023-2025. The missing expected session is 2024-02-14. Its week is incomplete and excluded, leaving 155 complete reference weeks. The file also has a row on each of the 31 full NYSE closure dates in that window: 10 in 2023, 10 in 2024, and 11 in 2025, including the exceptional 2025-01-09 closure. These are extra observations, not missing sessions. The prototype retains them as evidence and excludes them from the NYSE-session mean. Early closes count as sessions. The [NYSE schedules](https://ir.theice.com/press/news-details/2022/NYSE-Group-Announces-2023-2024-and-2025-Holiday-and-Early-Closings-Calendar/default.aspx) and [special closure notice](https://ir.theice.com/press/news-details/2024/The-New-York-Stock-Exchange-Will-Close-Markets-on-January-9-to-Honor-the-Passing-of-Former-President-Jimmy-Carter-on-National-Day-of-Mourning/default.aspx), reviewed 2026-12-19, support the declared exchange calendar, not OFR's own holiday convention.

The frozen calendar runs from 2023-01-01 inclusive to 2027-01-01 exclusive. History before 2023 and shadow weeks beyond 2026 need a separately sourced, reviewed and versioned extension, including exceptional closures. Whole weeks must fit the calendar. Do not extrapolate holidays or silently fill missing observations. Compare OFR's documented calendar with the NYSE dates and compare weekly results under predeclared alternatives before any method change.

## Limits by use

The recorded authorization covers local retrospective retention, transformation and replay of the two captured feeds. It does not authorize routine collection, public aggregates, source-derived fixtures or redistribution. Use synthetic fixtures. [CISA's license](https://github.com/cisagov/kev-data/blob/develop/LICENSE), reviewed 2026-12-19, covers the database under CC0 but not third-party material or marks. [OFR legal notices](https://www.financialresearch.gov/legal-notices/), reviewed 2026-12-19, request credit for federal employee work and reserve third-party rights. The published index and underlying vendor inputs need separate rights treatment; do not infer rights in the inputs. See the [OFR review](rights/ofr.md).

For m2-06, the operator should define a bounded request list before any retrieval: exact KEV mirror revisions and archive evidence for selected cutoffs; any identified OFR historical vintages and their publication evidence; and a current OFR file only if needed for a fixed calendar comparison. Record request limits, response failures, bytes, hashes, timestamps, storage, labor, bandwidth and any charges. The prior three responses totaled 3,609,671 bytes; this is not a forecast. Monetary cost and archive coverage are unknown, not zero. Stop if rights, costs or rate limits cannot be established.

Unresolved decisions are archive completeness and revision ordering, OFR publication timing and holiday convention, the missing session's cause, the comparison calendar and extension, and rights for each future use. Until reviewed, keep as-of results without availability evidence NA, keep the missing week incomplete, retain closure rows outside the prototype mean, use the existing calendar only within its horizon, and block unapproved publication and new retrieval. A later operator decision must record any changed method and its evidence.

### Bounded proposal for m2-06

This is a proposed ceiling, not authorization. The operator may approve a smaller scope. Do not open the holdout or select dates from results.

| Source | Fixed comparison | Proposed ceiling and stop rule |
| --- | --- | --- |
| KEV | Use the retained 2025-01-27 mirror snapshot and 2026-12-19 current snapshot for retrospective 2023-01-01 through 2025-12-31 comparison. These two retained files need no new request. For an archive check, select at most one documented mirror revision published by 2025-12-31 and compare its release and first-seen evidence with the retained files. It cannot establish pre-2025 cutoffs. | At most one exact file request, no pagination; 5 MB transferred and 10 minutes elapsed. Stop on a redirect outside the documented publisher host, authentication or payment request, access restriction, unexpected format, or ceiling. Do not retry without a new decision. |
| OFR | Use the retained full file for 2023-01-01 through 2025-12-31, including all 31 closure dates and 2024-02-14. Compare the declared NYSE convention with any independently documented OFR convention; do not infer that convention from the observed rows. For a recent comparison use 2026-12-07 through 2026-12-16 in the retained file. No new current-file request is needed. If an independently dated OFR archive is identified, compare at most one archive with the retained file for the fixed 2023-2025 window. | At most one exact archive request, no pagination; 5 MB transferred and 10 minutes elapsed. Stop on a redirect outside the documented publisher host, authentication or payment request, access restriction, unexpected format, or ceiling. Do not retry without a new decision. |

The proposal permits no paid access: monetary ceiling is $0 per source. Stop before a charge, or if the operator cannot establish that the request is free. The byte ceilings include response bodies and redirects. The time ceilings include redirects and inspection. Record actual costs and transfer sizes; unknown cost is not zero. A failed or absent archive leaves the historical as-of question unresolved. The [CISA mirror](https://github.com/cisagov/kev-data#readme) and [OFR FSI page](https://www.financialresearch.gov/financial-stress-index/), both reviewed 2026-12-19, are starting locators, not proof that a chosen archive existed at a particular cutoff. Record independent archive publication evidence separately from retrieval.

### Decisions by use

These project decisions preserve the existing limits. They do not grant new rights or authorize requests.

| Use | KEV | OFR |
| --- | --- | --- |
| Retrieval | New requests blocked pending operator approval of a bounded plan. | Same; verify the selected file and applicable terms. |
| Local retention | Existing captured files permitted for the bounded experiment; new retention awaits approval. | Same for the verified OFR-computed index; exclude unqualified vendor inputs. |
| Transformation | Existing local retrospective experiment permitted. | Existing local retrospective experiment permitted with source credit. |
| Aggregate publication | Blocked pending release and provenance review. | Blocked pending rights confirmation and release review. |
| Examples | Synthetic fixtures permitted; source-derived examples await project approval. | Synthetic fixtures permitted; source-derived examples remain blocked pending rights and release review. |
| Redistribution | Blocked pending explicit release and provenance review; third-party content and marks have separate terms. | Blocked pending rights confirmation and release review; underlying vendor data are not approved. |
| Replay | Local replay of retained snapshots permitted; historical as-of claims need cutoff evidence. | Local replay of the retained verified index permitted; historical as-of claims need cutoff evidence. Reviewer distribution remains unresolved. |
