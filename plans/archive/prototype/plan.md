---
gist: "Read me when: you need to qualify MAD sources or build and review the two-domain offline prototype."
---

# MAD Index through the M1 review

Archived after completion on 2026-12-19. The step front matter preserves the original execution paths and focused gates. Relative documentation links were updated for the archive. The exploration and review records document the repeated local editions under the relocated registry identity.

[Specification v0.1](../../../SPEC.md) governs measurement. The
[original plan v0.1](../../../PLAN.md) preserves the detailed contracts, CLI
examples, test cases, effort estimates and longer roadmap. Both are dated
2026-12-17. This folder is the execution plan. See the [goal](goal.md).

The owner authorized a public repository for the proposal and plan after
the documents were written. That resolves the repository-creation question
in PLAN §1. M0.01 verifies the boundary. No data access, publication,
deployment or recurring job follows from that decision.

## Approach

Qualify the inputs before building adapters. Keep permitted retrievals
immutable. Separate collection from normalization, weekly aggregation,
scoring and rendering. Make a complete result reproducible from a manifest.
Make an incomplete result explain which evidence failed. Test whether the
measure is useful even when results contradict the original hypothesis.

## Steps

The first two parts of each ID map to the original work item. For example,
`m1-03` implements M1.03. M0.06 has one review per source. The extra
`m0-review` enforces PLAN §3.4. The linked steps hold the live status.

### M0 — Qualify the sources

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [m0-01](steps/m0-01.md) | Confirm the repository and release boundary | None | Worker |
| [m0-02](steps/m0-02.md) | Freeze the two-domain experiment | m0-01 | Worker |
| [m0-03](steps/m0-03.md) | Establish the Python and CI conventions | m0-02 | Worker |
| [m0-04](steps/m0-04.md) | Separate raw evidence from releasable files | m0-03 | Worker |
| [m0-05](steps/m0-05.md) | Validate a candidate-only source registry | m0-04 | Worker |
| [m0-06-kev](steps/m0-06-kev.md) | Review CISA KEV access and history | m0-05 | Worker |
| [m0-06-ofr](steps/m0-06-ofr.md) | Review OFR FSI access and history | m0-05 | Worker |
| [m0-06-ioda](steps/m0-06-ioda.md) | Review IODA access and history | m0-05 | Worker |
| [m0-06-gdacs](steps/m0-06-gdacs.md) | Review GDACS access and history | m0-05 | Worker |
| [m0-06-portwatch](steps/m0-06-portwatch.md) | Review IMF PortWatch access and history | m0-05 | Worker |
| [m0-06-acled](steps/m0-06-acled.md) | Review ACLED access and history | m0-05 | Worker |
| [m0-07](steps/m0-07.md) | Authorize and document bounded source probes | m0-06-kev, m0-06-ofr, m0-06-ioda, m0-06-gdacs, m0-06-portwatch, m0-06-acled | Operator |
| [m0-08](steps/m0-08.md) | Write and test the viable source contracts | m0-07 | Worker |
| [m0-09](steps/m0-09.md) | Predeclare independent cases and controls | m0-02 | Worker |
| [m0-10](steps/m0-10.md) | Assess qualification and document gaps | m0-08, m0-09 | Worker |
| [m0-review](steps/m0-review.md) | Accept the M0 evidence before implementation | m0-10 | Operator |

