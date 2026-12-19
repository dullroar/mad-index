---
gist: "Read me when: you are qualifying an incremental experimental MAD domain and preserving the six-source research program."
---

# Incremental MAD experimental expansion

Follow [decision 0002](../../docs/decisions/0002-incremental-expansion.md), [SPEC](../../SPEC.md) and [the goal](goal.md). The six-domain [completion plan](../completion/plan.md) remains pending at m2-07. This plan first reviews two distinct candidate measurements, then the operator chooses one using bounded qualification evidence. Extend the plan with exact implementation worksheets after the selected source and contract are known. Verify preflight after amending the graph; do not start code before contract acceptance.

## Qualification steps

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [i01](steps/i01.md) | USGS ComCat rights and measurement review | None | Worker |
| [i02](steps/i02.md) | GFZ Kp rights and measurement review | None | Worker |
| [i03](steps/i03.md) | Bounded sample and development-history qualification; select one candidate | i01, i02 | Operator |

## Implementation extension

After i03, add focused steps for release identity verification (see [m2-08a](../completion/steps/m2-08a.md)), registry and method, source adapter, typed records and weekly computation, distribution and scoring, versioned manifest and offline CLI, rendering with explicit scope, and local development replay and review. Order conflicts in shared files. Do not change original goldens or weaken their independent identity checks. The registry and method and shared pipeline, scorer and render changes require full checks before merge. Preserve original method pairs and manifest handling. Use standard library, existing store and fixtures. The operator records a final independent review before validation and shadow work.

## Test schedule

Run the assigned Bash gate. Run `python3 scripts/build_indexes.py --check`, `python3 scripts/plan_preflight.py plans/incremental --notes` and `python3 scripts/check_context.py` before starting and after graph edits. Use two jobs for disjoint source reviews. Give each step its own branch and worktree. Use the full level for sensitive shared contracts and before final acceptance. Record operator evidence outside Git with safe digests in the record. Run all focused gates on the exact reviewed change.
