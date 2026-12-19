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
