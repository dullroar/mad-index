---
id: 00-release
status: pending
depends_on: []
touches:
  - plans/erm-review/records/release.md
lane: none
agent: operator
gate: "grep -Fxq 'decision: proceed' plans/erm-review/records/release.md && grep -Eq '^approved-on: [0-9]{4}-[0-9]{2}-[0-9]{2}$' plans/erm-review/records/release.md"
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Record the owner decision on the combined plan

The owner asked for a combined plan and a hold on implementation.
Keep this step pending until the owner lifts the hold after review.
Record the date, reviewed plan revision, scope and any amendments.
Require an explicit decision line and approval date. A reviewer's
recommendation, a source decision or a passing check cannot lift the hold.
Record source approvals separately. No live actions follow from this step.

## Resume notes

No work has started.
