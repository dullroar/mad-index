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
