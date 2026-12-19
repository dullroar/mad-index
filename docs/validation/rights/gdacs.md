# GDACS source review

metric: HAZ-01
reviewed-on: 2026-12-19
probe: blocked
evidence: GDACS API quick start v2 and March 2025 terms; historical first-alert and downstream rights remain unverified.

## Publisher evidence

GDACS is a UN and European Commission cooperation framework. Its [API quick start v2, pages 1–2](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf), reviewed 2026-12-19, says API data are free and asks users to acknowledge “Global Disaster Awareness and Coordination System, GDACS”. It documents GeoJSON search, XML feeds and per-event information. Its example searches span 2021–2023. This is not proof of complete archives, original vintages or rights for every downstream use. The guide documents pages of at most 100 records, ordered by end date, and a page number parameter. It does not establish a request rate limit or historical completeness. The guide does not state that API credentials are required; this review did not verify actual access. The separate Virtual OSOCC is restricted and is outside this review.

The [March 2025 terms, sections 2–6](https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Mar_25.pdf), reviewed 2026-12-19, describe modeled impact estimates and warn that alerts may need validation. They do not guarantee completeness or timeliness and say data may change without notice. Alerts do not replace official local warnings. Earthquake, tsunami and cyclone notifications can be automatic and unreviewed. Global scope does not establish equal monitoring coverage. The [earthquake model](https://gdacs.org/Knowledge/models_eq.aspx) uses hazard, exposed population, vulnerability and coping capacity; this is not a count of observed casualties or damage.

## History and time semantics

SPEC section 4.2 counts a distinct `(event_type, event_id)` at its first orange or red publication, not each episode or later escalation. An episode is an update associated with an event; do not treat each episode as a new event. The API guide says event sublevel information exists, but this review has not verified its identifiers, complete episode history, publication timestamps, revisions, time zones or ordering. A current event date, last update or final classification is not proof of the first qualifying publication or its availability at a past cutoff. A reconstruction from later data is retrospective only; do not call it an as-published vintage.

The [2014 GDACS guidelines, pages 5 and 18](https://www.gdacs.org/Documents/GDACS%20Guidelines%202014_-_FINAL.PDF) describe preliminary estimates and later updates. The [GDACS 2019 meeting record, page 3](https://www.gdacs.org/Public/download.aspx?id=166&type=DC) says drought alerts became operational in October 2018. The [earthquake methodology](https://data.gdacs.org/Knowledge/models_ts.aspx) states that USGS shakemaps entered the algorithm in September 2017. These are known changes, not a complete change log. Comparable history for earthquakes, cyclones, floods, volcanoes, wildfires and droughts across the proposed reference period remains unverified. Freeze a supported hazard roster only after evidence review; do not infer a stable history from current availability.

## Use decisions

The registry remains candidate. These are use-level findings, not source approval. No feed was queried and no terms were accepted.

| Use | Disposition | Reason |
| --- | --- | --- |
| Bounded retrieval probe | Blocked pending operator authorization | Free API documentation supports availability, but authorization and a bounded protocol are separate. |
| Routine retrieval | Blocked | Source qualification and approval are incomplete. |
| Local retention | Blocked pending rights clarification | The guide does not establish retention scope or duration. |
| Transformation | Blocked pending rights clarification | Downstream transformation rights are not explicit in the reviewed terms. |
| Aggregate publication | Blocked pending rights clarification | Attribution alone does not establish this use. |
| Example fixtures | Blocked pending rights clarification | Separate permission for redistributable examples is not established. Synthetic fixtures remain available. |
| Raw redistribution | Blocked pending rights clarification | No explicit redistribution permission was found. |
| Offline replay | Blocked pending rights and history evidence | Retention, permissible access to snapshots and historical vintages are unresolved. |

## HAZ-01 go/no-go

Go only after authorized, permitted qualification verifies complete paginated results, stable event and episode identities, first orange/red publication and availability times, comparable hazard classifications and history, and each required use right. Test revisions, missing pages and escalations. Record observation and publication time separately and preserve original vintages. If first-notice evidence is unavailable, withhold as-published HAZ-01. A retrospective series or different formula needs a reviewed, versioned method change. No substitution or score follows from this review.

## M2 use decisions

Reviewed 2026-12-19. The [API quick start v2, pages 1–2](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf) documents free API access and attribution. The [March 2025 terms, sections 2–6](https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Mar_25.pdf) limit reliance and permit changes without notice. Neither establishes all downstream rights. The seven decisions below remain separate; none authorizes a run.

| Use | Decision | Evidence or unresolved condition |
| --- | --- | --- |
| Retrieval | Proposed bounded probe only, pending operator authorization | API guide pages 1–2; routine collection remains blocked. |
| Retention | Blocked | Permitted scope and duration are unresolved. |
| Transformation | Blocked | Permission for derived data is unresolved. |
| Aggregate publication | Blocked | Attribution alone does not establish this right. |
| Examples | Blocked | Redistribution of source examples is unresolved; use synthetic examples. |
| Redistribution | Blocked | Raw redistribution rights are unresolved. |
| Replay | Blocked | Retention and historical vintage rights remain unresolved. |

AI-specific access or processing limits are not established by the reviewed documents. Stop and obtain clarification before such use. No credential requirement or price beyond the guide's free API statement has been verified in operation.

## HAZ-01 coverage test

The [feed reference](https://www.gdacs.org/feed_reference.aspx), reviewed 2026-12-19, describes feeds updated every six minutes. This is not an availability guarantee. The API search endpoint is `https://www.gdacs.org/gdacsapi/api/Events/geteventlist/SEARCH`; the guide describes GeoJSON, date filters, pagination and event sublevel information. It does not prove complete history, schema stability, publication lag, withdrawal history or original vintages. Global scope does not prove uniform geographic coverage.

For each proposed class—earthquake, tropical cyclone, flood, volcano, wildfire and drought—verify event type and ID, episode ID, incident time, publication and update times, color, geography, source time zone and first availability. Trace all available episodes in order. Count an event once at its first published orange or red notice; a green notice, later orange escalation, later red revision and withdrawal have distinct effects. Compare events starting before the week with notices inside it. A current end date, incident date, final color or last update cannot establish the first qualifying publication. Search and page order by end date do not establish publication order. Check late additions, corrected colors, deletions, duplicate IDs and missing episodes against independently preserved source evidence.

The 2014 guidelines, pages 5 and 18, describe updates; the 2019 meeting record, page 3, places operational drought alerts in October 2018. The earthquake methodology documents a September 2017 model change. These dated locators are linked above. Comparable class definitions and archival coverage for each class in 2023–2025 remain unverified. Record taxonomy and model changes by class and period; do not treat a current roster as proof of historical coverage. If original publication and availability evidence is absent, a later reconstruction is retrospective only. It cannot establish an as-published cutoff vintage.

Pass only if the operator establishes complete pagination and event histories, stable identifiers, first qualifying publication and cutoff availability, class and geographic coverage, treatment of withdrawals and revisions, and permitted uses. A sample alone cannot prove full history. Distinguish a verified zero from absent telemetry, failed requests and late revisions. Stop on any missing page, unexplained break, changed terms, unknown right or unsupported timestamp; retain the failure record and withhold the affected as-published metric. A different formula or retrospective series requires a reviewed versioned method change.

## Bounded probe

This is a proposal, not authorization. After separate operator approval and rights review, inspect two fixed Monday-to-Monday UTC windows: 2025-11-03 through 2025-11-10 as a recent non-test window, and 2023-02-06 through 2023-02-13 as an older window. Do not inspect 2026 holdout outcomes. Include events active before each window and follow their available episode histories; independently establish the query boundaries before execution. These samples do not establish the full 156-week reference.

Cap the entire probe at 20 HTTP requests, including all pages, event details and retries; at most 100 records per page, 2,000,000 response bytes total, 30 seconds per request and 10 minutes elapsed. Stop before exceeding any cap. The maximum authorized monetary charge is $0; if a charge is possible or unknown, stop before retrieval. The cap does not assert that labor, storage or bandwidth have no cost. Do not increase limits without new operator approval. If more pages or episodes are needed, record incomplete coverage and stop.

For every request record the exact parameters, status, UTC receipt time, bytes and response hash in the external evidence area. Preserve immutable originals only if retention is permitted. Record page counts, boundary events, source timestamps, identities, revisions, withdrawals and class coverage. Check a terminal page or other documented completion evidence; a short page alone is not proof of completeness. Compare permitted archived notices with later responses where available. Failed or blocked access, unknown cost, incomplete pagination, ambiguous dates or insufficient archive evidence is a stop, not a zero. No probe or feed access was performed in this review.
