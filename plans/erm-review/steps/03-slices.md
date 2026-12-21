---
id: 03-slices
status: done
depends_on: [02-weekly]
touches:
  - scripts/dashboard_monitor.py
  - scripts/dashboard_slices.py
  - scripts/AGENTS.md
  - scripts/dashboard.py
  - dashboard-src/index.html.in
  - dashboard-src/monitor.json
  - dashboard-src/slices.json
  - dashboards/index.html
  - tests/test_dashboard_monitor.py
  - tests/test_dashboard_public.py
  - tests/test_dashboard_slices.py
  - docs/dashboard-operations.md
  - DESIGN.md
  - SPEC.md
lane: none
gate: "PYTHONPATH=tests python3 -m unittest -v test_dashboard_monitor test_dashboard_public test_dashboard_slices && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Synthetic context only. No new approved breakdowns."
---

# Derive context from eligible fields in existing snapshots

Apply the [direction rules](../direction.md) to each new context series.

Use a separate validated context file keyed by Monday, series and
snapshot identity. Accept an empty approved set. Preserve the existing
monitor replay and trial contracts. Test synthetic source adapters end
to end through the builder. Reuse the existing parsers and conventions
where possible. Keep private experiment return types unchanged.

- RSV gets its own unranked Health display. Use the CDC week mapping,
  exclusions and reporting rule. Show coverage and change in admissions
  per 100,000 between eligible adjacent weeks only. Withhold the level
  and rank. A missing RSV field cannot suppress inpatient occupancy.
- Use the same expected sessions for OFR's five contributions and three
  regional groupings. Keep the two decompositions separate. Verify units,
  rounding and reconciliation to the published total. Exclude vendor inputs.
- Count distinct KEV additions. Show Known over total, Unknown separately,
  no share for zero additions and the top two vendors with alphabetical
  tie breaks. Flag bulk dates by a documented rule. Exclude record IDs.
- Use seven complete days for each daily GPR split. Keep threat and act
  series separate and preserve author credit. No inference about actual events.

Check duplicate records, mismatched vintages, sparse weeks, coverage at
79.99 and 80, missing components, changed fields, attribution, hostile
text and raw record leakage. Block a mismatched slice. Withhold real
data unless its exact use passes review. List withheld slices and reasons.
Rebuild the script index. Do not infer that all requested fields have
usable history from the presence of a column.

Include authorized breakdowns for FEMA incident and declaration type
and region, rail by carrier and East versus West, diesel by PADD and
Cyber by product or a versioned device classification. Preserve unknown
categories. Never sum overlapping regional declarations. A carrier gap
can leave a regional comparison unavailable. Keep the national vote intact.
If a breakdown needs another endpoint, move it to source qualification.

Use the [shared acceptance rules](../plan.md#verification). Preserve
existing tests. Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
