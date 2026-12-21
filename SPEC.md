# Mutually Assured Disruption Index

**Specification 0.6 · 2026-12-21 · Implemented behavior**

MAD compares weekly observations with each measure's own history. It asks
which areas look unusual together. A percentile cannot establish the
probability, cause or cost of an interruption. The public product is an
experimental dashboard. No production v1 index has passed validation.

| Product | What a reader can reproduce | Entry point |
| --- | --- | --- |
| T7/1 weekly dashboard | Weekly aggregates, a source directory and reviewed Friday editions | [Dashboard](dashboards/index.html) · [Design](DESIGN.md) |
| MAD-experimental-2, -3 and -6 | Local editions from authorized, pinned inputs | [CLI](docs/operations/cli.md) · [Methods](methodology/) |
| MAD-resilience-1 sample | Three disclosed domains across 49 weeks from the exploratory study | [Earlier sample](sample-dashboard.html) · [Study](docs/validation/resilience.md) |

Identify the series before comparing weeks. Even the two six-area
rosters measure different things. Never splice them or use one study's
coverage to qualify another. Version 0.5 adds Health to the public score.
The sealed T6/1 reliability study retains its six inputs and original
acceptance rules.

## Weekly clock and ranks

Use the Monday date to identify a week. The UTC interval ends at the
next Monday, exclusive. Map source dates as specified below. The cutoff
is **18:00 UTC on the Friday after the week ends**. A later snapshot can
reconstruct a week. It cannot show what was available at that cutoff.

Use the fixed 156 weeks from 2023-01-02 through 2025-12-28. For each
measure, omit ineligible weeks. Require at least 104 valid observations
and at least two distinct values. For a reading `x`, count eligible values
strictly below it (`B`), equal to it (`T`) and in total (`N`).

```text
rank(x) = 100 × (B + T / 2) / N
```

Use the exact rank for thresholds. A high is at least 90. Keep the raw
value, unit and coverage with the rank. Never fill a gap with the previous
reading or a zero. A complete event list with no matching events can
establish a real zero.

## T7/1 public dashboard

### Measures

| Area | Weekly reading | Coverage rule |
| --- | --- | --- |
| FIN | Mean OFR global Financial Stress Index | All expected US trading sessions |
| CYB | Distinct CISA KEV additions by date added | Complete catalog |
| LOG | Equal mean of BNSF, CSXT, NS and UP system dwell hours from STB EP 724 | All four carriers, Saturday through Friday, assigned to the week containing Friday |
| HAZ | Unique OpenFEMA disaster numbers by declaration date | Complete listing with consistent dates across county rows |
| GEO | Mean daily Geopolitical Risk Index | All seven days |
| ENE | Signed percent change in EIA US on-highway diesel price from four Mondays earlier | Both prices in dollars per gallon, earlier price above $0.01 |
| HLT | CDC NHSN national inpatient bed occupancy on Wednesday | At least 80% of hospitals reporting this measure. Assign the Sunday to Saturday report to the Monday it contains. |

