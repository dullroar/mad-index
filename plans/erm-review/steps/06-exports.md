---
id: 06-exports
status: done
depends_on: [05-reference]
touches:
  - scripts/dashboard.py
  - scripts/dashboard_publish.py
  - dashboard-src/index.html.in
  - dashboards/index.html
  - dashboards/latest.json
  - dashboards/feed.xml
  - .github/workflows/dashboard-pages.yml
  - tests/test_dashboard_public.py
  - tests/test_dashboard_exports.py
  - docs/dashboard-operations.md
  - SPEC.md
  - DESIGN.md
lane: none
test_level: full
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_public test_dashboard_exports && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Three-file build and fake publisher passed."
---

# Publish one consistent brief in three formats

Include [meaning and direction](../direction.md) in each output.
Preserve license labels on every derived row.

Create the brief once from the latest actual edition. Generate HTML,
versioned latest.json and Atom feed.xml from the same validated data.
Include edition type, week and cutoff if applicable, source dates, gaps,
method, High and Watch lists, bounds and revision identity. Use stable
entry IDs, absolute links, explicit UTC timestamps from reviewed inputs
and deterministic ordering. Mark first crossings, corrections and missing
prior comparisons distinctly. Do not create a new alarm on each rebuild.

Add one-click CSV, JSON and Markdown for the selected week, plus a
one-page print view. Protect spreadsheet cells and escape text in each
format. Keep the self-contained page and existing content security policy.
Use canonical Pages links for feeds in the HTML-only website mirror.

Require exactly three verified output paths in the snapshot test, builder,
publisher and Pages staging. Preserve the exact website allowlist. Keep
all old public test cases. Test missing, stale, extra, symlinked and
oversized files, partial proposals, repeated and interrupted submissions,
valid XML and byte stability. Check the size limit against forecast
growth before activation. Retain the publisher's STOP and rebuild checks.
Document how to update the external publisher after a reviewed release.

Give the reviewer a short checklist. Check common causes, proximity to
thresholds, persistence, affected regions, official confirmation and the
message for leadership. Include a review owner role and a decision time
in the exported template. Keep internal conclusions off the public page.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
