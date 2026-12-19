# OFR Financial Stress Index rights and history review

metric: FIN-01
reviewed-on: 2026-12-19
probe: blocked
evidence: OFR documentation and legal notices linked below; no dataset or sample retrieved.

Disposition: candidate. The source review does not authorize collection or release. Confirm the download target, applicable rights and operator authorization before a bounded probe.

## Publisher documentation

- [OFR FSI page](https://www.financialresearch.gov/financial-stress-index/), reviewed 2026-12-19, provides a "Download all data" control for the global index. The documentation view did not expose its target URL or format. The exact direct locator, download format and global column name are therefore unresolved; do not assume the STFM API serves FSI. OFR's [2023 statement](https://www.financialresearch.gov/public-appearances/2023/04/11/remarks-of-james-martin-at-regtech-summit/) says its published data products were downloadable without registration, while only some had APIs. Confirm current behavior and any rate limits before use.
- The FSI page describes a daily market-based global financial stress index built from 33 market variables. Values are signed relative to historical conditions: positive is above average, negative below average. It is an index, not a percentage, currency amount, direct count of financial failures or universal measure of economic harm. Confirm actual numeric precision and the global series field in an authorized sample.
- OFR calculates after each U.S. trading day and says published data are current from two business days prior. The precise expected trading-day and holiday calendar, exceptional closures, publication time, and historical cutoff evidence remain unresolved. Verify each expected date; no weekend interpolation or silent forward-fill.
- [June 2023 indicator update fact sheet](https://www.financialresearch.gov/press-releases/files/FSI_factsheet.pdf), page 2: OFR revised values from 2022-01-01 through 2023-06-27 after replacing seven indicators. [FSI page](https://www.financialresearch.gov/financial-stress-index/) reports corrections for four dates in May 2026. These are evidence that current values can differ from historical releases. The page links an [FSI revision history workbook](https://www.financialresearch.gov/financial-stress-index/files/FSI_Revision_History_2023-06-27.xlsx); its contents were not inspected. Archived as-of vintages, complete 2023-2025 coverage and 2026 cutoff availability remain unverified.
- [OFR legal notices, Copyright Status](https://www.financialresearch.gov/legal-notices/): no copyright may be claimed for works on the site created by federal employees in their duties, and OFR requests credit for copying. Copyrighted material on or linked from the site requires rights-holder consultation. The [FSI indicator list](https://www.financialresearch.gov/financial-stress-index/files/indicators/) identifies third-party market inputs and states the underlying series are pulled from Refinitiv Datastream. Rights in those inputs are separate from the published OFR index. The FSI page disclaims that use is necessarily free of privately owned rights. Do not infer a license to the underlying vendor data from the published index.

## Use decisions

| Use | Source evidence and project disposition |
| --- | --- |
| Retrieval and bounded probe | OFR offers a download and describes free unregistered downloads in 2023. Blocked pending current locator and format, applicable rights and explicit operator authorization. |
| Local retention | OFR's federal-work notice supports reuse where applicable, but the exact status of the published dataset and any third-party material within it is not established. Blocked pending clarification and storage policy. |
| Transformation | Federal-work notice is relevant; status and scope of this file remain unresolved. Blocked pending rights review and method approval. |
| Aggregate publication | OFR requests credit and warns about private rights. Blocked pending confirmation for this published series and separate release approval. Do not use marks or imply endorsement. |
| Examples | Synthetic fixtures permitted. OFR-derived examples blocked until file rights and redistribution are resolved. |
| Redistribution | Blocked pending confirmation of rights for the published file and any included third-party content. Do not redistribute underlying vendor series. |
| Replay | Blocked for source snapshots pending retention and reviewer access rights. Synthetic offline replay remains possible; state any reproducibility limits. |

## Proposed qualification

Once rights and the operator's bounded probe decision permit it, inspect the page's download target and retrieve one recent full-file snapshot only. Record URL, response status, time, hash, format, headers, global field and precision. Test recent expected trading days against an independently specified calendar and two-business-day availability. Because a full file may include older rows, inspect a bounded 2023-2025 date window from the same permitted snapshot for coverage and values. A current file's old rows are not historical vintages. A separately authorized older archived snapshot, if identified, should establish its bytes, publication time, field mapping and comparison to current values. A few samples cannot prove all historical cutoff availability.

Go for FIN-01 only after the exact full-series locator and field, source rights, authorized probe, expected calendar, historical coverage and revision strategy pass review. Preserve original vintages and label later-data reconstruction retrospective. Otherwise retain an incomplete result and do not substitute STFM or another financial index.
