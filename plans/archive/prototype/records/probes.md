# Bounded source probe review

reviewed-on: 2026-12-19
CISA KEV: verified
OFR FSI: verified
six-source-disposition: recorded
evidence: Three successful, hashed local snapshots and separate retrieval records; source and calendar checks below.

## Authorization and limits

The repository owner instructed the orchestrator to continue and do the probing on 2026-12-19. The orchestrator acts as delegated operator for this bounded action. The [storage policy](../../../../docs/operations/storage.md) applies. Review source rights before each request. Authorize one recent CISA catalog GET, one exact older CISA mirror GET, and one published OFR FSI CSV GET. All three succeeded. No credentials, private vendor series, scraping, live routine collection, redistribution or release were authorized.

Retain the permitted bytes in external, source-separated, content-addressed storage, read-only, with separate retrieval metadata. Identify a blob by SHA-256. Keep it for the approved local qualification and replay, review retention at M0 and M1, and dispose of it when no longer permitted. Provide workers only public-safe structural findings and synthetic inputs. The external operator evidence records retrieval UTC timestamps, exact URLs, status, selected headers, byte sizes, hashes and diagnostic results. No raw files or private paths enter Git.

## CISA KEV (CYB-01)

Rights: [CISA review](../../../../docs/validation/rights/kev.md) and [CC0 mirror license](https://github.com/cisagov/kev-data/blob/develop/LICENSE). Local retrieval, retention, transformation and replay of the catalog are approved for the experiment. Synthetic fixtures only; public redistribution and publication remain outside this decision. Do not retrieve linked third-party material.

| Evidence | Recent catalog | Earlier mirror snapshot |
| --- | --- | --- |
| URL | [CISA JSON](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json) | [Initial data commit, 2025-01-27](https://github.com/cisagov/kev-data/commit/2dd57cfafb7bfc237b22d9cb0749fe44923d8c3f); exact JSON path `known_exploited_vulnerabilities.json` |
| Retrieval UTC | 2026-12-19T16:08:42Z | 2026-12-19T16:08:43Z |
| HTTP result | 200, application/json | 200, text/plain; valid JSON bytes |
| Bytes | 2001245 | 1088734 |
| SHA-256 | `995789d1d2691cf7b98643f2a1bf927ad3aeb4bc507d8ffbdd6b7907c1268bd1` | `1cddd7dceef5f5e5cd3848ba54e99965854fee84f5930d41f82aa340215b7afb` |
| Catalog version | 2026.12.18 | 2025.01.24 |
| Catalog release | 2026-12-18T19:46:51.5617Z | 2025-01-24T15:00:57.5282Z |
| Declared and observed count | 1861 | 1252 |
| Distinct CVE IDs | 1861 | 1252 |

Both JSON objects contain `title`, `catalogVersion`, `dateReleased`, `count`, and `vulnerabilities`. Every entry contains a valid `cveID` and ISO calendar `dateAdded`. The available date ranges begin 2021-11-03 and end 2026-12-18 and 2025-01-24 respectively. An additional `forensicTriage` field appears in the current schema. Accept optional unrelated fields while validating required fields and count. Distinct CVE additions by recorded UTC calendar date are the indicator unit; release timestamps are explicit UTC instants. Neither a catalog `dateAdded` nor a later download proves first historical public availability.

All 1252 earlier IDs remain present in the current catalog. There are 609 additional IDs; common records have changed, but no common `dateAdded` changed in this pair. This pair does not prove the absence of other revisions, removals or delayed additions. A single complete recent catalog supports a retrospective 2023-2025 reference over 156 weeks with nonconstant counts. Use a valid full catalog and explicit availability/coverage for a zero; a failed or incomplete response is NA. Historical as-of availability before the mirror began remains unverified. The recent release is later than Friday 18:00 UTC and the first-seen time is later still. The probe cannot establish that edition's as-of values.

## OFR FSI (FIN-01)

Rights: [OFR review](../../../../docs/validation/rights/ofr.md), [official monitor](https://www.financialresearch.gov/financial-stress-index/), and [OFR legal notices](https://www.financialresearch.gov/legal-notices/). The downloaded CSV contains the OFR-produced global index and derived regional/category contributions only. It contains no raw constituent vendor series and no contrary use terms were present in its header or publisher documentation. The delegated operator approves local retrieval, limited retention, transformation and replay of this published OFR-computed index for the experiment with source credit. Do not infer rights in the constituent data or authorize source-derived fixture redistribution or aggregate publication. Use synthetic fixtures.

| Evidence | Published CSV |
| --- | --- |
| URL | [OFR FSI CSV](https://www.financialresearch.gov/financial-stress-index/data/fsi.csv) |
| Retrieval UTC | 2026-12-19T16:08:43Z |
| HTTP result | 200, text/csv |
| Bytes | 519692 |
| SHA-256 | `e4bfb2a025fa9c889d9324b1050c9992d5ec8d1ef9e6432027eeb5677289332b` |
| HTTP Last-Modified | 2026-12-18T15:00:18Z |
| Date coverage | 2000-01-03 through 2026-12-16 |
| Records | 6825; strictly increasing dates, no duplicates |

The ten CSV columns are `Date`, `OFR FSI`, `Credit`, `Equity valuation`, `Safe assets`, `Funding`, `Volatility`, `United States`, `Other advanced economies`, and `Emerging markets`. All rows have ten fields and finite numeric contribution/index values. Only the signed global `OFR FSI` column is used. `Date` is ISO date only, with no intraday time; interpret it as the US market observation date assigned to the UTC calendar week. Exact decimal text includes variable scale and long decimal tails; preserve its value without binary floating-point conversion or pre-ranking rounding. The Friday file's newest observation is Wednesday 2026-12-16, consistent with the documented two-business-day lag for that release. HTTP modification is not proof of historical public availability, and retrieval was after the edition cutoff.

Compare the dates against the independently published NYSE cash equity session calendar ([2023-2025](https://ir.theice.com/press/news-details/2022/NYSE-Group-Announces-2023-2024-and-2025-Holiday-and-Early-Closings-Calendar/default.aspx), [2024-2026](https://ir.theice.com/press/news-details/2023/NYSE-Group-Announces-2024-2025-and-2026-Holiday-and-Early-Closings-Calendar/default.aspx), [2025-01-09 special closure](https://ir.theice.com/press/news-details/2024/The-New-York-Stock-Exchange-Will-Close-Markets-on-January-9-to-Honor-the-Passing-of-Former-President-Jimmy-Carter-on-National-Day-of-Mourning/default.aspx)). The OFR CSV unexpectedly includes observations on all 31 listed full exchange closures in the reference window. Explicitly retain such rows in the evidence and exclude them from the prototype expected trading-day mean under this declared calendar. Early closes are sessions. This is a documented prototype convention based on the OFR description of US trading days; the broader OFR holiday publication convention is unresolved. Preserve the difference and require M0 review before implementation. Do not choose the calendar from score results.

Of 749 expected reference sessions, 748 are present; 2024-02-14 is missing. The associated week is incomplete and excluded. The 31 extra closure-date rows are present but outside the specified calendar. There are 155 complete reference weeks, with nonconstant weekly means, exceeding the 104-week requirement. All eight expected sessions from 2026-12-07 through 2026-12-16 are present. The older 2023-2025 rows are from this one latest-revised file, not archived vintages. No older separate OFR vintage has been established. The [2023 OFR revision note](https://www.financialresearch.gov/press-releases/files/FSI_factsheet.pdf) establishes revisions; preserve the current snapshot as a retrospective input. Require separately authenticated vintages for as-of calculations. Do not infer historical availability from dates or the latest file.

## Other sources

| Source | Decision |
| --- | --- |
| IODA | No probe. [Rights review](../../../../docs/validation/rights/ioda.md) leaves applicable rights, observed monitored-hours denominator, roster and history unresolved. |
| GDACS | No probe. [Rights review](../../../../docs/validation/rights/gdacs.md) leaves downstream rights and first-alert historical evidence unresolved. |
| PortWatch | No probe. [Rights review](../../../../docs/validation/rights/portwatch.md) leaves third-party rights, comparable worldwide daily aggregate and coverage unresolved. |
| ACLED | No probe or account access. [Rights review](../../../../docs/validation/rights/acled.md) identifies account, license, AI use, retention and publication constraints. |

All four remain candidates and excluded from the two-domain experiment. No score or holdout outcome was calculated. Nine external synthetic diagnostic cases for valid, malformed, empty, incomplete, and nonfinite inputs passed. These are qualification checks; production adapter and contract tests remain owed. The next step may develop both local-only prototype contracts using this evidence. Exact as-of history remains unavailable for the full reference; use clearly labeled retrospective inputs and keep original vintages where available.
