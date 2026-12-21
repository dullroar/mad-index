---
id: 08-qualification
status: pending
depends_on: [07b-review]
touches:
  - docs/validation/rights/erm-public.md
  - docs/validation/source-research.md
  - plans/erm-review/records/sources.md
lane: none
agent: operator
gate: "test -s docs/validation/rights/erm-public.md && grep -Fxq 'review: complete' plans/erm-review/records/sources.md && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Decide which sources can supply each public product

Follow the [source queue](../sources.md). Record a separate disposition
for each Phase 2 route. Reference the Phase 1 decisions. Include evidence URL, date,
dataset version, required credit and conditions, upstream exceptions,
region, permitted activities, endpoints, scope, retention, revision and
replay limits, cadence and the responsible review role. Identify the
route that can produce each of the seven Interim inputs. Separate approved
historical use, automated acquisition and publication. Use withheld as
the default. A recorded refusal is a valid review result.

Require exact authorization before each bounded probe. Never assume the
USGS count proposal covers PAGER or the optional API requests. Preserve
the budget, no retries and contributor checks. Do not contact providers,
register keys, accept terms or use private archives without authority.
Record only public decisions. Keep receipts outside Git. List every
withheld item and its next evidence. Mark review complete only when all
named items have a disposition. No live source follows from a test.

Review the two PortWatch candidates in order. Document the terms check
and telemetry gap. Prepare the IODA rights inquiry and Bank of Japan
launch notice for the operator. Send nothing without explicit permission.
No credential, personal detail or private reply belongs in this record.

Record the gate, date and result before marking done.

## Resume notes

No work has started.
