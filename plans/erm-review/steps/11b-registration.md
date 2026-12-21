---
id: 11b-registration
status: done
depends_on: [11-schedule]
touches:
  - scripts/dashboard_daily.py
  - scripts/dashboard_refresh.py
  - scripts/dashboard_publish.py
  - scripts/dashboard.py
  - scripts/AGENTS.md
  - dashboard-src/index.html.in
  - dashboard-src/sources.json
  - dashboard-src/catalog.json
  - dashboards/index.html
  - dashboards/feed.xml
  - dashboards/latest.json
  - .github/workflows/dashboard-refresh.yml
  - tests/test_dashboard_adapters.py
  - tests/test_dashboard_refresh.py
  - tests/test_dashboard_exports.py
  - tests/test_dashboard_interim.py
  - tests/test_dashboard_public.py
  - docs/dashboard-operations.md
  - docs/validation/rights/erm-public.md
  - plans/erm-review/records/sources.md
  - SPEC.md
  - DESIGN.md
lane: none
test_level: full
gate: "python3 -m unittest discover -s tests -p 'test_dashboard*.py' && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact gate. Exit 0. All 65 dashboard tests passed. Offline Chromium passed at 360 and 1360 pixels. Activation remains separate."
---

# Register the approved daily route and publish only on Pages

The owner authorized the bounded requests on 2026-12-21.
Check the source record and attribution. Register one unranked daily
route. Test revisions, gaps, unchanged results and pin failures.
Retain all negative tests for unauthorized routes. Restrict the public
publisher to MAD. Replace the site checks with rejection tests.
Keep weekly proposals local. Remove hosted weekly write permissions.
Verify all three outputs. Use a prerequisite PR before activation.
