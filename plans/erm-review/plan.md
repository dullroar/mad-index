---
gist: "Read me when: reviewing the weekly brief, Interim editions or Daily Pulse. Live activation is pending."
---

# Enterprise risk review of MAD

**Offline implementation · 2026-12-21 · T7/1 · SPEC 0.6**

The weekly brief answers “Which systems look unusual together?”
Daily Pulse answers “What changed since the last observation, and
what has yet to report?” Give the risk officer both views. Keep one
vote per weekly area. Make every alert traceable to a period, source
and rule. The [owner released implementation](records/release.md).
The [weekly review](records/weekly.md) and [source dispositions](records/sources.md)
leave [live activation](steps/12-activation.md) pending. No new feeds
are authorized. The original plan below records the delivery decisions.

## Owner decisions

- Keep all seven public areas. Only inpatient occupancy supplies Health.
  Keep the sealed six-area T6/1 trial on Windows. Preserve its eight
  cutoffs from March 5 through April 23, 2027, and the original target.
  At least five of the six areas must report in at least seven of the
  eight weeks. The two January and February shadow studies remain separate.
- Add optional, reviewed **Interim** editions. Ten Monday weeks run
  from December 14, 2026 through February 15, 2027. The first cutoff
  is December 25 and the last is February 26. Missing editions stay
  visible. The next observation week belongs to the trial.
- Publish **Daily Pulse** automatically after checks on GitHub Actions.
  Keep weekly changes, including revisions to Health, on reviewed PRs.
  This refines the initial PR proposal. Allow individually approved
  non-commercial feeds. Label every derived row with its license.
  Keep raw bytes, private files and operator receipts out of Git.
- Apply the [source decisions](sources.md) in the implementation phase.
  No provider contact or registration is authorized by this plan.
- Complete Phase 1 before Phase 2. Broader regional work follows.
  No scored roster change before the end of the trial and a new
  validation decision.

## Does higher mean worse?

No. [Review the direction of each measure](direction.md) in Phase 1.
A higher rank describes a larger reading within the comparison set.
An increasing rail dwell time and increasing hospital participation
have very different implications. Preserve the seven votes. Explain
what each one measures and show two-sided context where warranted.
Require the same interpretation checks before enabling a daily alert.

## How the reviews fit together

| Question | Gemini Neon High | Fable 5.2 High | Combined choice |
| --- | --- | --- | --- |
| What goes on the brief? | Tail Stress, Watch count, movement and streaks | Persistence, coverage margin and top-three mean | Lead with coverage, High, Watch, review status and what changed. Put both continuous summaries in supporting detail. |
| How unusual is the week? | Rank spread, quantiles, seasonal peers and tail intensity | Base rate, joint rarity, co-high matrix and matched events | Keep the fixed rank. Show sensitivity and an eligible denominator. Estimate review frequency separately from event detection. |
| Why did a measure move? | RSV, OFR drivers, ransomware, threats versus acts | Regional slices, concentration, holiday effects and source failure | Combine approved slices. Show reporting gaps first. Withhold the RSV percentile. |
| How does the reader explore? | Small multiples, lead and lag, export, Atom | Heat strip, board brief, review checklist | Extend the existing heat table, add aligned timelines and ship a common export contract. |
| What can we say today? | Daily and seven-day windows, flash alerts | Partial week, source clocks and a rule-based digest | Show all three clocks. Only complete comparable windows get a rank. No provisional vote enters a weekly edition. |
| How global is the evidence? | Regional panels and Network | Provider diversity, Trade and Power | Separate provider from geography. Prioritize dissimilar sources. Compare roster proposals after the trial. |
| How do we handle conflicts? | Open feeds, 30 days, twice daily on the hour | Broader rights review, 120 days, half past the hour | Start with 30 days and off-hour scheduling. Measure size and lag before increasing retention. The owner decisions above control publication. |

See the [checks against the current release](evidence.md), the
[daily contract](daily.md) and the [source queue](sources.md).
See [implemented behavior](../../SPEC.md) for the shipped scope.

## Delivery order

Phase 1 includes Fable’s preliminary weekly work and Gemini’s Phase 1.
Release the reviewed Interim path as soon as it is ready. Do not wait
for a live daily feed. Phase 2 introduces Daily Pulse, the approved
routes and the two publication paths. Each phase closes with an evidence
review and an update to the implemented specification.

