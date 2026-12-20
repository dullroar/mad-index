---
gist: "Read me when: you need to qualify the six MAD domains, validate the method, run private shadow editions or release and maintain the index."
---

# MAD Index from source expansion to release and handoff

**Waiting for the operator at [m2-07](steps/m2-07.md).** The
[basket review](records/m2-07.md) withheld approval. This plan targets
the original six sources. The later experiments and the T6/1 dashboard
do not satisfy this gate. Before resuming, review the source gaps and
check the original assumptions below against the [implementation](../../SPEC.md).

Read the [goal and loop prompt](goal.md). The [v0.3 proposal](../archive/roadmap/SPEC.md)
and [roadmap sections 5–10](../archive/roadmap/PLAN.md) define this plan's target.
The [archived prototype](../archive/prototype/plan.md) covers M0 and M1.
The step files below hold the live status. All paths in step contracts start
at the repository root.

## Approach at the M1 checkpoint

Start with the [M1 replay](../archive/prototype/records/m1-review.md),
[qualification assessment](../../docs/validation/source-qualification.md)
and [original case selection](../../docs/validation/event-catalog.md).
The two-source experiment reproduced six local editions. Four were complete.
The 1/2 partial and 0/2 as-of editions had no headline. Neither local rights
nor retrospective coverage establish permission or availability for a new run.

### Trace from input to release

1. The CLI calls `config.load_method` before dispatch. The schema has fixed
   values. The registry accepts the JSON subset of YAML and seven separate
   use decisions. Existing contract tests require four candidates. Leave
   `sources/registry.yaml`, the experimental method and the archive intact.
   Use a distinct reviewed registry and schema for the draft. A later
   operational registry needs its own approval and hash.
2. The existing store records receipts. `normalize.records` and
   `normalize.weekly` currently select two sources. Establish typed records
   before adding four parsers. Connect the parsers only after testing each
   weekly calculation. Never default an unknown ID to FIN.
3. `pipeline.validate_manifest` pins two inputs per group. `pipeline.run`
   builds two references and a history. The CLI lists two reference files.
   Extend each caller. Give new manifests a new version. Bind release identity
   to code, registry, method, evidence, pins and schema. Compare bytes under
   identical pins. For older releases use their original code and registry.
   A changed package hash can change an ID even if all values match.
4. `render.report` currently names the experiment. Give the draft its own
   labels and fixtures. The CLI currently refuses live collection even with
   permission. Keep that boundary through M3. Use separately approved
   operator acquisition for qualification and development.
5. Reuse the package, standard library and existing unittest harness.
   Use deterministic reports and a static view. Add no service or dependency
   without a concrete need and review.

## Steps

