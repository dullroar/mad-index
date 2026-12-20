---
gist: "Read me when: you are qualifying an incremental experimental MAD domain and preserving the six-source research program."
---

# Incremental MAD experimental expansion

Archived after completion on 2026-12-19. Step front matter and the fixed source registry retain the original execution paths. For an evidence path beginning `plans/incremental/`, use the corresponding file under `plans/archive/incremental/`.

Follow [decision 0002](../../../docs/decisions/0002-incremental-expansion.md), [SPEC](../roadmap/SPEC.md) and [the goal](goal.md). The six-domain [completion plan](../../completion/plan.md) remains pending at m2-07. This plan first reviews two distinct candidate measurements, then the operator chooses one using bounded qualification evidence. Extend the plan with exact implementation worksheets after the selected source and contract are known. Verify preflight after amending the graph; do not start code before contract acceptance.

## Qualification steps

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [i01](steps/i01.md) | USGS ComCat rights and measurement review | None | Worker |
| [i02](steps/i02.md) | GFZ Kp rights and measurement review | None | Worker |
| [i03](steps/i03.md) | Bounded sample and development-history qualification; select one candidate | i01, i02 | Operator |

## Implementation steps

Decision [0003](../../../docs/decisions/0003-third-domain.md) approves GFZ Kp for the local retrospective three-domain experiment. Reuse the existing standard-library package and Store.

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [i04](steps/i04.md) | Preserve independent original golden release identity checks | i03 | Worker |
| [i05](steps/i05.md) | Register precisely the reviewed three-source roster | i03 | Worker |
| [i06](steps/i06.md) | Pin separate strict method and schema | i04, i05 | Worker |
| [i07](steps/i07.md) | Parse definitive GFZ Kp slots | i04, i05 | Worker |
| [i08](steps/i08.md) | Normalize and aggregate 56-slot weekly observations | i06, i07 | Worker |
| [i09](steps/i09.md) | Build references and score three-domain complete and partial baskets | i06, i07 | Worker |
| [i10](steps/i10.md) | Render separate series and qualified contextual scope | i08, i09 | Worker |
| [i11](steps/i11.md) | Version manifests and connect offline CLI stages | i10 | Worker |
| [i12](steps/i12.md) | Verify real development replay, completeness and original series | i11 | Operator |

Do not change original golden files or weaken independent identity checks. The registry, method and shared pipeline, scorer and render changes require full checks before merge. Preserve original method pairs and manifest handling. The operator obtains independent review before validation and shadow work.

## Test schedule

Run the assigned Bash gate. Run `python3 scripts/build_indexes.py --check`, `python3 scripts/plan_preflight.py plans/incremental --notes` and `python3 scripts/check_context.py` before starting and after graph edits. Use two jobs for disjoint source reviews. Give each step its own branch and worktree. Use the full level for sensitive shared contracts and before final acceptance. Record operator evidence outside Git with safe digests in the record. Run all focused gates on the exact reviewed change.
