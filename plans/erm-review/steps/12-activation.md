---
id: 12-activation
status: pending
depends_on: [11-schedule]
touches:
  - plans/erm-review/records/activation.md
  - docs/dashboard-operations.md
lane: none
agent: operator
gate: "grep -Fxq 'activation: verified' plans/erm-review/records/activation.md && python3 scripts/dashboard.py --check && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Verify automatic daily publication, reviewed weekly changes and rollback

Only proceed with authority for live activity. Verify a read-only
rehearsal, operator review of source permissions and attribution, a real
permitted daily signal, automatic deployment and a reviewed weekly PR.
Use the first legitimate weekly change. Never fabricate one to pass. Check actual head,
checkout, required jobs, final merged outputs, canonical feeds and mirror.
Record collection and publication delay separately. Check an unchanged
repeat. Simulate a missed schedule and a revoked source. Verify rollback
and job ownership before marking activation verified.

Use a reviewed copy of the public publisher. Keep the private collection
runtime and seal intact. Verify STOP and an offline synthetic trial append
against the new public files. Never use a fake trial row on a live branch.
Do not mark pending releases or absent evidence as passes. Record only
public references, supported features, withheld sources and unresolved
risks. Keep runtime details and logs outside Git.

Record the gate, date and result before marking done.

## Resume notes

2026-12-21 · The owner approved inclusion of the disabled workflows in
the code PR. Activation remains pending. [All new hosted routes are
withheld](../records/sources.md). There is no authorized live signal,
data ref, automatic deployment rehearsal, real weekly change, external
mirror check or operator rollback evidence. Keep local jobs intact.
Use the [operator procedure](../../../docs/dashboard-operations.md#hosted-rehearsal-and-recovery)
after separate approval. Offline tests do not satisfy this gate.
