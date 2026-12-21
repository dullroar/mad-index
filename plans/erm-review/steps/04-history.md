---
id: 04-history
status: done
depends_on: [03b-events]
touches:
  - scripts/dashboard.py
  - dashboard-src/index.html.in
  - dashboards/index.html
  - tests/test_dashboard_history.py
  - tests/test_dashboard_public.py
  - tests/test_dashboard_shipping.py
  - DESIGN.md
lane: none
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_history test_dashboard_public test_dashboard_shipping && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Calendar tests and offline Chromium at 360 and 1360 px passed."
---

# Make clusters, timing and uncertainty visible

Extend the existing heat table. Align seven small charts on the same
calendar, show gaps and provide a text equivalent. Link the selected week
to the Brief, a rank versus movement plot, and Area detail. Preserve the
existing filters. Show local versus national shipping gaps of at least
25 points on matching snapshots only. Never add a shipping vote.

Allow a selected area and High or Watch-or-higher. Show co-occurrence
for the same week and calendar offsets −1, +1 and +2. For each pair,
report joint hits and the number of eligible pairs with both observations
and no intervening gap. Do not compress the calendar or infer causality.
Separate the eight-week sample from reference statistics. Include period
rollups of highs, watches, coverage, longest run and median rank. Label
partial periods. Keep preview thresholds and rolling views separate from
official colors, exports and alerts.

Test year boundaries, empty denominators, identical highs, missing rail,
no edition, status filters and long histories. Inspect keyboard focus,
mobile width, print, contrast and gap labels in a local browser.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
