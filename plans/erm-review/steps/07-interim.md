---
id: 07-interim
status: done
depends_on: [06-exports]
touches:
  - dashboard-src/interim.json
  - dashboard-src/index.html.in
  - scripts/dashboard.py
  - scripts/dashboard_publish.py
  - dashboards/index.html
  - dashboards/latest.json
  - dashboards/feed.xml
  - tests/test_dashboard_interim.py
  - tests/test_dashboard_public.py
  - tests/test_dashboard_exports.py
  - SPEC.md
  - DESIGN.md
  - docs/dashboard-operations.md
lane: none
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_interim test_dashboard_public test_dashboard_exports && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Ten slots tested. No elapsed cutoff. Full export head 731f383 ran 327 tests with one template history skip."
---

# Add ten optional weekly slots without changing either original series

Use a separate reviewed public aggregate file. Do not alter weeks.json,
trial.json or the sealed projector. Accept unique ordered Mondays from
2026-12-14 through 2027-02-15 only. Close at 18:00 UTC on the following
Friday, from December 25 through February 26. Require a documented review
time after cutoff. Distinguish receipts available by cutoff from later
reconstructions. Preserve the first release and label revisions.

Use the same six inputs and join the eligible Health point by Monday as
in T7/1. Show the actual Health snapshot date even if it is later.
Require source-specific authority and comparable fixed references.
A missing measure stays missing. A Health report alone cannot create an
edition. An empty Interim file is valid. Never use trial material to fill the gap.
Use a reviewed manual aggregate import first. Require exact schema, date,
precision, eligibility and provenance checks. Include the Interim label
in navigation, rollups, export and subscription items.

Test the first and last eligible Mondays, early review, overlaps,
duplicates, unreviewed slots, later snapshot, nonconsecutive rows, CDC
revision and an adjacent first trial row. Verify unchanged trial bytes,
Friday count and acceptance denominator. Test publisher rebuild from
current reviewed inputs with a stale local copy and fail closed.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
