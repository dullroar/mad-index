---
gist: "Read me when: validating the accepted six-domain candidate and operating its private prospective shadow captures."
---

# Validation and shadow plan

Follow [the original validation criteria](../archive/roadmap/SPEC.md#9-backtesting-and-validation), [decision 0006](../../docs/decisions/0006-validation-shadow.md), the [protocol](protocol.json), and the accepted [six-domain decision](../../docs/decisions/0005-expanded-basket.md). Freeze protocol and evaluator before 2026 metric values are examined. Separate latest-revised, qualified historical as-of and prospective evidence. All runtime data and reports stay outside Git.

| Step | Result | Depends |
| --- | --- | --- |
| [v01](steps/v01.md) | Preregister | none |
| [v02](steps/v02.md) | Bounded period parsers | v01 |
| [v03](steps/v03.md) | Frozen retrospective evaluator | v01, v02 |
| [v04](steps/v04.md) | Private capture program | v01, v02, v03 |
| [v05](steps/v05.md) | Seal evaluator and baseline | v01, v02, v03 |
| [v06](steps/v06.md) | Holdout and eight-week reconstruction | v05 |
| [v07](steps/v07.md) | Install finite schedule | v04 |
| [v08](steps/v08.md) | Actual elapsed shadow evidence | v07 |

Use disjoint worker worktrees for parallel steps. Run focused gates, full tests for shared code, preflight and context checks; final head full verification. Record failed sources and incomplete slots. A valid local experiment may remain incomplete for public v1.

The evaluator and capture source-code work was developed in disjoint branches. The generated scripts index is a shared file and orders their acceptance: merge v03, then v04, and regenerate the combined index. Each isolated full check includes its generated index.
