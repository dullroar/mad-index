---
id: 05-reference
status: done
depends_on: [04-history]
touches:
  - scripts/dashboard_reference.py
  - scripts/AGENTS.md
  - scripts/dashboard.py
  - dashboard-src/reference-summary.json
  - dashboard-src/index.html.in
  - dashboards/index.html
  - tests/test_dashboard_reference.py
  - tests/test_dashboard_public.py
  - DESIGN.md
  - SPEC.md
lane: none
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_reference test_dashboard_public && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Synthetic distribution and eligibility tests passed."
---

# Measure how often a review would occur

Build a separate offline reducer for approved inputs. Use synthetic
development rows, including ties, constant series, unknowns and a sparse
seasonal window. Reproduce the exact fixed reference and exclude each
reference observation from its own comparison. Never infer an underlying
distribution from the eight editions or the three public sample series.

Report the histogram of 0, 1, 2 and 3+ highs on complete weeks, plus
incomplete weeks with definite, possible and excluded reviews. Give lower
and upper counts of weeks at least as extreme as the selected high count.
Show the eligible denominator for each pair in a co-high matrix.
Frequency of review is distinct from false alarms. An independence
example may illustrate roster sensitivity but cannot estimate the actual rate.

Where allowed, derive reference min, P10, P25, median, P75, P85, P90,
P95 and max with a documented quantile rule. Draw a labeled strip in
the measure's own units. Withhold restricted extrema. Show distance from
median in units of 1.4826 times median absolute deviation when positive.
Only use a multiple of the maximum for a positive maximum on a meaningful
ratio scale. Add absolute-change ranks for Energy and Finance as context.
For seasonal comparisons use circular ISO week ±2, fold 53 to 52, exclude
self and require ten peers. Give peer count, median difference and rank.

Test ties, gaps, week 53, short history, nonpositive denominators and
an unchanged official band. Rebuild the script index. Keep unapproved
summaries absent and explicitly label unavailable results.

As a dependence diagnostic, use the participation ratio
`trace(R)² / trace(R²)` for a rank correlation matrix R. Use complete
common weekly ranks only. Withhold it for
constant inputs or inadequate common history. Never call it a measured
number of independent systems or use it to weight votes.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
