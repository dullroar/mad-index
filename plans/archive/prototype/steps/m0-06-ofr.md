---
id: m0-06-ofr
status: done
depends_on: [m0-05]
touches:
  - docs/validation/rights/ofr.md
lane: none
gate: "grep -Eq '^metric: FIN-01$' docs/validation/rights/ofr.md && grep -Eq '^reviewed-on: [0-9]{4}-[0-9]{2}-[0-9]{2}$' docs/validation/rights/ofr.md && grep -Eq '^probe: (permitted|blocked|unresolved)$' docs/validation/rights/ofr.md && grep -Eq '^evidence: .+$' docs/validation/rights/ofr.md"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-19: focused gate above passed in Git Bash; publisher review in docs/validation/rights/ofr.md. Probe blocked pending operator authorization; local-use assessment is conditional on file and rights checks."
---

# Review OFR FSI access and history

Read [the plan](../plan.md), [PLAN §3](../../roadmap/PLAN.md) and the applicable [specification](../../roadmap/SPEC.md) requirements.

Use the results from [m0-05](m0-05.md).

## Change

Start with `docs/validation/rights/ofr.md`.
Identify the official full global series download, units, trading calendar, two-business-day lag, revisions and breaks. Do not assume the STFM API serves FSI. Apply the full rights checklist in the plan and PLAN §§3.2–3.3. Use publisher documentation only. Do not probe the feed, accept terms or sign in.

## Done when

Record the gate fields, dated primary locators, separate use decisions and open issues. Explain the go/no-go test for FIN-01. A documented restriction is a valid finding. Unclear rights block that use.

## Record

Keep the gate and file boundaries intact. On success, set `status: done` and record the command, date and result in `evidence`. Commit progress and resume notes if interrupted. Block on external decisions.

## Resume notes

(none)