### M2 — Qualify and implement the six domains

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [m2-01](steps/m2-01.md) | Audit the two retained sources and the calendar | None | Worker |
| [m2-02](steps/m2-02.md) | Review IODA for NET-01 | m2-01 | Worker |
| [m2-03](steps/m2-03.md) | Review GDACS for HAZ-01 | m2-01 | Worker |
| [m2-04](steps/m2-04.md) | Review IMF PortWatch for LOG-01 | m2-01 | Worker |
| [m2-05](steps/m2-05.md) | Review ACLED for GEO-01 | m2-01 | Worker |
| [m2-06](steps/m2-06.md) | Authorize and record bounded qualification samples | m2-02, m2-03, m2-04, m2-05 | Operator |
| [m2-07](steps/m2-07.md) | Decide the basket and freeze the source contracts for implementation | m2-06 | Operator |
| [m2-08](steps/m2-08.md) | Register the reviewed contracts beside the prototype | m2-07 | Worker |
| [m2-08a](steps/m2-08a.md) | Verify changing code identities without losing byte comparisons | m2-08 | Worker |
| [m2-09](steps/m2-09.md) | Pin a separate six-domain method and FIN calendar | m2-08a | Worker |
| [m2-10](steps/m2-10.md) | Represent interval, event and daily data with coverage evidence | m2-09 | Worker |
| [m2-11](steps/m2-11.md) | Implement IODA country-hour coverage for NET-01 | m2-10 | Worker |
| [m2-12](steps/m2-12.md) | Implement GDACS first qualifying notices for HAZ-01 | m2-10 | Worker |
| [m2-13](steps/m2-13.md) | Implement PortWatch seasonal shortfalls for LOG-01 | m2-11, m2-12 | Worker |
| [m2-14](steps/m2-14.md) | Implement ACLED event coverage and revisions for GEO-01 | m2-11, m2-12 | Worker |
| [m2-15](steps/m2-15.md) | Select source versions and route all six weekly computations | m2-11, m2-12, m2-13, m2-14 | Worker |
| [m2-16](steps/m2-16.md) | Build six auditable reference distributions | m2-15 | Worker |
| [m2-17](steps/m2-17.md) | Score complete and partial baskets with comparable trends | m2-16 | Worker |
| [m2-18](steps/m2-18.md) | Keep reviewed event evidence separate from scores | m2-09 | Worker |
| [m2-19](steps/m2-19.md) | Render six components and the separate evidence panel | m2-17, m2-18 | Worker |
| [m2-20](steps/m2-20.md) | Validate a versioned manifest for weekly and reference inputs | m2-15 | Worker |
| [m2-21](steps/m2-21.md) | Connect offline CLI stages and replay a six-domain edition | m2-19, m2-20 | Worker |
| [m2-22](steps/m2-22.md) | Acquire authorized history and verify development replay | m2-21 | Operator |
| [m2-23](steps/m2-23.md) | Review M2 qualification and permit validation design | m2-22 | Operator |

### M3 — Challenge the method

Include the [resilience review](../../docs/validation/resilience.md) in
m3-04 and m3-05. Before m3-10, record the approved primary, recovery path,
independent evidence and remaining gaps for each domain. Test common failures
and delayed reporting in m4-04. Keep the frozen provisional experiment and
its scheduled captures separate from this research.

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [m3-01](steps/m3-01.md) | Audit vintage overlap and freeze development references | m2-23 | Worker |
| [m3-02](steps/m3-02.md) | Predeclare independent cases, controls and decision rules | m2-23 | Worker |
| [m3-03](steps/m3-03.md) | Replay a fixed window without future information | m3-01, m3-02 | Worker |
| [m3-04](steps/m3-04.md) | Measure cases, controls and missingness | m3-03 | Worker |
| [m3-05](steps/m3-05.md) | Challenge weights, normalization and source overlap | m3-03 | Worker |
| [m3-06](steps/m3-06.md) | Bind the evaluation code and protocol to a frozen manifest | m3-04, m3-05 | Worker |
| [m3-07](steps/m3-07.md) | Seal the real study before opening the holdout | m3-06 | Operator |
| [m3-08](steps/m3-08.md) | Run the registered study and retain every outcome | m3-07 | Operator |
| [m3-09](steps/m3-09.md) | Report the backtest and its limitations | m3-08 | Worker |
| [m3-10](steps/m3-10.md) | Independently review M3 and freeze the shadow candidate | m3-09 | Operator |

### M4 — Run privately and prove recovery

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [m4-01](steps/m4-01.md) | Implement bounded collection behind explicit retrieval rights | m3-10 | Worker |
| [m4-02](steps/m4-02.md) | Bind approved source requests to complete stored receipts | m4-01 | Worker |
| [m4-03](steps/m4-03.md) | Build a disabled private schedule and manual recovery path | m4-02 | Worker |
| [m4-04](steps/m4-04.md) | Prove recovery, correction and failure reporting | m4-03 | Worker |
| [m4-05](steps/m4-05.md) | Render an accessible private static dashboard | m3-10 | Worker |
| [m4-06](steps/m4-06.md) | Validate consecutive scheduled weeks and preserve failures | m4-03 | Worker |
| [m4-07](steps/m4-07.md) | Authorize and activate a private shadow deployment | m4-04, m4-05, m4-06 | Operator |
| [m4-08](steps/m4-08.md) | Observe at least eight consecutive scheduled editions | m4-07 | Operator |
| [m4-09](steps/m4-09.md) | Reconcile shadow operations and revision costs | m4-08 | Worker |
| [m4-10](steps/m4-10.md) | Review M4 operations and a clean restore | m4-09 | Operator |

