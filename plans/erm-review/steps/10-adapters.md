---
id: 10-adapters
status: done
depends_on: [09-pulse]
touches:
  - scripts/dashboard_daily.py
  - scripts/dashboard_monitor.py
  - scripts/dashboard.py
  - scripts/AGENTS.md
  - dashboard-src/catalog.json
  - dashboard-src/index.html.in
  - dashboards/index.html
  - dashboards/latest.json
  - dashboards/feed.xml
  - tests/test_dashboard_adapters.py
  - tests/test_dashboard_daily.py
  - tests/test_dashboard_monitor.py
  - tests/test_dashboard_public.py
  - DESIGN.md
  - SPEC.md
  - docs/dashboard-operations.md
lane: none
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_adapters test_dashboard_daily test_dashboard_monitor test_dashboard_public && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Synthetic contracts tested. No approved hosted routes."
---

# Qualify daily signals independently of the weekly score

Test [direction](../direction.md), interpretation and counterexamples
for each adapter before activation.

Use the decisions in step 08. Reuse the current Health, tracker and
Shipping calculations and terms checks. Add an in-memory path that never
invokes the archive writer. Keep the approved local replay path. Fail
closed before fetching content on a terms change. Separate data errors
from permission failures. Bound sizes, redirects, time, hosts and requests.

Prioritize a complete KEV catalog and the Treasury series, then USGS
ComCat, PAGER and ECB CISS. Build distinct synthetic tests for each as
specified in the [queue](../sources.md). Add SEC Item 1.05, NOAA space
weather and EPSS only through their reviewed contracts. Require proof of
coverage for counts and an eligible history for ranks. A supported
context-only alert can have no percentile. Keep withheld routes off.

Prove that an unapproved source makes zero requests. Test license changes,
schema drift, late data, truncation, missing telemetry, true zero, unit
changes, revisions, disallowed destinations, lost history and a mixed
success run. No raw field or free-form response can leave the collector.
Document the enabled and withheld set and all credit lines.

Preserve the reviewed archive path for local replay. Require each derived
row to retain license and credit. A non-commercial source is eligible
after review on the same terms as any other permitted route. Keep its
license visible in all views. Reject missing attribution or scope.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
