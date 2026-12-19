# OFR Financial Stress Index source contract: FIN-01

Source ID: `ofr_fsi`. Publisher: Office of Financial Research. Version: prototype 1, 2026-12-19. Owner: prototype operator. Review before M0 acceptance and M1 implementation. Evidence: [bounded probes](../../plans/prototype/records/probes.md), [rights review](../../docs/validation/rights/ofr.md), [OFR monitor](https://www.financialresearch.gov/financial-stress-index/). The published full-series CSV is `https://www.financialresearch.gov/financial-stress-index/data/fsi.csv`. Do not assume the STFM API serves this series. No routine collection is authorized by the bounded probe; verify access limits and review a separate request path.

## Meaning and scope

The global OFR FSI is a signed, dimensionless market-based index of financial stress relative to historical conditions, not a percentage, loss or count of incidents. The index combines 33 financial variables and covers US, other advanced and emerging markets; coverage is not all financial activity. Higher values indicate more stress. Do not redistribute or infer rights in underlying vendor data.

## Fields and precision

The observed CSV header has ten columns: `Date`, `OFR FSI`, `Credit`, `Equity valuation`, `Safe assets`, `Funding`, `Volatility`, `United States`, `Other advanced economies`, `Emerging markets`. Use only the signed global `OFR FSI` value. Validate header and row shape, canonical ISO dates, strict increasing unique dates, finite numeric values and complete response. Parse decimal text as exact `Decimal`; preserve source scale and value with no binary float conversion or pre-ranking rounding. Retain source bytes, header, retrieval time, HTTP metadata, hash and adapter version in permitted external storage. No intraday observation timestamp appears in the date field.

## Calendar, timing and aggregation

Assign the US market observation date to its UTC calendar week. For this prototype use the published NYSE cash-equity full-session calendar including scheduled and exceptional full-day closures; early-close days remain sessions. Version the calendar and its source evidence, including the 2025-01-09 closure. Exclude non-session dates from the expected-session mean even if OFR supplies a row. Retain and audit such rows and the exclusion reason; do not treat them as missing. The reference probe found 31 extra closure-date rows. OFR's own broader holiday convention is unresolved; M0 review must accept this declared convention before implementation.

For each complete ISO week, take the arithmetic mean of all expected session values using exact rational arithmetic over the source Decimal values, with no pre-ranking rounding. Every expected session must have a valid unique value. A missing session, malformed or empty file, stale or partial response gives `NA`, not zero. A real zero is valid. A shortened holiday week is complete only when all its expected sessions are present; a week without expected sessions is `NA`. OFR describes a two-business-day publication lag; record source release information and first-seen time separately. An as-of edition may use only information evidenced available by Friday 18:00 UTC after the observation week. Without a source publication timestamp, first-seen is the conservative floor; HTTP modification alone does not prove availability.

The probe found 748 of 749 expected 2023-2025 sessions, missing 2024-02-14. Exclude that week; 155 complete weeks remain, with nonconstant means. These values are from one latest-revised file and the reference is **retrospective**, not historical as-of evidence. OFR revised 2022-2023 values and corrected dates in 2026. Preserve original snapshots and issue separate revisions; do not overwrite original results. Archive availability and exception handling remain to be qualified. Require at least 104 eligible nonconstant reference weeks and record all exclusions and hashes.

## Rights and checks

The [probe record](../../plans/prototype/records/probes.md) approves local retrieval, limited retention, transformation and replay of the published OFR-produced index with source credit. Source-derived fixture redistribution, aggregate publication and underlying vendor data are not approved. Keep permitted blobs external and immutable and record each retrieval separately. Use synthetic fixtures only. Test malformed headers and values, duplicate dates, nonfinite values, empty and partial files, holiday and exceptional closure exclusions, valid zero, missing sessions, late revisions and cutoff behavior before adapter acceptance.
