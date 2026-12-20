# MAD Index — implementation plan

**Plan v0.3** · 2026-12-19 · Companion to `SPEC.md` v0.3

> **Archived roadmap.** The work moved to [individual plans](../../AGENTS.md).
> The checkboxes and instructions below describe the original proposal.
> The [basket review](../../completion/records/m2-07.md) still withholds
> approval. See the [current specification](../../../SPEC.md) for what shipped.

## 1. Objective and execution approach

Create a credible, reproducible, evidence-based weekly Mutually Assured Disruption Index. Begin with narrowly scoped deterministic collection and scoring; expand only after the source data and method prove usable. Preserve the distinction between evidence of current stress, forecasts of catastrophic risk, and plausible AI-amplified disruption. Do not promise a public alerting service or a validated predictive model.

This is a rolling plan. Milestones M0 and M1 are concrete enough to hand to a coding agent. M2 and M3 outline the work and acceptance gates but are refined after source discovery. M4 onward specify desired outcomes, not prematurely detailed implementation tasks. Durations are planning estimates, not commitments. A missed gate blocks the next release state, not necessarily independent research or development. The authoritative measurement requirements are in `SPEC.md`; this plan does not override them. No repository creation, deployment, public release or recurring background job has yet been authorized by these documents.

### Guiding principles

- **Programs still work.** Use deterministic code for data acquisition, validation, aggregation, score calculation, rendering, testing and scheduling. An optional LLM can help write or review code, analyze out-of-spec exceptions or draft narrative based on validated results; it cannot decide the index, modify it at runtime or control deployment.
- **Prove the feed before building the adapter.** Documentation is not proof that the live data, historically valid timestamps, coverage and rights satisfy the proposed metric.
- **Design for replay from day one.** Historical-vintage correctness, immutable evidence and data versioning cannot be retrofitted cheaply.
- **Prefer a visibly incomplete result to unsupported completeness.** A missing feed must not turn an omitted component into an apparently low-risk week.
- **Use primary evidence.** Publication counts, model-derived proxies and curated case records have different meanings. Quantitative does not automatically mean unbiased or representative.
- **Build a vertical slice first.** No grand dashboard, framework or cloud deployment before a reproducible result exists.
- **Be skeptical of the motivating thesis.** Tests must be capable of showing that the proposed index misses important risks, is redundant with existing indices, or is less informative than expected. Report that outcome, not just confirming evidence.

## 2. Milestone map

| Milestone | Output | Exit gate | Indicative effort |
|---|---|---|---|
| M0 — Qualification and repository foundation | Source contracts, evidence, initial decisions and frozen experiment scope | Feasible first two feeds, authorized access, reproducibility design agreed | 1–2 days; potentially longer if rights/coverage unclear |
| M1 — Two-domain vertical slice | Offline-replayable experimental weekly report using CISA KEV and OFR FSI | Verified snapshots → validated observations → score → report, with tests | A focused weekend or several short sessions |
| M2 — Expand basket | Remaining target feeds, data-quality dashboards and separate evidence register | All six target domains qualified or transparently re-scoped/versioned | Several days to a few weeks, depending on feeds |
| M3 — Historical baseline and validation | Frozen reference, 2026 retrospective/as-of backtests and sensitivity report | Methodology and coverage gates, negative results documented | 1–2 weeks of focused work after data access |
| M4 — Automation and shadow reporting | Scheduled data collection and repeatable weekly editions | Recovery exercise and at least eight weekly scheduled editions observed | Several engineering days; at least eight calendar weeks of prospective operation |
| M5 — Public experimental release / reviewed v1 | Auditable published series, documentation, reviewer findings | Scope, license, quality, reproducibility, coverage and release approval | Depends on M0–M4 and review |
| M6 — Research and iterative expansion | Better measures of AI amplification/mitigation, dependencies and resilience | Incremental empirically supported additions only | Ongoing; explicitly scoped work |

