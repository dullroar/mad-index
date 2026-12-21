---
id: 09-pulse
status: done
depends_on: [08-qualification]
touches:
  - scripts/dashboard.py
  - scripts/dashboard_daily.py
  - scripts/AGENTS.md
  - scripts/dashboard_publish.py
  - dashboard-src/daily.json
  - dashboard-src/index.html.in
  - dashboards/index.html
  - dashboards/latest.json
  - dashboards/feed.xml
  - tests/test_dashboard_daily.py
  - tests/test_dashboard_public.py
  - tests/test_dashboard_exports.py
  - docs/dashboard-operations.md
  - DESIGN.md
  - SPEC.md
lane: none
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_daily test_dashboard_public test_dashboard_exports && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Weekly results invariant under synthetic daily events and corrections."
---

# Build the provisional daily view and measure source freshness

Require a [direction and mechanism](../direction.md) for each alert.

Implement the [daily contract](../daily.md) on synthetic fixtures.
Use a separate validated daily history. Distinguish observation date,
provider issue, first seen, latest successful check, review and revision.
Keep daily values out of weekly scoring, streaks and trial projections.

Show a permanent Provisional / Intra-week banner, change digest, latest
available window, calendar-day and seven-day changes, recent sparkline,
active alerts, age, missing reasons and revision log. Report expected
release and source health separately from the time of a job. Include
daily items and expiry in both feeds without changing weekly items.
Make the browser compute current age from UTC dates. Test clock skew,
stale offline copies and accessible labels. Regenerate the script index.

Prove isolation by comparing every weekly result before and after an
extreme daily event and a correction. Test both daily slots, duplicate
runs, partial Monday, weekend, holidays, weekly release lag, incomplete
windows, revision identity, retention limit and no genuine zero without
complete coverage. Test the existing publisher against changed daily data.
Use an empty daily file on main. Test the combined Pages build separately.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