Network (NET) has no scored measure in T7/1. Each of the seven areas
gets one vote. The page reports readings and counts. It does not compute
the experimental CLI headline. See [source notes and attribution](DESIGN.md#what-each-area-measures).

Use `other` below 85, `watch` from 85 to below 90 and `high` from 90.
For example, a rank of 89.74 stays on watch. A high run ends at a gap
or a lower band. The historical page shows changes from the preceding
week only when both readings exist. The original six areas also have a rolling comparison over the previous
156 weeks. Only the fixed rank decides the band.

Three highs call for review. With `h` observed highs and `m` missing areas,
the possible count runs from `h` through `h + m`. If the range straddles
three, the result is uncertain. The initial [historical release](dashboard-src/weeks.json)
starts 2026-10-19 and ends 2026-12-13. The only gap is LOG on October 26.
That week has one known high and at most two. No sample week reached three.

### Supporting measures in 0.6

Use displayed fixed ranks for descriptive summaries. Tail Stress measures
upper-tail concentration. Double the root mean square of positive excess
over 50 across seven areas. For this and the top-three mean substitute
zero then 100 for gaps. Keep both bounds. Only official bands decide votes.
Compare displayed rolling and fixed ranks. Mark band changes or absolute
differences of at least 15 points. Mark 87.5 through 92.5 as near 90.

Use adjacent readings for one- and four-week changes. Show all tied
positive leaders. Mark a High new after four consecutive non-high readings
and persistent with four highs in six consecutive readings including it.
Mark three consecutive Watch-or-higher readings. Count observed weeks
in the last 13 calendar weeks. Flag inpatient reporting in [80,83) percent
or a weekly fall over five points. Coverage never supplies another vote.

### Calendar and source directory

Start with the first Monday on or after 2025-01-01. Show the calendar
through the later of the reviewed Sunday in [sources.json](dashboard-src/sources.json)
and the end of the latest reviewed Friday edition. The brief opens on
the most recent edition. A week without an edition has no coverage
denominator or high count. It ends every run. Never bridge a gap with
a weekly change. A reviewed week with no observations still counts.

The [directory](dashboard-src/catalog.json) includes the December 20 review
and the [shipping analysis](DESIGN.md#container-shipping). Only the seven weekly sources contribute to T7/1.
The [comparison](dashboard-src/comparison.json) displays the three
previously published [study series](docs/validation/sample-series.json)
in a separate table. The snapshot test verifies all 147 readings, ranks
and bands. Never fill T7/1 cells from this table.

[Shipping](dashboard-src/shipping.json) is an independent comparison.
Keep one complete panel per Monday week. Omit a week with multiple
snapshot dates or a missing location. Reject duplicate observations and
queue totals that disagree with the sum of the three local groups.
A point contains the BTS date and the following percentile ranks in order.

- `waiting` uses the US total, Los Angeles–Long Beach, Savannah and all other ports.
- `anchored` uses the combined total, East, Gulf and West.
- `capacity` uses one national series.

Require 104 or more eligible reference weeks with variation after
excluding the observation. Subtract displayed ranks only for consecutive
weeks. A missing snapshot breaks the comparison. Never add a shipping
point to T7/1 coverage, high counts, streaks or Friday reliability.

[Monitor updates](dashboard-src/monitor.json) contain a snapshot date,
a source digest and derived series for each feed. Apply changed or
new BTS panels over the first release. Require the same reference
counts and retain all published dates. Use only completed calendar
weeks. Follow the [Health rules](DESIGN.md#health). A hospital point
has a percentile or null and a reporting percentage or null. A tracker
point has a jurisdiction count or null and a correction flag.

For inpatient occupancy also store the difference in percentage points
from the median of the full eligible 2023–25 reference and the band
from the unrounded occupancy rank. Exclude the observation itself
when ranking a reference week. If the rank is missing, leave both
additional fields null. Exclude ICU, admissions and disease counts
from scoring. Join the inpatient point to each historical and trial
row by Monday date. Never substitute another week. A missing point
leaves HLT missing. A Health report alone cannot create an edition.

### Public files and trial

[The builder](scripts/dashboard.py) reads [the template and data](dashboard-src/)
and writes a self-contained [HTML page](dashboards/index.html). The original input
rows retain a Monday `week` and six `areas`. The builder adds HLT
to the public score. Each area is null or contains
`value`, `rank`, `band` and UTC receipt time `at`. Historical rows also
include `rolling`. Historical dates must increase and precede the first
trial observation. For any approved 2025 reference observations, remove
the observation from its own fixed reference. Leave the rolling rank null
if fewer than 104 eligible prior observations exist. Public numbers have at most two decimal places. The
builder checks the supplied rows and stamps the page with a digest of the
collector files. The public inputs alone cannot reproduce the provider
observations or the reference distributions.

The public score can change when CDC revises an observation.
Show the snapshot date separately from Friday receipts. The original
T6/1 trial uses its six sealed observations only. No later Health
data can change its Friday coverage or first editions.

The [trial rows](dashboard-src/trial.json) start empty. Eight observation
weeks start on 2027-02-22 through 2027-04-12. Cutoffs run from March 5
through April 23. The operational target is at least five reporting areas
in at least seven of eight weeks. Count missed weeks in the denominator.

1. [Trial projection](scripts/dashboard_trial.py) reads the private study
   outside Git. Require the approved seal, fixed reference digest, routes,
   calendar, original edition identity and revision hash. Check the
   `weekly-monitor/1` schema identifier and the unscored NET row.
2. For each observed measure require complete coverage and one selected
   receipt. It must be the last successful attempt within the allowed
   window. The window opens at 14:15 UTC on Tuesday for GEO, Wednesday
   for FIN and ENE, and Thursday for CYB, LOG and HAZ. It closes at cutoff.
   Verify the exact rank before rounding. Missing, partial and invalid
   measures give null cells.
3. Accept an original built 15 to 20 minutes after cutoff and no later
   than the check time. If the original is absent at 20 minutes, emit
   six nulls. Invalid evidence stops projection. Keep corrections separate.
4. [The publisher](scripts/dashboard_publish.py) checks the published
   prefix before appending rows. It defaults to read-only. With `--submit`
   it proposes the rebuilt page and changed trial or monitor files by PR. Only GitHub Pages
   publishes the public artifacts. A study `STOP` file
   stops publication. See [operations](docs/dashboard-operations.md) and
   the [Pages workflow](.github/workflows/dashboard-pages.yml).

## Offline experimental editions

### Fixed contracts

Select the method, schema and registry together. The manifest version is
also the report schema version. All three methods have version 1.0.0.

| Series | Manifest | Method and registry | Required measures |
| --- | --- | --- | --- |
| MAD-experimental-2 (default) | 1 | [Method](methodology/experimental-2.yaml) · [Registry](sources/registry.yaml) | CYB and FIN |
| MAD-experimental-3 | 2 | [Method](methodology/experimental-3.yaml) · [Registry](sources/experimental-3.yaml) | CYB, FIN and HAZ |
| MAD-experimental-6 | 3 | [Method](methodology/experimental-6.yaml) · [Registry](sources/experimental-6.yaml) | CYB, FIN, HAZ, NET, LOG and GEO |

- [CYB-01](sources/contracts/cisa_kev.md) counts distinct KEV additions.
  Require explicit coverage dates. [FIN-01](sources/contracts/ofr_fsi.md)
  averages OFR values over the pinned NYSE calendar.
- [HAZ-KP-01](sources/contracts/gfz_kp.md) requires all 56 definitive GFZ
  three-hour slots. Each Kp reading at least 7 adds three hours.
- [NET-BGP-VIS-01](sources/contracts/ioda_bgp.md) pools IODA BGP shortfall
  hours across CA, DE, JP, KE and BR. Compare the hourly median with
  90% of the positive median of the preceding 168 hours. Count equality
  as a shortfall. Require 12 samples per current hour, 152 prior hours,
  135 eligible hours per country and 756 overall. Divide by eligible
  country-hours. This measures visibility, which cannot prove an outage.
- [LOG-STB-01](sources/contracts/stb_rail.md) uses the four-carrier rule
  above. Preserve the actual reporting interval.
- [GEO-UCDP-WEEK-01](sources/contracts/ucdp_ged.md) counts distinct UCDP
  GED v26.1 records wholly within the week. Exclude cross-week records.
  Require at least 80% of overlapping records to fit within the week
  when any overlap. The annual release ends in 2025.

### Scoring, audit and replay

[Scoring](src/mad_index/score/composite.py) gives each required domain
equal weight. For target size `n`, sum of available ranks `s` and `m`
missing ranks, report coverage `(n − m)/n` and bounds
`[s/n, (s + 100m)/n]`. Only a complete basket gets the mean `s/n`.
Show the maximum observed rank with ties and the count of highs.

Concurrence is `N/A` for two domains. Otherwise three observed highs
give `true`, even with gaps. With fewer highs a complete basket gives
`false` and an incomplete one gives `unknown`. This differs from the
T7/1 count range. [Trends](src/mad_index/score/trend.py) compare like
methods, references and vintages. Report gaps to the previous comparable
value. A four-week mean needs four consecutive comparable observations.

The [CLI](src/mad_index/cli.py) has no live collection path. Use the
[storage policy](docs/operations/storage.md) for external blobs, receipt
history and releases. The [pipeline](src/mad_index/pipeline.py) checks
the method hash, clock, 1–13 weeks of history and exact edition and
reference rosters. Pin retrieval ID, SHA-256 and snapshot mode. Preserve
failed and missing inputs. In `as-of` mode exclude late receipts. GFZ,
IODA, STB and UCDP remain unqualified for this mode. References are
retrospective.

`render` writes an immutable release with manifest, identity, normalized
records, references, score, JSON/CSV/Markdown reports and hashes. Identity
binds the manifest, references, registry, code and schema. `validate-release`
and `replay --offline` compare recomputed bytes. A correction identifies
the prior release and gives a reason. Keep both. See the [CLI guide](docs/operations/cli.md)
for examples and exit codes.

## Evidence and release limits

- The [frozen 2026 holdout](docs/validation/holdout-2026.md) yielded
  **0 of 49** complete experimental six-domain baskets. The minimum was
  40. The eight recent reconstructions cannot replace prospective evidence.
- The [exploratory comparison](plans/provisional-domains/records/p02.md)
  used GFZ nowcasts and daily GPR after the holdout was open. It yielded
  **44 of 49** complete baskets. UCDP Candidate was a separate cross-check.
  The [resilience study](docs/validation/resilience.md) retained the scores
  and bounds. Its older public sample recomputes bounds from CYB, HAZ and
  GEO alone. It withholds the other three readings.
- The [original shadow](docs/validation/shadow-operation.md) and
  [companion study](plans/provisional-domains/records/p03.md) each require
  eight private Friday slots from January 1 through February 19, 2027.
  Record missed slots and failures. Neither series supplies T6/1 trial weeks.

The [v0.3 proposal](plans/archive/roadmap/SPEC.md) preserves the original
v1 requirements, including MAD-R01 through MAD-R08, and the
[roadmap](plans/archive/roadmap/PLAN.md) preserves the milestone definitions.
The [original basket decision](plans/completion/records/m2-07.md) remains
open. A dashboard release grants no additional rights to collect or share
source data. Review rights, method changes and historical comparability
before changing any roster. See [current plans](plans/AGENTS.md) for
outstanding work.

## Weekly context

Context requires an exact reviewed Monday, series, snapshot and record digest. RSV needs 80% reporting in both weeks. KEV bulk means at least five additions on one date. Compare OFR contributions separately by category and region against the same session total within 0.00001 index points. Require all seven days for both news splits.

## Reference diagnostics

Only approved summaries can leave the offline reducer. Exclude self
from the 156 weeks. Use linear interpolation at (n−1)p for quantiles.
Divide distance from median by 1.4826 times median absolute deviation
only if positive. Release extremes and positive ratio-scale maxima only
with permission. Compare absolute adjacent changes for Finance and Energy
with absolute changes. Require ten seasonal peers within two circular
ISO weeks after folding 53 to 52. Keep these ranks separate from votes.

## Weekly export

Build index.html, latest.json (mad-weekly/1) and feed.xml (Atom) from
the same validated editions. Use stable week links and content revisions.
The update key takes the latest receipt, cutoff or Health snapshot date
at UTC midnight. The latter gives day precision only. A changed revision
under the same ID replaces the previous result. Compare crossings only
across adjacent observations. The selected week supports JSON, CSV,
Markdown and print. GitHub Pages is the sole target.

## Optional Interim editions

Use interim.json for ten Monday slots from 2026-12-14 through 2027-02-15.
Keep missing slots visible on the schedule. Import reviewed aggregates
only by PR. Match the existing six trial cell fields and append releases
with increasing UTC review times after Friday 18:00 (Monday plus 11 days).
Each nonempty projection needs an explicit area grant for its date,
review, eligible T7/1 reference, snapshot digest and receipt timing.
Label receipts after cutoff as reconstructed. Keep prior releases,
show the current Health snapshot separately and leave trial.json intact.
No Interim input is approved yet.

The [Phase 1 review](docs/validation/erm-results.md) records actual
coverage and withheld results. The first Interim cutoff is December 25,
2026. Only the eight historical editions are available at this review.

## Provisional output

latest.json now carries a mad-brief/2 envelope with weekly (mad-weekly/1)
and daily (mad-pulse/1). Weekly items remain separate. A daily ID binds
series, window end, method and initial vintage. Append corrections.
Keep 30 calendar days. Compare complete windows one and seven days
apart. Daily ranks require variation and at least 104 eligible Monday
weeks entirely within the reference. Separate daily and seven-day pools.
Use 95 only for an approved upper crossing. A gap leaves onset unknown.
No daily item contributes a weekly vote.

## Adapter scope

The offline checks cover KEV, separate nominal and real curves,
earthquake counts, PAGER revisions and daily New CISS changes.
Only the [CISA catalog](https://github.com/cisagov/kev-data) under
[CC0 1.0](https://github.com/cisagov/kev-data/blob/develop/LICENSE)
has a daily grant. Use the [dated decision](docs/validation/rights/erm-public.md#approved-scope).
The separate weekly workflow checks the three approved pairs. Only
a change to a derived series can trigger a review PR. The local study
keeps its original collection, seal and publication cutoffs.

## Hosted publication controls

The opt-in refresh separates read-only collection, a single data
file writer and Pages. The combined build identifies
both revisions. The default build uses the empty daily fixture. Stage
only the three verified files. Never run data-branch code. A changed
base, lost history, unexpected file or missing permission stops the
affected publication. A scheduled run does not establish activation.