The earlier estimate of a 2–4 week engineering build is plausible for a useful prototype and initial historical analysis, not for completion of an eight-week prospective validation window. A credible public release may take materially longer if access, rights or historical vintages are not available. Do not use calendar pressure to waive methodology gates.

## 3. M0 — Qualify sources and establish project foundation

### 3.1 Decisions and scope

- [ ] M0.01 Confirm repository location/name (proposed: `dullroar/mad-index`), ownership, privacy, code license, preferred initial working branch and potential public release intent. Do not create a public repository or publish data without explicit authorization. Until then a local private workspace or approved private repository is sufficient.
- [ ] M0.02 Review `SPEC.md`; resolve open questions required for a two-domain prototype. Record decisions in `docs/decisions/0001-prototype-scope.md`: scope, clock convention, cutoff, baseline, percentile method, completeness rule, and exact labels. Keep six-domain target in view but name initial result `MAD-experimental-2`, never “the” production MAD score.
- [ ] M0.03 Establish basic repo conventions and CI aligned with other deterministic projects. Use a small Python project, pinned/locked supported interpreter and dependencies, deterministic unit tests, secret scanning, lint/format/type checks as appropriate, and logs safe to share. Work on a feature branch, use a pull request or equivalent reviewed change; avoid a sprawling architecture prematurely. Make source contracts writable only through reviewed changes, not runtime agents.
- [ ] M0.04 Establish separate storage for permitted immutable snapshots, metadata, generated public artifacts and any rights-restricted inputs; do not commit large raw dumps or credential-bearing config. Record which artifacts may be retained/published and who can replay them. Decide whether a local SQLite store and content-addressed file directory are sufficient; use them for the prototype unless requirements dictate otherwise.

Proposed initial layout (paths may be adjusted through review):

```text
mad-index/
  SPEC.md
  PLAN.md
  README.md
  docs/
    decisions/
    validation/
    operations/
  sources/
    registry.yaml
    contracts/
  methodology/
    experimental-2.yaml
    core-v1-draft.yaml
  src/mad_index/
    cli.py
    collect/
    normalize/
    score/
    render/
  tests/
    fixtures/
    unit/
    integration/
    golden/
  data/                 # ignored or external; permitted snapshots only
  reports/              # generated outputs, policy determines retention
  .github/workflows/
```

Do not create runtime-only narrative agents, hosted services, complex orchestrators or a web frontend during M0. Local repeatable scripts and a documented CLI are sufficient.

### 3.2 Registry qualification protocol

- [ ] M0.05 Implement the declarative registry skeleton and a validation schema, including all fields from SPEC §3.1. Mark every proposed source `candidate` initially; maintain exact references to provider documentation, dated terms/permission evidence and actual fixture samples. Define an `approved` state and reject fetching from unapproved sources in the production path. Separate tightly controlled, manually initiated qualification probes from regular collection.
- [ ] M0.06 For each of the six target sources, review publisher documentation, terms of use and licensing, API/download behavior, geographic/temporal scope, access credentials, update cadence, rate limits, historical ranges and known discontinuities. Record quote/locator or document references and review date. Confirm permissions separately for fetch, local retention, transformation, aggregate publication, example fixtures, public redistribution and reproducibility. If any remain unclear, block that use; ask the maintainer/user to resolve if necessary.
- [ ] M0.07 For approved qualification probes, obtain a small sample of recent data, at least one older date or archive sample (ideally from 2023–2025), verify key fields, time zone, units, schema and actual response/data quality, and deliberately test malformed/empty/incomplete responses with local synthetic fixtures. Record observed cadence and lag; do not infer historical availability from present timestamps. Hash captured permitted sample, note retrieval times and raw storage policy. Do not automatically scrape login-required or non-permitted sources. No credential handling in code, prompts, logs, or repository history.
- [ ] M0.08 Write a source-specific contract for each viable feed, using this template:

