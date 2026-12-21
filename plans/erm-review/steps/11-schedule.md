---
id: 11-schedule
status: done
depends_on: [10-adapters]
touches:
  - .github/workflows/dashboard-refresh.yml
  - scripts/dashboard_refresh.py
  - scripts/dashboard_publish.py
  - scripts/AGENTS.md
  - dashboards/index.html
  - dashboards/latest.json
  - dashboards/feed.xml
  - tests/test_dashboard_refresh.py
  - tests/test_dashboard_public.py
  - tests/test_dashboard_exports.py
  - docs/dashboard-operations.md
  - .github/workflows/dashboard-pages.yml
  - SPEC.md
lane: none
test_level: full
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_refresh test_dashboard_public test_dashboard_exports && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Offline publication and isolation passed. Hosted refresh disabled by default."
---

# Publish checked daily aggregates and route weekly changes to review

Implement the [two paths](../daily.md) from the trusted default branch.
Keep activation off until approved. Restrict the collector to read-only
access. Isolate the validated data writer, weekly PR job and Pages deploy.
Use the same verified Pages build on daily changes and weekly merges.
Promote only the single allowed daily payload automatically. Retain
human review for all weekly inputs and changes to monitor.json. No
daily PR, website write, trial access or weekly auto-merge is permitted.
Do not change the pinned private runner. Regenerate the script index.

Use fake GitHub and provider clients. Check changed and unchanged data,
required license labels on every row, revoked terms, corrupted data ref,
stale base, concurrent runs, failed deploy and retry, branch tampering,
oversize input, permissions, stopped jobs, activation off, delayed
schedule, manual dispatch on a different branch and missing revisions.
Verify that provider text, private paths, raw bytes and tokens cannot
reach outputs, logs, caches or artifacts. Test the Pages artifact and
the HTML mirror separately. Ensure a weekly merge cannot erase a newer
daily view and a daily run cannot change a weekly cell. Preserve local
publisher STOP and reproduction checks. Run the full gate before merge.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