### M5 — Review and publish

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [m5-01](steps/m5-01.md) | Build a fail-closed public export and release validator | m4-10 | Worker |
| [m5-02](steps/m5-02.md) | Prepare the public guide and acceptance matrix | m5-01 | Worker |
| [m5-03](steps/m5-03.md) | Obtain a second independent review of the exact candidate | m5-02 | Operator |
| [m5-04](steps/m5-04.md) | Approve a specific public release and publication policy | m5-03 | Operator |
| [m5-05](steps/m5-05.md) | Publish the approved bundle and verify the public result | m5-04 | Operator |

### M6 — Hand off operations and research

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [m6-01](steps/m6-01.md) | Prioritize research against the observed gaps | m5-05 | Worker |
| [m6-02](steps/m6-02.md) | Rehearse a reversible method change and source retirement | m6-01 | Worker |
| [m6-03](steps/m6-03.md) | Accept the handoff and close the roadmap | m6-02 | Operator |

## Source review checklist

For each source, retain the old decision. Cite dated primary documentation,
terms and locators. Identify the endpoint, provider, credentials, cadence,
lag, limits, unit, geography, schema, history, revisions and breaks. Decide
retrieval, retention, transformation, aggregate publication, examples,
redistribution and replay separately. Mark uncertain uses unresolved and
block them. Check any limits on AI access. An open endpoint grants no rights.

Specify recent and 2023–2025 sample windows, an explicit page, byte, time and
cost budget, expected evidence and a failure action. Avoid test outcomes.
Use only the authorized operator for probes or backfills. Record real UTC
receipt times and hashes externally. Distinguish an observed zero, absent
telemetry, a failed request and a late revision. Preserve immutable originals
within retention limits. Stop on changed terms or a coverage break.

## Study and release decisions

- Use complete Monday-to-Monday UTC weeks and the following Friday 18:00 UTC
  cutoff. A retry cannot move it. Later knowledge belongs in a new vintage.
- Freeze the 156-week common development window and audit each exclusion.
  Require at least 104 eligible, nonconstant observations per metric. Check
  clustered gaps. Seal cases, controls, thresholds, evaluator, weights,
  transforms and hashes before viewing holdout scores. Separate development,
  reconstructed 2026, demonstrated as-of and prospective results.
- Report the actual fraction of complete baskets across the predeclared 2026
  window. Below 80% blocks v1. Evaluate every case and control. Flag more
  than 20% of eligible scores at endpoints and absolute Spearman correlation
  at least 0.8 across at least 52 paired weeks. Investigate each flag.
  These diagnostics do not establish forecasting skill.
- M4 requires at least eight consecutive elapsed scheduled weeks. Preserve
  each missed, invalid and partial slot. Check receipts, operational success,
  revision impact and recovery separately. Rehearsals cannot fill gaps.
- Public v1 requires the six approved domains and every applicable SPEC gate.
  A reviewed experimental release must name its limits. Neither class can
  override rights, safety, reproducibility disclosures or owner consent.

| Requirement | Evidence to inspect before release |
| --- | --- |
| MAD-R01 | m2-06 through m2-09 contracts and use decisions, renewed in m4-07 and m5-04 |
| MAD-R02 | m2-21 CLI hashes, m2-22 and m3-10 clean replay, m4-10 restore |
| MAD-R03 | m2-11 through m2-17 weekly arithmetic, bounds and concurrence fixtures |
| MAD-R04 | m2-16 references, m3-01 coverage and m3-03 vintage audit trail |
| MAD-R05 | m3-07 freeze, m3-08 results, m3-09 report and m4-09 prospective results |
| MAD-R06 | m4-01 through m4-10 collection, controls and recovery, m5-01 export checks |
| MAD-R07 | m2-19 reports, m4-05 dashboard, m5-02 guide and m5-05 public verification |
| MAD-R08 | m2-18 register, m2-22 reviewed examples, m4-05 and m5-03 panel review |

## Operator stops and amendments