```text
Source ID / endpoint(s) / publisher / source documentation / access and rights
What the record means, and what it does not mean
Field mapping: observation key / event or observation dates / release & revision times
Units / schema / source semantics / geographic and temporal scope
Collection cadence, lag, request limit, expected coverage, completeness and freshness
Normalization / duplicates and retractions / missing and true-zero semantics
Weekly aggregate / denominator / scoring direction / canonical numeric precision
Historical vintage strategy / baseline eligibility / known breaks and limitations
Permitted retention and publication / attribution / tests / owner / review date
```

Source contracts must answer both “What did we observe?” and “How would we know we did not observe anything reliable at all?” An endpoint returning no events is never enough by itself to establish a healthy observation period.

### 3.3 Prioritize the source investigations

| Source | Qualification tasks and go/no-go |
|---|---|
| CISA KEV | Confirm official repo/feed schema, unique CVE ID and addition-date behavior, release and archive history, edits vs new records, availability of 2023–2025 and 2026 archived vintages. Record known behavior for corrected dates/backfills. If historical availability cannot be established, label reconstruction retrospective. A usable schema and permitted sample are required for M1. |
| OFR FSI | Confirm exact official full-data download endpoint/format; don't assume FSI is covered by OFR's STFM API. Verify global series column/units and published trading-day dates, two-business-day lag, revisions/methodology transitions and historical completeness. Define expected observation calendar and availability evidence. Usable sample plus history and permissions required for M1. |
| IODA | Verify country-level outage events and monitoring evidence for both affected and healthy hours; validate interval field units, ongoing/unbounded events, coverage changes and pagination/completeness requirements. A successful empty outage query cannot distinguish healthy from absent telemetry without coverage evidence. Go only if the frozen roster and denominator can be defensibly constructed. |
| GDACS | Verify archival access, event vs episode IDs, first qualifying orange/red alert publication timestamps, hazard type history and any methodological changes. If historical versions lack first-notice dates, choose an explicitly retrospective metric or formally revise the contract before core acceptance. |
| IMF PortWatch | Find the official global daily port-call aggregate (or an approved reproducible global aggregate), stable definitions and observation coverage, revision history, permissions and 2023–2025 samples. Prove that missing telemetry is distinguishable from a true decline. Do not replace daily calls with inconsistent modeled monthly estimates. |
| ACLED | Review access/account terms and explicit aggregate-publication/retention rights; verify weekly releases, unique identifiers, event classes, geographies and date/revision metadata. Determine a consistently covered, fixed geographic roster for baseline and future collection. If rights/coverage fail, do not use the restricted data or assemble an undisclosed substitute. |

- [ ] M0.09 Select at least one independent source or measurement for subsequent case validation beyond the index's own input source. Begin an event catalog structure, not a hand-curated desired result. Record test events and ordinary controls before holdout results become available. See M3.
- [ ] M0.10 Write `docs/validation/source-qualification.md`: eligible/candidate/blocked/retired sources, evidence and concrete gaps, estimated historical retrieval volume/storage/time/cost, proposed handling of revisions, and remaining decisions. Record scope changes in SPEC and decision log. No commitment to six domains until all pass; initial label and weights remain experimental.

### 3.4 M0 exit gate

**Proceed to M1 if:** CISA KEV and OFR FSI have approved local processing rights, usable schema samples, known date semantics, viable archived or retrospective historical inputs, documented limits, and explicit fixture/retention policy. If exact historical vintages can't be acquired, capture new vintages and indicate which historical calculations are retrospective. Partial qualification of the other four is acceptable for a prototype. At least one permitted local replay approach is agreed. Repository/workspace status and initial scope are explicitly documented. No index values yet presented as validated.

## 4. M1 — Prove the vertical slice

### 4.1 Implementation tasks (ordered, independently testable)

