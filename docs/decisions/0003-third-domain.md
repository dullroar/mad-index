# Decision 0003: Third experimental domain - geomagnetic hazard

Status: accepted for local retrospective implementation and development replay
Date: 2026-12-19

series: MAD-experimental-3
method-version: 1.0.0
metric-id: HAZ-KP-01
source-id: gfz_kp

The [qualification evidence](../../plans/archive/incremental/records/i03.md) supports GFZ's official, IAGA-endorsed planetary Kp index. The [source review](../validation/rights/gfz-kp.md) describes its scope and rights. Use one contextual geomagnetic hazard domain, in addition to CYB-01 and FIN-01. The full human-readable label is geomagnetic hazard (Kp G3-or-higher interval hours). This is a narrower natural-hazard stress measure relevant to PNT and infrastructure exposure. It does not estimate realized disruption or represent all natural hazards. The original six-domain target and GDACS work remain separate.

## Frozen contract

- Endpoint: `https://kp.gfz.de/app/json/`, `index=Kp`, `status=def`. The response is a JSON object with exactly `meta`, `datetime`, `Kp`, `status`. Require `meta.license` equal to `CC BY 4.0` and `meta.source` equal to `GFZ Potsdam`; require the three arrays to have equal lengths. Reject duplicate JSON keys, invalid or nonfinite numbers, malformed times, array mismatches, duplicate starts, unknown status and metadata changes.
- A timestamp is a canonical `YYYY-MM-DDTHH:MM:SSZ` three-hour interval start (hours 0, 3, 6, 9, 12, 15, 18, 21; minute and second zero). The Kp value is an exact decimal or integer in 0 to 9 with fractional part 0, .333 or .667. Do not round. A missing/null/negative value is an ineligible slot. A definitive value has status `def`; exclude preliminary values and forecasts. Preserve the raw snapshot and the receipt rather than rewriting values.
- A complete observation week has 56 expected starts on the Monday-to-Monday UTC interval. Require exactly one eligible observation at each start. A missing or ineligible slot makes the weekly metric NA. Expose expected and valid counts and missing dates. A complete week with no qualifying slot has zero hours. Each Kp >= 7 slot contributes exactly three hours. Raw unit `kp-ge-7-hours`, exact nonnegative integer multiple of 3, range 0 to 168. NOAA calls Kp 7 G3 strong; G4 severe starts at 8. Avoid equating interval hours with exact storm duration.
- Reference interval is 2023-01-02 through 2025-12-29 exclusive, 156 expected weeks; require at least 104 eligible nonconstant weeks. Freeze actual source receipts and hashes. Use retrospective reference and editions only for the new metric. As-of editions with the third metric remain incomplete pending a separate nowcast and cutoff contract; first-seen time and unproved historical availability must remain explicit.
- Keep the original calendar for FIN in this development experiment and record its limitations. Date horizon ends 2027-01-01. A prospective change needs a reviewed calendar extension and sensitivity check. Existing KEV and OFR retained authorized original bytes may be imported for local retrospective replay with their actual timestamps and hashes, under their reviewed source-specific terms and credit. Do not reacquire them for this experiment or examine 2026 holdout values.
- Use equal weights `1/3` for the three domains. Use the same midrank and exact arithmetic. Complete-case headline, denominator 3 for bounds, coverage and breadth. Concurrence is true if all three domain ranks are at least 90, false if complete and fewer, unknown if incomplete. This is a heuristic. Compare changes only within the same series, method and vintage.

## Rights and validation

The GFZ data publication [DOI 10.5880/Kp.0001](https://doi.org/10.5880/Kp.0001) uses CC BY 4.0. Credit GFZ, the data publication and [Matzka et al. (2021)](https://doi.org/10.1029/2020SW002641) and identify derived calculations. Approve retention, transformation and local replay of the qualified data. Record actual retrieval time and hash; no routine retrieval or source-derived fixtures in Git are authorized. Publication and redistribution remain blocked by the project release process. No user data, credentials, raw values or private paths may enter tracked files.

Bind the experimental method and exact three-source registry separately from the prototype. A versioned input manifest pins the full definitive Kp snapshot and retained KEV/OFR receipts. Verify code and registry identity and retain both old and new series artifacts. Run the offline CLI for complete and incomplete development examples, preserving the withheld holdout and historical cutoff limitations. Independent gate and review evidence precedes any later prospective work.
