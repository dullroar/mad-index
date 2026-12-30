---
gist: "Read me when: you resume a Ralph plan or check whether an operator step can proceed."
---

# Open operator decisions

Check the [plan index](../plans/AGENTS.md) and the current step files
first. Use the linked steps for current status. The driver can exit
with code 12 while it waits. A pending step alone does not mean a worker
failed. Never replace the operator record with a test result.

| Step | What must happen before acceptance |
| --- | --- |
| [completion m2-07](../plans/completion/steps/m2-07.md) | Resolve the [original source gaps](../plans/completion/records/m2-07.md). The narrower experimental proxies and T6/1 do not qualify this basket. Review downstream assumptions before restarting M2. |
| [validation-shadow v08](../plans/validation-shadow/steps/v08.md) | Review every elapsed private slot against the [frozen protocol](../plans/validation-shadow/protocol.json). Preserve misses, failures and receipt times. |
| [provisional-domains p04](../plans/provisional-domains/steps/p04.md) | Evaluate the [companion captures](../plans/provisional-domains/records/p03.md) separately. The completed vintage audit in p05 cannot replace them. |
| [erm-review 12-activation](../plans/erm-review/steps/12-activation.md) | Check the [activation record](../plans/erm-review/records/activation.md) for operator evidence of deployment, weekly review and rollback. A scheduled run alone cannot prove activation. |

Both private schedules have eight Friday cutoffs at 18:00 UTC from
January 1 through February 19, 2027. The [T6/1 trial](../DESIGN.md#what-the-prospective-test-can-tell-us)
starts later. Do not count retrospective weeks or elapsed calendar dates
as successful captures. Preserve the pinned runtimes and external evidence.
See [shadow operations](../docs/validation/shadow-operation.md).

The [archived roadmap](../plans/archive/roadmap/PLAN.md) explains the old
milestones. Its checkboxes do not control the driver. For a new plan use
[the template](../plans/for-each-plan/plan.md) and [runner guide](../docs/ralph-looper.md).