| ID | Work item | Acceptance test or deliverable |
|---|---|---|
| M1.01 | Implement source and method config schema; version, stable IDs, validation and source/metric relationships. | Invalid schema/unknown source/unknown unit/unsupported status cannot run. Config hash included in run manifest. |
| M1.02 | Implement retrieval record and snapshot store, with source-specific restricted storage policy; include redacted request, status, UTC time, availability, bytes/hash/schema, path and provenance. | Fixtures hash reproducibly; duplicate same content deduplicates appropriately without losing retrieval-history rows. Partial/network errors never become zero observations. No secrets in logs. |
| M1.03 | Implement CISA adapter for current approved official catalog and archived snapshots as qualified. | Unique CVEs, addition dates, documented corrections, revisions, out-of-window and late-arriving observations handled. Schema violations blocked. Define whether sample inputs are actually known by cutoff. |
| M1.04 | Implement OFR FSI adapter and calendar completeness, global series extraction and signed raw values. | Expected trading days required; holidays handled, no weekend interpolation, late revisions tracked. Wrong column/unit or missing expected days produces ineligible metric. |
| M1.05 | Normalize both to typed observation/retrieval records, append-only provenance, canonical timestamps/precision. | Output records retain source key and original units, distinct observed/published/first-seen dates, valid/provisional/missing flags. Frozen fixture test for as-of cutoff and late/revised inputs. |
| M1.06 | Implement ISO-week utilities and weekly indicator contracts `CYB-01` and `FIN-01`. | Inclusive start/exclusive end, no future/current partial-week records, year rollover, holiday weeks and duplicate revisions tested. Empty verified KEV addition week is zero; failed fetch produces `NA`. |
| M1.07 | Implement baseline builder/manifest and frozen empirical midrank function. | SPEC formula, ties, all-below/all-above, constant/insufficient baseline, exclusions and reproducibility tested. Development fixture baseline may be shorter only when explicitly flagged synthetic/test-only; real reference must meet §5.1 for a release. |
| M1.08 | Implement experimental two-domain mean and strict completeness, score bounds, max/breadth and comparable trends, tagged with roster/method ID. | Both required to produce score; missing data gives `NA` plus bounds divided by this experiment's denominator (2); no redistribution. Separate test for general core-six configuration. Concurrence flag is not meaningful for experimental-2; display N/A. |
| M1.09 | Write deterministic JSON/CSV and Markdown report rendering. | Output is readable with values, units, dates, cutoffs, provenance, raw/modification status, limitations and experimental label. Claims match calculations, no unsupported extrapolation. Display rounded values independently of threshold calculations. |
| M1.10 | Build local/replay CLI and orchestration wrapper. | Commands documented; known snapshot manifest can be scored/rendered without network; failures return coded nonzero status and status artifact. One run does one bounded task. |
| M1.11 | Add CI tests and security gates, lock dependencies and source update procedure. | Test suite isolated from internet; mock/fixture collector tests, secret scan, lint/type checks and end-to-end golden data; deterministic manifests verified. Live smoke tests opt-in and bounded, not part of default unit CI. |
| M1.12 | Backfill and run a small exploratory comparison from permitted source history, and produce one real recent experimental edition or explicit incomplete edition. | Show raw sources and fields, history quality, as-published vs reconstructed flags, two domain scores if eligible, score limitations and absence of remaining domains. No v1 headline, no inferred AI attribution. |
| M1.13 | Independent review and clean replay (fresh environment if practical). | Reviewer can reproduce results from documented permitted artifacts and identify exclusions, methods and current coverage; corrections are committed with tests and versioned evidence. |

### 4.2 Proposed CLI interface

Exact naming can be refined for maintainability; preserve separation of authorized network requests and offline calculations. Commands below are intended interface examples, not commands that exist today:

```text
mad validate-config --method experimental-2
mad collect --source cisa_kev
mad collect --source ofr_fsi
mad normalize --manifest <retrieval-manifest>
mad build-baseline --method experimental-2 --from 2023-01-02 --until 2025-12-29
mad score --method experimental-2 --week 2026-W50 --cutoff <ISO8601> --manifest <input-manifest>
mad render --release <release-id>
mad validate-release --release <release-id>
mad replay --release <release-id> --offline
```

Use explicit paths, stable manifests and UTC dates. The `collect` stage records the actual time; a `score --cutoff` flag cannot change historical availability. A `--retrospective` flag (or equivalent explicit vintage selection) must prevent mislabeled backfills. Store output revision identifiers, not overwrite a prior incoming file. Keep an exit-code contract distinguishing success, incomplete data, invalid config, and operational failure, so CI can publish a transparent incomplete status without misrepresenting it as a complete edition.

