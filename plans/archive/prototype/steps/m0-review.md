---
id: m0-review
status: done
depends_on: [m0-10]
touches:
  - plans/prototype/records/m0-review.md
lane: none
agent: operator
gate: "grep -Eq '^CISA KEV: eligible$' docs/validation/source-qualification.md && grep -Eq '^OFR FSI: eligible$' docs/validation/source-qualification.md && grep -Eq '^recommendation: proceed$' docs/validation/source-qualification.md && grep -Eq '^approved-on: [0-9]{4}-[0-9]{2}-[0-9]{2}$' plans/prototype/records/m0-review.md && grep -Eq '^scope: MAD-experimental-2$' plans/prototype/records/m0-review.md && grep -Eq '^local-replay: approved$' plans/prototype/records/m0-review.md"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-19: delegated operator accepted local retrospective method, rights and calendar; rechecked retained hashes, registry permissions, M0 results; focused gate passed. See plans/prototype/records/m0-review.md."
---

# Accept the M0 evidence before implementation

Read [the plan](../plan.md), [PLAN §3](../../roadmap/PLAN.md) and the applicable [specification](../../roadmap/SPEC.md) requirements.

Use the results from [m0-10](m0-10.md).

## Change

Write the public-safe decision record in `plans/prototype/records/m0-review.md`.
Operator only. Independently check the repository boundary, approved contract changes, source rights, sample evidence, historical or retrospective modes and storage plan against PLAN §3.4. Resolve any conflicting terms or scope decisions before proceeding.

## Done when

Commit a dated decision with the gate fields, role, rationale, evidence references and remaining limits. Approval is scoped to the experiment. No deployment, unrestricted data handling or public edition.

## Record

Commit the record on the plan branch and restart the driver. Leave the step pending until the gate can verify the action. Never include credentials, private paths or restricted evidence.

## Resume notes

(none)
