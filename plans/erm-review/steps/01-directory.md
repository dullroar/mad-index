---
id: 01-directory
status: done
depends_on: [00-release]
touches:
  - dashboard-src/catalog.json
  - scripts/dashboard.py
  - dashboard-src/index.html.in
  - dashboards/index.html
  - tests/test_dashboard_public.py
  - docs/validation/source-research.md
  - DESIGN.md
  - docs/validation/rights/portwatch.md
lane: none
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_public && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Directory and original roster verified."
---

# Separate data use, source geography and qualification priority

Read the [source queue](../sources.md). Keep the seven named Weekly
entries. Move eia_wti, eia_brent, vix and identity_incidents to Link only
and give the reason. Retire ACLED from active public research in the
inventory. Keep historical experiments, M2 decisions and rights records.
Move imf_passage and imf_ports to Candidate, in that priority order.
Move hhs_breach to Evidence only. Leave entsoe on hold. Record the
PortWatch evidence that remains open. Update the public catalog test
for the authorized IMF transition and assert the remaining hold.
Check all references to these sources for contradictory current instructions.

Extend the exact catalog field check and the directory together. Record
publisher jurisdiction, observation footprint, license class with evidence
or explicit unknown, last review and permitted use. Include region and
license filters. Separate the countries a measure covers from the owner
of its feed. Show dependence on common upstream providers. Display the
actual four US-specific systems and explain CISA selection bias.
Never route a collector from a directory label.

Test all seven status transitions, absent ACLED catalog row, named survivors,
unknown rights, unsafe text, rejected extra fields and roster equality.
Preserve the exact output check. Verify that all selectors have labels.

For all feeds, display license and attribution per derived
row. Keep that obligation in downstream display and export contracts.
Use the original publisher where possible. A code license cannot confer
rights to the feed.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