### 4.3 Test fixture minimum

Make small, understandable synthetic fixtures with known expected results; never depend on today's internet services for deterministic testing. Record expected values and labels, not just “passes.”

- KEV: two additions in week, one duplicate revision, one correction after cutoff, one out-of-window value, valid zero, failed/partial retrieval and schema change.
- OFR: week with five valid signed daily values, holiday shortened week, missing daily value, later revision, date out of window, incomplete calendar, wrong series/unit.
- Score: exact midranks on `[0,1,1,4]`, extrapolated extremes, ties, insufficient/constant baseline, zero vs `NA`, fixed denominator and bounds, incompatible versions, no trend through a gap, round-half-up display.
- As-of/replay: same raw hash with distinct retrieval times, late snapshot excluded at cutoff, retrospective flagged independently, deterministic output bytes with fixed input manifest, no network, corrected edition preserving prior original.
- Render: headings, exact domain and index values, unit and time labels, coverage/freshness, explicit caveats and source links; no full-score label for a partial experiment.

### 4.4 M1 exit gate and review checkpoint

The deliverable is a real end-to-end experimental pipeline, even if a source problem requires an incomplete live example. Both adapters must work on qualified data and replay from permitted fixtures/snapshots; a complete historical example and known partial example must demonstrate deterministic correctness; real baseline eligibility, rights and provenance verified or the report visibly restricted to fixture/retrospective experiment. Tests must meet the relevant SPEC requirements MAD-R01–R04 and MAD-R07 for experimental scope only. Document actual defects and remaining limitations, not just successes. No publication outside the authorized workspace; no claims of six-domain v1 or predictive accuracy.

At the review checkpoint, examine where data collection, history, calendar and methodological choices were harder than expected. Refine M2 and M3 from actual evidence. A failure to qualify an input is a reason for reconsidering scope, not a reason to invent proxy data or wave through an invalid score.

## 5. M2 — Expand the basket and evidence model

The [six-domain qualification review](../../completion/records/m2-07.md) withheld contract approval. The owner selected incremental expansion on 2026-12-19. Execute [the incremental plan](../incremental/plan.md) to qualify and add an independent, separately versioned experimental domain. Keep the six-domain completion plan pending and the original sources in the [research inventory](../../../docs/validation/source-research.md). Resume the original basket only with qualifying evidence and a reviewed decision.

The [incremental acceptance](../incremental/records/i12.md) qualified and verified the three-domain retrospective series. The owner directed continued expansion through the six-domain target. Execute the [six-domain expansion plan](../six-domain-expansion/plan.md). Retain all historical experimental series. Investigate NET, LOG and GEO with primary documented sources and separate proxy identities where the original candidate does not qualify. Stop a proposed addition if it fails source quality or rights; continue qualifying the other domains.

Refine the task list after M1. Proposed order is IODA and GDACS (directly test event/interval semantics), IMF PortWatch (seasonal aggregation and revisions), and ACLED (structured political violence scope and terms). Qualify in parallel only where lawful access and distinct work permit; independent adapters may be implemented independently after contracts are stable, but shared core schema and method changes must be coordinated.

- Complete each source's registry/contract and representative sample + backfill; gate incompatible coverage and rights.
- Implement normalized observations and exact weekly metrics, including country-hour union/detection denominator, alert ID/episode deduplication, seasonal median and event-type/coverage rules. Add specific tests beyond M1 (overlapping events, known healthy vs unavailable monitors, event lifecycle, missing maritime days, zero median, pagination and conflicting revisions).
- Configure the target six-domain roster and separate named experimental variants only if needed. Amend SPEC and method version for any approved change rather than silently dropping a difficult source. Data coverage and rights determine whether v1 is feasible.
- Implement a coarse, evidence-based event register, with non-headline AI contribution/association/unknown classifications, evidence directions, independent verification, disruption and integrity labels, source review records and deterministic report panels. Include initially reviewed evidence for representative cases; never infer absent evidence means no AI involvement. Source provenance and deduplication come before optional classification automation.
- Add supplementary diagnostic sources selectively (GPSJAM/Cloudflare Radar/EPSS/NOAA/SEC etc.) if they improve interpretability and qualify. Do not include them in the headline or count redundant signals as independent evidence. Prioritize PNT and realized cyber service disruption because they are central to the motivating risks and currently weakly represented in the core basket.

