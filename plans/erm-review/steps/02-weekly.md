---
id: 02-weekly
status: done
depends_on: [01b-fields]
touches:
  - scripts/dashboard.py
  - dashboard-src/sources.json
  - tests/test_dashboard_monitor.py
  - tests/test_dashboard_shipping.py
  - dashboard-src/index.html.in
  - dashboards/index.html
  - tests/test_dashboard_weekly.py
  - tests/test_dashboard_public.py
  - SPEC.md
  - DESIGN.md
lane: none
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_weekly test_dashboard_public test_dashboard_monitor test_dashboard_shipping && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Worked examples, thresholds and gap tests passed."
---

# Explain the weekly result and warn when evidence is thin

Apply the [direction review](../direction.md) before adding summaries.
Replace the blanket direction claim in DESIGN.md. Keep existing area
arrays compatible with all consumers. Validate separate definitions
for each scored and context series. Preserve the roster and exact input
scope checks. Test negative values, opposite directions, neutral capacity,
coverage changes and the December diesel example. Require unchanged
official votes. Label Tail Stress as upper-tail concentration.

Extend the existing timeline. Use the published bands for votes. Show
observed High and Watch separately, coverage, high-count bounds and
review state. Use seven as the denominator even with missing areas.
Keep no edition distinct from a reviewed edition with all seven missing.

For each available displayed fixed rank p, add max(0, p − 50)² to S.
For m missing ranks display Tail Stress from 2√(S/7) to
2√((S + 2500m)/7). Round only at display. Label this descriptive.
In detail show the mean of the top three ranks with the same low and
high substitutions. Neither measure changes the review trigger.

Show signed rolling minus fixed. Flag absolute gaps of at least 15 points
or different bands. Show unavailable when rolling is absent. Add one-
and four-week rank changes over contiguous valid weeks. Keep the existing
change in native units. Show the fastest risers with ties and mark jumps
of at least 15. Label three consecutive Watch-or-higher weeks. Keep High
runs distinct. Only call a High new after four observed non-high weeks.
Call a current High persistent with at least four highs in six complete
weeks. Show 13-week high frequency with its denominator and all gaps.

Warn at 80 to below 83 percent inpatient reporting and drops over five
points. Below 80 withhold the vote. Distinguish late data from low coverage.
Mark holiday periods, exact ties where known and near-threshold readings
as context. Use 87.5–92.5 only as a visual guide. Make no confidence claim.
Use the [worked examples](../evidence.md), all-null bounds, ties, exact
thresholds, hospital revisions and gaps as regression cases.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