An operator gate checks a record, never the truth of an approval. The operator
checks original evidence. On `plan/completion`, commit the specified record,
then restart the driver. Use one unindented line for each required field.
Use an ISO date for `reviewed-on`, a role for `role` and a public-safe
identifier or digest for `evidence-ref`. Include the exact lines in the step
only after the facts hold. Add the revision, scope, decision, limits, checks,
open questions, defects, resolutions and residual risk. Record the next
milestone changes at each review. Keep secrets, logs, restricted inputs,
unapproved results and personal identifiers outside Git.

Missing evidence leaves the operator step pending. Exit 12 means wait.
For a refusal or a failed review, record the reason without success markers.
Stop the affected work. Never edit the gate to accept a refusal. If a source
fails, the owner may retain the prototype, defer or propose a separately named
experiment. For a change of scope, revise SPEC, the decision log, method,
impact analysis, tests and affected pending steps in a reviewed amendment.
Preserve released series. Recheck the graph before resuming. Never silently
drop a source or reweight the remainder.

Review the exact release candidate while the driver waits at m5-04. Use an
authorized candidate PR and its checked commit for release evidence. Record
the candidate tree and bundle digest separately from later operator records.
A changed candidate needs fresh review. Final plan acceptance and any final
handoff PR are separate from that candidate review. Workers cannot push.

## Parallelism and preflight

Use two jobs in Bash on Linux or WSL. Source reviews have distinct files.
Start IODA and GDACS before PortWatch and ACLED. The evidence register can
run beside the adapters. The manifest and scorer have separate owners.
The study has independent design and analysis branches. The dashboard and
ledger can proceed beside operations work. Dependencies order shared writers.

From a clean checkout with the plan committed and the runner beside this
repository, run the following checks before launch or after a graph change.

```bash
python3 scripts/build_indexes.py --check
python3 scripts/plan_preflight.py plans/completion --notes
python3 scripts/check_context.py
python3 -I ../ralph-looper/lib/pick_step.py ready plans/completion --max 2
```

The first batch is `m2-01` only. After approval, start the driver from
the branch containing this plan. Repeat the command after operator actions.

```bash
../ralph-looper/ralph-looper --repo "$PWD" --plan completion --agent codex --jobs 2
```

Use a dedicated worktree per step. Keep runtime files in the runner's
external work directory. For exit 11 see [blocked steps](../../docs/ralph-looper.md#when-a-step-blocks-for-a-cause-outside-the-step).
For exit 13 investigate the failed full check before proceeding.

## Test schedule

Each step is its own worksheet. Its title and acceptance criteria specify the
result. The front matter gives editable paths, dependencies, route and gate.
The change describes the caller and fixtures. These defaults apply throughout.

- Run Bash gates at the repository root. Use synthetic data, isolated temporary
  stores and no network in tests. New test modules must work with both named
  invocation and repository discovery. A missing module or required skip fails
  verification. Check counts. Keep old expectations. Only extend earlier
  setup for new arguments or routes. In m2-08a verify code-dependent
  identity fields independently. Never replace protected golden values.
- Generate new golden files only from the corresponding renderer or CLI with
  fixed synthetic inputs. Verify expected values independently. Keep runtime
  reports external. Run `python3 scripts/build_indexes.py` for index changes.
- Gate and full-suite durations for new work are unmeasured. Measure alone and
  with two jobs before changing timeouts. No shared live resources are needed
  by workers. Operator wait time is outside gate time.
- The runner repeats each focused gate. [Test levels](../../test-levels.toml)
  declares only full. It escalates shared fixtures, controls, workflows and
  the secret guard automatically. No step edits those controls. Explicit full
  checks cover m2-08, m2-08a, m2-09, m2-10, m2-15, m2-16, m2-17, m2-19,
  m2-20, m2-21, m3-06, m4-01, m4-02, m4-03, m4-06 and m5-01 for shared contracts, goldens, validation,
  operations and release boundaries. Run full again at final acceptance.
- Verify hosted checks on the exact PR head before merge. Record skipped
  checks with reason and residual risk. Follow [repository rules](../../AGENTS.md)
  and the [runner guide](../../docs/ralph-looper.md).
