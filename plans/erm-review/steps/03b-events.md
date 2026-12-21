---
id: 03b-events
status: done
depends_on: [03-slices]
touches:
  - docs/validation/erm-events.md
  - docs/README.md
  - plans/erm-review/records/events.md
lane: none
gate: "grep -Fxq 'selection: frozen' plans/erm-review/records/events.md && test -s docs/validation/erm-events.md && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. 15 cases frozen before evaluation."
---

# Freeze an independent set of event comparisons

Before examining the corresponding reference scores, freeze 15–25
dated cases from 2023–25 with public primary sources, selection reasons,
expected direction, affected areas, matched comparison weeks, lead and
lag windows and missing-data rules. Include financial, logistics, cyber,
hazard, policy and cross-border shocks. Document any previous exposure
to results. Preserve the original [event catalog](../../../docs/validation/event-catalog.md).
Do not reopen the 2026 holdout. Record a digest and case count. Keep
case selection and later evaluation in separate revisions.

Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
