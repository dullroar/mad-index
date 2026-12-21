# PortWatch source review

metric: LOG-01
reviewed-on: 2026-12-19
probe: blocked
evidence: IMF PortWatch platform, 2025 working paper section 2 and IMF copyright terms; aggregate comparability, telemetry and rights remain unverified.

## Definition and access

The [IMF PortWatch platform](https://portwatch.imf.org/) describes an open platform based on UN Global Platform data and links to data access. The [2024 IMF guidance note](https://www.elibrary.imf.org/view/journals/007/2024/035/article-A001-en.xml) describes downloads, queries and APIs. Neither establishes a qualified exact endpoint, authentication, rate limits, pagination, time zone or data schema for the required worldwide daily aggregate. This review did not query a dataset. The platform mentions economy and regional aggregates, but a single official global daily port-call total or an approved reproducible construction has not been verified.

The IMF [2025 working paper, section 2](https://www.elibrary.imf.org/view/journals/001/2025/093/article-A001-en.xml), states that PortWatch provides daily port calls and shipment estimates for 1,666 ports and 24 maritime passages from 2019-01-01. Port calls count arrivals and departures for tankers and cargo ships. These counts concern covered vessels and ports, not every vessel or all trade. Do not mix passage transits, cargo volumes or monthly trade nowcasts with the daily port-call count. Port calls are a maritime activity proxy, not direct cargo loss or a measure of all supply-chain disruptions.

## History, coverage and revisions

The 2019 start is a documented coverage claim, not proof that 2023–2025 daily values are complete, comparable or available as originally published. The same paper says source AIS updates, method changes and changes in vessel and port coverage can revise data. It describes expanded port coverage and historical averaging for incomplete observations. Its historical series may therefore be retrospective. Preserve first-seen and observation dates and label later reconstructions; do not claim a past vintage without evidence. Verify the actual roster, vessel classes, port definitions, series revisions, historical data and release lag before selecting a reference.

The paper notes that AIS reception may be poor in some places. The IMF's [2019 vessel traffic paper, section on port calls](https://www.elibrary.imf.org/view/journals/001/2019/275/article-A001-en.xml) describes missing detections from weak AIS coverage, disabled transponders or ports absent from the database. That paper discusses a different provider and is evidence of the general measurement risk, not proof of the present PortWatch implementation. A falling count alone cannot distinguish lost telemetry from a genuine decline. A zero or filled estimate does not prove complete observation. Require coverage and missingness evidence for all seven days and a comparable port roster; otherwise withhold LOG-01.

## Rights and decisions

The [IMF copyright and usage terms](https://www.imf.org/en/About/copyright-and-terms), reviewed 2026-12-19, permit specified IMF Data uses with conditions including attribution and disclosure of material transformation. They direct users to third-party rights holders for material not attributed to IMF. Whether the selected PortWatch data qualify under those terms and what rights attach to UN Global Platform and underlying AIS material remain unresolved. The IMF's general data policy is not proof of rights to every third-party feed. No terms were accepted. The registry remains candidate.

| Use | Disposition | Reason |
| --- | --- | --- |
| Bounded retrieval probe | Blocked pending operator authorization | Exact source terms, protocol and authorization remain open. |
| Routine retrieval | Blocked | Source qualification and operational approval are incomplete. |
| Local retention | Blocked pending rights clarification | Applicable PortWatch and third-party terms are not established. |
| Transformation | Blocked pending rights clarification | Confirm the selected dataset falls within the IMF Data grant and third-party conditions. |
| Aggregate publication | Blocked pending rights clarification | Attribution and transformation conditions and third-party rights need confirmation. |
| Example fixtures | Blocked pending rights clarification | Permission for redistributable source examples is unresolved; use synthetic fixtures. |
| Raw redistribution | Blocked pending rights clarification | Third-party and dataset-specific rights remain unresolved. |
| Offline replay | Blocked pending rights and history | Permitted snapshots, retention and comparable vintages remain unverified. |

## Go/no-go

Go only after an authorized qualification establishes an official worldwide daily total or an approved reproducible aggregate, consistent port and vessel definitions, complete daily coverage and permitted 2023–2025 history. Establish revisions and a method to detect missing telemetry independently of a decline. Verify release timing and all intended rights. SPEC section 4.2 requires seven eligible days, a positive seasonal median and at least ten complete reference weeks. If those tests fail, withhold the score or approve a versioned method change. Do not substitute monthly modeled trade estimates.

## M2 use decisions

Reviewed 2026-12-19. These dispositions do not authorize access or accept terms. The [IMF copyright and usage terms](https://www.imf.org/en/About/copyright-and-terms) describe conditions for IMF Data, including attribution and disclosure of material changes, and direct users to third-party rights holders for their material. Whether those terms cover the selected PortWatch output and the UN Global Platform and underlying AIS rights is unresolved. Restrictions on AI access are also unresolved. The [PortWatch platform](https://portwatch.imf.org/) describes open access and links to its data; that statement alone does not resolve the rights of each input or use.

| Use | Project decision |
| --- | --- |
| Retrieval | Blocked pending exact dataset terms and bounded operator authorization. |
| Retention | Unresolved; block new retention until rights and duration are approved. |
| Transformation | Unresolved for the selected dataset and third-party material; block until approved. |
| Aggregate publication | Unresolved; block until applicable rights and attribution are confirmed. |
| Examples | Unresolved for source-derived examples; use synthetic fixtures. |
| Redistribution | Unresolved; block raw redistribution. |
| Replay | Unresolved; block source replay until historical access and retention are approved. |

## LOG-01 coverage test

The candidate is PortWatch daily port activity, not its monthly trade nowcast or passage transit series. The [2025 IMF working paper, section 2](https://www.elibrary.imf.org/view/journals/001/2025/093/article-A001-en.xml), describes daily arrival and departure counts for tankers and cargo ships at 1,666 ports and 24 passages, with AIS data from the UN Global Platform. It does not establish a worldwide daily total, complete observations or a stable roster. The [2026 IMF working paper, section 2](https://www.elibrary.imf.org/view/journals/001/2026/099/article-A001-en.xml), describes port additions and boundary changes. These changes require a versioned comparability assessment. A third-party [dataset description](https://www.tgis.ai/lab/datasets/imf-portwatch) identifies the candidate ArcGIS item `959214444157458aad969389b3ebe1a0` as Daily Port Activity Data v2. Its ownership, present endpoint, fields and terms are not independently confirmed by IMF documentation in this review. Do not query it until the operator verifies the official item and terms. The exact qualified endpoint, schema, authentication, rate limits, pagination, daily time zone, release lag and revision schedule remain unknown.

An official worldwide daily total is not established. A sum of port rows is only a proposed construction, subject to separate approval: freeze a documented global port roster and vessel classes, verify unique port-day keys, exclude passages and overlapping or duplicate ports, and sum the same definitions each day. Establish that this produces a comparable global measure rather than a changing subset. Do not silently accept imputed values as observed calls. A row or zero alone is not proof of AIS reception. Require independent documented telemetry or quality evidence for each included port and day that distinguishes loss of reception from a true decline; if unavailable, withhold LOG-01. Treat missing, failed, late and revised data separately. Do not fill gaps or substitute monthly estimates.

For each complete Monday-to-Monday UTC week, prove exactly seven eligible daily totals using verified source day boundaries, complete retrieval and the same roster, classes and definitions. Preserve permitted original snapshots, receipt time and hash, and distinguish retrospective reconstruction from a demonstrable as-of vintage. For the seasonal reference use baseline weeks only, circular ISO week matching within two week numbers, folding week 53 into 52. Require at least ten complete comparable reference weeks and a positive median. The m2-01 vintage audit warns that later retrieval does not establish publication at a past cutoff. A roster, boundary, method or telemetry break stops comparison unless a reviewed version establishes comparability.

## Bounded probe

Proposal only; no acquisition is authorized. If the operator establishes rights, an exact official endpoint, free access and the independent telemetry source, compare the fixed recent non-test week 2025-12-01 00:00 through 2025-12-08 00:00 UTC with the older development window 2023-01-02 00:00 through 2023-02-06 00:00 UTC and 2024-01-01 00:00 through 2024-02-05 00:00 UTC. The older windows give ten candidate weeks, not ten proven eligible seasonal weeks. Apply the actual seasonal rule to each target week and collect no additional data without a new decision. Do not inspect 2026 holdout outcomes. These windows cannot prove complete 2023-2025 history or historical publication dates.

Cap the entire proposal at 20 requests and 20 pages, including redirects and retries, 20,000,000 transferred bytes, 30 minutes elapsed and $0. No automatic retries. Stop before any ceiling or charge, if cost is unknown, or on changed terms, authentication, unexpected host, schema, truncation or unverified pagination. If the roster and all needed rows cannot fit the cap, stop; do not call a partial aggregate global. Record request parameters, actual UTC receipt times, hashes, bytes, failures and costs outside Git under approved retention terms.

Pass only if the operator verifies the exact official dataset, rights and a complete comparable global series or separately approves a reproducible aggregate; all seven daily totals and independent telemetry are complete; and the applicable seasonal reference has at least ten eligible weeks and a positive median. Verify revisions, unit, time zone, port mix and definitions against dated documentation. A missing day, unexplained telemetry gap, changed port boundary, incomplete page, unknown rights or insufficient history stops qualification and withholds the metric. No zero, historical vintage or comparability is inferred from absence of evidence.

## Public queue on 2026-12-21

Candidate status grants no use. Review passage transits first. Verify
the Suez, Hormuz, Bab el-Mandeb, Panama and Malacca IDs and boundaries.
Separate directions, tanker and container counts. Then review ports
with the coverage test above. Both depend on AIS. Require separate
terms, contributor and telemetry evidence for each product. Reject
partial pages, quota failures and roster breaks. Neither fills rail gaps.