| Step | Phase | Deliverable | Owner | After |
| --- | --- | --- | --- | --- |
| [00-release](steps/00-release.md) | Hold | Record the owner decision on the combined plan | Operator | — |
| [01-directory](steps/01-directory.md) | 1 | Separate data use, source geography and qualification priority | Project | 00-release |
| [01b-fields](steps/01b-fields.md) | 1 | Review the current fields and the seven Interim routes | Operator | 01-directory |
| [02-weekly](steps/02-weekly.md) | 1 | Explain the weekly result and warn when evidence is thin | Project | 01b-fields |
| [03-slices](steps/03-slices.md) | 1 | Derive context from eligible fields in existing snapshots | Project | 02-weekly |
| [03b-events](steps/03b-events.md) | 1 | Freeze an independent set of event comparisons | Project | 03-slices |
| [04-history](steps/04-history.md) | 1 | Make clusters, timing and uncertainty visible | Project | 03b-events |
| [05-reference](steps/05-reference.md) | 1 | Measure how often a review would occur | Project | 04-history |
| [06-exports](steps/06-exports.md) | 1 | Publish one consistent brief in three formats | Project | 05-reference |
| [07-interim](steps/07-interim.md) | 1 | Add ten optional weekly slots without changing either original series | Project | 06-exports |
| [07b-review](steps/07b-review.md) | 1 | Verify reviewed weekly data and report the limitations | Operator | 07-interim |
| [08-qualification](steps/08-qualification.md) | 2 | Decide which sources can supply each public product | Operator | 07b-review |
| [09-pulse](steps/09-pulse.md) | 2 | Build the provisional daily view and measure source freshness | Project | 08-qualification |
| [10-adapters](steps/10-adapters.md) | 2 | Qualify daily signals independently of the weekly score | Project | 09-pulse |
| [11-schedule](steps/11-schedule.md) | 2 | Publish checked daily aggregates and route weekly changes to review | Project | 10-adapters |
| [11b-registration](steps/11b-registration.md) | 2 | Register the daily route and retire website publication | Project | 11-schedule |
| [12-activation](steps/12-activation.md) | 2 | Verify automatic daily publication, reviewed weekly changes and rollback | Operator | 11b-registration |

## What follows this plan

**Phase 3** adds reviewed regional comparisons, beginning with the
[source queue](sources.md#later-regional-research). Include the two
PortWatch panels as evidence permits. Show source concentration and
independent confirmation. Do not call two columns from one workbook
corroboration. Allow local exposure filters without sending company
information or changing any score. Map the views to economic,
geopolitical, environmental, technological and societal risks. Keep a
dated public event overlay separate from a calendar of scheduled decisions
and official outlooks. Label forecasts with their source and issue date.

**Phase 4** starts only after April 23, 2027 and a separate decision
to validate a candidate. Do not preselect a version number or a winner.

- Compare Network readiness with Trade and Power as additional areas
  or as context inside existing areas. Test an unchanged T7/1 baseline,
  two-of-three median, mean and maximum on the same eligible weeks.
  Predeclare the two-value rule, minimum coverage, fallback identity,
  expected direction and handling of common upstream failures. Never
  backfill the October rail gap or replace inpatient occupancy with
  wastewater in T7/1.
- Evaluate seasonal peers, two-sided moves, Cyber trend adjustment,
  hazard severity and longer tail history separately. Compare review
  burden and misses for fixed and cluster-aware thresholds. Seven
  independent 10% signals would give about 1.34 weeks with three or
  more highs per 52 weeks. This binomial example is a benchmark only.
  A false-alarm estimate needs independently defined outcomes.
- Use separate versioned methods, a side-by-side reference transition
  and a new prospective trial. Keep fixed and rolling histories distinct.
  Record changes, missingness and adverse results. Never reuse an opened
  holdout as fresh confirmation.

## Verification

Use the [runner guide](../../docs/ralph-looper.md). Keep every step
serial because the public outputs and their tests share inputs. The
initial step recorded the owner decision. A withheld source remains
disabled. Record actual coverage and outstanding work separately
from passing synthetic tests.

1. Run `python3 scripts/plan_preflight.py plans/erm-review` before the
   first run and after changing dependencies, scope, lane or gate.
2. Preserve existing assertions. When a contract intentionally changes,
   replace the affected expectation with the new exact one. Keep all
   distinct negative tests. Run the step gate. Refresh generated indexes
   and rebuild affected public outputs before checking them.
3. Use the [full level](../../test-levels.toml) before merging workflow
   steps 06 and 11, at both phase boundaries and on the final head.
   Run the [repository checks](../../AGENTS.md) and verify hosted PR
   checks on the exact head before any merge. Record skips and reasons.
   Verify the identical release from two offline builds.
4. Record source scope, public proof and withheld items. Include the
   review date, method change log and per-view limitations. Require a
   real authorized rehearsal for activation. Do not accept a missing
   operator record, skipped gate or elapsed slot as evidence.