**Exit criteria:** approved six-domain metric contracts or explicitly reviewed/re-versioned target scope; deterministic tests for every included source and failure class; per-domain raw values and completeness; event/evidence register with limitations. No unsupported public aggregate. Update the known gap list and acceptance requirements. Plan milestone M3 in more detail once actual vintage coverage and method limitations are known.

## 6. M3 — Backtest and challenge the methodology

Follow SPEC §9. Before calculating holdout metrics, freeze and hash the baseline definition, transformations/weights, quality thresholds and test plan (date cutoffs, event and control catalog, independent comparison evidence, random seed, hypotheses, evaluation metrics and acceptance/diagnostic rules). Record exploratory decisions made beforehand. Do not retrofit the method to achieve a desired historical story.

Deliver:

- Data-availability and vintage audit, including overlap across sources, publication lag, revisions, geographic representativeness, reporting bias and missingness.
- Frozen reference period/baseline artifacts (minimum 104 eligible weeks per included metric, or explicitly experimental/blocked) with dates, eligibility reasons and permitted source evidence or replay limitation.
- Separate 2026 retrospective and genuine as-of replays, labeled precisely; disclose when we cannot verify what was historically knowable. No implied trading, forecasting or alert skill.
- Predeclared event/ordinary-week comparisons (including missed or out-of-scope events); separate verification that source records enter correctly from independent evidence of usefulness. Analyze whether a high headline, single-domain maximum, or breadth is informative in each case. A low composite in one severe domain is not automatically a calculation defect.
- Sensitivity analysis of weight choices, leave-one-domain-out, normalization and reference alternatives, source correlations/redundancy and domain coverage; keep experimental alternatives distinct. Report cases where reasonable design choices materially change interpretation.
- Written `docs/validation/backtest-report.md` with charts/tables plus machine-readable data, full method/version and conclusions, including limitations, negative results and specific improvements. Review independently (separate from implementation where feasible); reconcile findings visibly. If results are disappointing, state why the index is exploratory or narrow it.

**Exit criteria:** specification-aligned reproducibility; required completeness thresholds met or public v1 remains blocked; no hidden future leakage, cherry-picked event selection or unsupported claims; evidence of review and disposition of critical findings. Freeze an experimental release candidate after this gate. M3 is not a test of the probability of existential collapse.

## 7. M4 — Automate and observe prospectively

Desired outcomes (detail after M3):

- Deploy authorized deterministic daily collection and weekly release workflow, with manual trigger/replay and bounded retries, version-pinned actions/dependencies, explicit permissions and scheduling in UTC. No automatic model-generated commits, adaptive weights or self-modifying methodology. Avoid unnecessary inference. Scheduled automation only after the user explicitly approves deployment; this plan is not itself an authorization.
- Run in shadow/private mode for at least eight consecutive scheduled editions, including incomplete or failed runs. Capture immutable weekly cutoffs/vintages, source manifests, data-quality reports and eventual revisions; publish only eligible numbers. Track cadence and cost; document operational exceptions rather than removing inconvenient weeks.
- Exercise source outage, delayed feed, changed schema and recovery from permitted stored snapshots. Verify no last-known or partial score appears as current; preserve original release on correction. Confirm operator can restore the pipeline and prove output correctness. Document runbook, alerts, manual stop and credential/access rotation procedures.
- Generate a simple static dashboard or site with index, components, confidence/coverage labels, trends, version breaks, separate AI and resilience evidence, source citations, and limitations. Accessible, readable and lightweight; data access rights constrain downloadable artifacts. No live API server unless a real requirement emerges. Keep structured machine-readable exports.

