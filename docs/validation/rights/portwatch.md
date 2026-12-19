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