### M1 — Prove offline replay

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [m1-01](steps/m1-01.md) | Validate versioned method configuration | m0-review | Worker |
| [m1-02](steps/m1-02.md) | Preserve retrieval history and immutable snapshots | m1-01 | Worker |
| [m1-03](steps/m1-03.md) | Read current and archived CISA KEV catalogs | m1-02 | Worker |
| [m1-04](steps/m1-04.md) | Read the OFR global series and calendar | m1-02 | Worker |
| [m1-05](steps/m1-05.md) | Normalize observations with cutoff provenance | m1-03, m1-04 | Worker |
| [m1-06](steps/m1-06.md) | Aggregate CYB-01 and FIN-01 by completed week | m1-05 | Worker |
| [m1-07](steps/m1-07.md) | Build a frozen reference and exact midranks | m1-06 | Worker |
| [m1-08](steps/m1-08.md) | Calculate the experimental composite and bounds | m1-07 | Worker |
| [m1-09](steps/m1-09.md) | Render reproducible experimental reports | m1-08 | Worker |
| [m1-10](steps/m1-10.md) | Connect the bounded CLI and offline replay | m1-09 | Worker |
| [m1-11](steps/m1-11.md) | Verify the offline pipeline in CI | m1-10 | Worker |
| [m1-12](steps/m1-12.md) | Record a permitted exploratory edition | m1-11 | Operator |
| [m1-13](steps/m1-13.md) | Obtain independent replay and M1 review | m1-12 | Operator |

## Evidence and decisions

- For each M0.06 review, use SPEC §3.1 and PLAN §§3.2–3.3. Cite primary
  documentation and dated terms. Check endpoint, credentials, cadence,
  limits, geography, observation unit, history, revisions and breaks.
  Decide separately on retrieval, local retention, transformation, aggregate
  publication, examples, redistribution and replay. Block each uncertain use.
  Distinguish registry states from a blocked task or use.
- Operator steps require human action. Follow the step instructions on
  `plan/prototype`. Use one unindented line per field matched by the gate
  and ISO dates. Add the rationale, role, sources and limits. A matching
  line records the decision. The operator must check the underlying evidence.
  Keep all restricted evidence outside Git. A missing decision leaves the
  step pending. Exit 12 means the driver is waiting for an operator.
- At each review, record tests, unresolved questions, limitations, decisions
  and scope changes. If the evidence requires a method change, stop for a
  separate reviewed amendment to SPEC and the decision log. Preserve the
  original series. Never change a gate to obtain a passing result.

## Parallelism and preflight

Use a dedicated worktree and branch per step. M0.09 can overlap the
foundation work after M0.02. The six documentation reviews write separate
files. The two M1 adapters can run together after the store is stable.
Shared registry, index, packaging and workflow changes have ordered owners.
The default is two jobs. Run the following from the root before launch and
after any change to the graph or gates.

```bash
python3 scripts/plan_preflight.py plans/prototype
```

## Test schedule

Use Bash with Python 3 and Git, including under WSL. Each step lists its
editable paths and focused gate. The Python gates name individual unittest
modules. Keep test state isolated and use no live services in automated tests.

| Level | When and how |
| --- | --- |
| Focused | Run the step's `gate` and check its stated outcomes. Verify actual test counts and failures. |
| Owed | Run `full` before merging changes to shared fixtures, workflows or controls under [test-levels.toml](../../../test-levels.toml). |
| Acceptance | Run the same full level at the final plan head. Require hosted CI on the reviewed change. |

Explicit full checks cover M0.03 and M1.11 (test environment and CI),
M0.08, M1.01–05 and M1.10 (shared fixtures or CLI integration), and
M1.09 (golden output). No separate regression level is declared.
See [repository verification](../../../AGENTS.md) and the [runner guide](../../../docs/ralph-looper.md).

## Stop after M1

Record follow-up proposals in the review. Convert later milestones into
new steps only after evidence and decisions are available.

| Original plan | Next decision |
| --- | --- |
| M2 · §5 | Qualify IODA, GDACS, PortWatch and ACLED. Review six-domain feasibility, the evidence register and any versioned scope change. |
| M3 · §6 | Freeze methods, cases and controls before holdout analysis. Separate 2026 retrospective and as-of results. Report sensitivity, misses and negative evidence. |
| M4 · §7 | Obtain deployment approval. Test recovery and observe at least eight consecutive scheduled shadow editions, including failures. |
| M5 · §8 | Review MAD-R01–R08, rights, security and independent findings before any authorized experimental or v1 release. |
| M6 · §9 | Evaluate new evidence on dependencies, resilience and AI effects individually. Keep series comparable and label breaks. |

PLAN §10 applies throughout. A missed gate blocks advancement. A calendar
estimate never substitutes for evidence.