**Exit criteria:** reliable reproducible publication workflow, measured source freshness/coverage and revision behavior, at least eight actual weekly scheduled editions recorded, demonstrated recovery and approved operational/security controls. Eight weeks establishes basic operational behavior, not long-term scientific validation.

## 8. M5 — Release and independent review

Desired outcomes:

- Decide whether release is appropriately titled **experimental** or qualifies as reviewed v1 under every applicable SPEC gate (MAD-R01–R08). No pressure to call an incomplete basket or inadequate backtest production-ready.
- Review methodological defensibility, source and derivative rights, statistical limitations, revision policy, security, sustainable operating cost and public wording. Seek a second independent human or model-assisted review with primary-source checks; document disagreements and dispositions. A model's endorsement is not certification.
- Publish method specification, source registry or permissible public view, reproducibility instructions, case validation, explicit limitations, historical/applicable vintages, change log, code and permitted derivatives. If rights prevent full independent replay, disclose that limitation rather than distributing data without permission.
- Obtain explicit authorization for public repository visibility, dashboard hosting, publication schedule and licensing. Provide a clear channel for data corrections and methodological feedback; version corrections instead of replacing historical releases.

**Exit criteria:** reviewed and accurate release description, all applicable acceptance evidence, documented residual risks, no unresolved blocking license/security issues, and approved release/publication. Report what the index proves and does not prove with every edition. Public experimental status may be a useful outcome even if reviewed v1 must remain deferred.

## 9. M6 — Learn and evolve

Keep later scope deliberately general pending actual source and validation experience. Prioritize:

- Better coverage of realized cyber and cloud/payment/healthcare/utility disruptions and service integrity; qualified GNSS/PNT measurement with known denominators and biases.
- Independent benchmarks of AI's offensive and defensive acceleration; reviewed primary-evidence attribution of AI-enabled incidents and agentic-code failures. Explore causal attribution methods only when data permit meaningful controls; no arbitrary multiplier.
- Measures of critical service dependency concentration, substitution capacity, proven fallback and recovery quality; documented pathways and independently observed cross-domain propagation. Separate causal evidence from association.
- Better global coverage and geographical decomposition; representation and missingness issues; slower-moving structural vulnerability and resilience indicators clearly separate from weekly stress measures.
- Improved validation against independent operational outcome measures, comparison with existing stress indices and economic forecasting approaches, publication lag/revision analysis and prospective usefulness. Only explore forecasts with defined targets, appropriate baselines and out-of-sample evidence; no countdown-to-disaster claims.
- Research other catastrophic domains (public health, food, energy, climate, nuclear risk, governance) and integration with independent assessments. Evaluate each new metric for completeness, frequency, licensing, sensitivity, nonredundancy and interpretability before adjusting weights or changing scope.
- Optional low-cost narrative generation that explains observed changes, evidence, gaps and counterevidence; deterministic report remains first-class. No LLM deciding raw scores. The system should become no more inference-dependent as it evolves than it was on day one.

Promote only individually qualified improvements through documented decisions and validation. Retire data sources when their coverage, reliability or rights cease to meet requirements; never allow a methodology change to appear as a change in world risk. Preserve comparable historical releases and experiment with clearly distinct series where necessary.

## 10. Project operating cadence and definition of done

At each milestone, maintain a short status record with completed evidence, unresolved questions, scope changes, tests and residual risks. Update next milestones with what was learned, not just checkbox completion. Require CI and a reviewable change before declaring implementation done; never change tests solely to pass an incorrect result. Ask a human for source/rights conflicts, policy choices, scope changes or material tradeoffs rather than looping autonomously.

Early success is an honest, replayable two-domain pipeline that visibly fails closed. Full project success is not achieving a dramatic number for 2027; it is producing a useful, defensible weekly measurement whose limitations remain as auditable as its scores. A trustworthy index that sometimes says “insufficient evidence” is better than a sophisticated-looking dashboard that is confidently wrong.
