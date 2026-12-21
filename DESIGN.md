# How MAD builds a weekly comparison

[Open the dashboard](https://dullroar.github.io/mad-index/) ·
[Give feedback](https://github.com/dullroar/mad-index/issues/new) ·
[Update the dashboard](docs/dashboard-operations.md)

## The decision we want to help with

A risk officer has a minute before a meeting. Which readings changed?
Which systems look unusual together? Which facts are missing?
Start with those questions. A single average can hide an extreme reading.
Each area gets one vote, even if several feeds describe the same event.

This public experiment uses a seven-area roster called T7/1. It is one
version of the MAD research project. The [specification](SPEC.md)
also covers earlier experiments. Their rosters and scores differ. Do not join
them into one time series. Network remains unscored until we have a stable
set of probes, targets and intervals. A lost observation cannot prove
a service outage.

Margaret Devere put the distinction plainly. **“High doesn’t mean bad.”**
A high rank tells you where a reading falls in its history. More cargo
capacity and longer waits can both rank high. Their implications differ.

Joel Luehmann asked how [data revisions](#data-revisions) change the
picture and what a team should do with a reading. For each concern,
identify the exposed operation, the evidence that would change your
decision, the person responsible and the next review time. If the team
decides to wait, record what would prompt action.

## What each area measures

Each observation runs from Monday through Sunday in UTC unless the
source uses the reporting period below. A higher reading cannot reduce its rank against the same
reference. Harm depends on the measure and exposure. Diesel fell 13.73%
over four weeks on December 7. Its zero rank does not imply safety.

| Area | Measurement and source | What to keep in mind |
| --- | --- | --- |
| Finance | Mean [Office of Financial Research global FSI](https://www.financialresearch.gov/financial-stress-index/) across expected US trading sessions | A negative value can rise. A missing session invalidates the week. No underlying vendor series is included. |
| Cyber | Distinct additions by date added in the complete [CISA KEV catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) ([CC0](https://github.com/cisagov/kev-data/blob/develop/LICENSE)) | A batch of additions can reflect catalog maintenance. A count does not measure attacks on a specific organization. |
| Logistics | Equal mean of BNSF, CSXT, NS and UP system dwell hours from [Surface Transportation Board EP 724](https://www.stb.gov/reports-data/rail-service-data/) | Public carrier reports cover Saturday through the Friday in the displayed week. All four must qualify. This says little about ocean freight. |
| Hazards | Unique disaster numbers by declaration date in [OpenFEMA Disaster Declarations Summaries v2](https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries) | Count a declaration once across all counties. Administrative decisions can lag an incident. Require a complete listing and consistent dates. |
| Geopolitics | Average of seven daily [Geopolitical Risk Index](https://www.matteoiacoviello.com/gpr.htm) values | Measures press attention. Dario Caldara and Matteo Iacoviello, “Measuring Geopolitical Risk,” 2022, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). MAD averages and ranks the values. |
| Energy | Signed four-week percent change in the [US on-highway diesel survey](https://www.eia.gov/petroleum/gasdiesel/) from the U.S. Energy Information Administration | Compare Monday prices in dollars per gallon. Divide the change by the earlier price. Require a base above one cent. The sample uses the December 15, 2026 release. |
| Health | Wednesday US inpatient bed occupancy from [CDC NHSN](https://data.cdc.gov/d/ua7e-t2fy) relative to its reference median | Require at least 80% hospital reporting. Only inpatient occupancy contributes to the score. |

The sample uses later snapshots collected December 19–21, 2026. Data health
shows receipt times or the Health snapshot date. [OpenFEMA terms](https://www.fema.gov/about/openfema/terms-conditions)
apply. The sample declaration listing was retrieved December 20 at 18:18:07 UTC.

This product uses the Federal Emergency Management Agency’s OpenFEMA API, but is not endorsed by FEMA. The Federal Government or FEMA cannot vouch for the data or analyses derived from these data after the data have been retrieved from the Agency's website(s).

## How a reading becomes a rank

Use the 156 weeks from January 2, 2023 through December 28, 2025.
Finance has 155 usable weeks, Hazards has 154 and Health has 129.
Each other area has 156. Require at least 104 valid weeks and at least two distinct values.

```text
rank = 100 × (weeks below the reading + 0.5 × weeks tied) / valid weeks
```

For example, if 135 of 150 values are below the reading and six tie,
the rank is 92. It is high. The rank describes position in a reference
set. It gives no probability of a future loss. Different readings can
both rank 100 when both exceed the previous maximum. Look at the native
units first. Energy can rank zero when diesel prices fell sharply.

For the original six areas, Area detail also compares the previous 156 weeks, excluding the observation
itself and omitting gaps. That comparison shows how a moving reference can
change the answer. The fixed reference decides the flag. The sample
has no ten-year severity estimate. Weekly changes on the public page use
the displayed values. Energy and Health changes use percentage points.

| Exact rank | Label |
| --- | --- |
| Below 85 | Below watch |
| At least 85 and below 90 | Watch |
| At least 90 | High |

Set the label before rounding. Eight KEV additions on October 19
ranked 89.74. That stays a watch. **Three high areas trigger a review.**
The threshold is an experiment. We have no evidence that it predicts a loss.
Several measures can respond to the same shock. A count cannot establish
independence, causation or exposure.

## Data revisions

A weekly brief identifies a week and a content revision. Compare the
same week at two Git revisions to see what changed. Health and Shipping
recompute on the local schedule. A changed series needs a review PR.
Revised hospital data can change a weekly vote. A trial edition keeps
its six original readings. Interim corrections retain earlier releases.

Finance uses reviewed snapshots. MAD does not track corrections to
the [Office of Financial Research Financial Stress Index](https://www.financialresearch.gov/financial-stress-index/)
automatically. Its correction for May 15, 18, 21 and 22, 2026 falls
outside both the 2023–25 reference and the eight October to December
editions. A correction inside a reference can change ranks for other
weeks even if their readings stay fixed. Review all affected results.

For Daily Pulse, MAD counts entries in the [CISA Known Exploited
Vulnerabilities Catalog](https://github.com/cisagov/kev-data)
under [CC0 1.0](https://github.com/cisagov/kev-data/blob/develop/LICENSE).
A later catalog can add, remove or redate entries. The revision log
retains the first receipt and each changed count within the window.
Equal counts can conceal a change in membership. The count cannot
tell a lender whether it uses an affected product. Check inventory,
name a decision owner and set a time to reassess the exposure.

## Coverage and missing data

For October 26 the [CSXT exclusion](docs/decisions/0006-validation-shadow.md)
leaves the rail mean unknown. Six areas reported and one was high.
The full count could be one or two. Neither reaches three. With two known
highs and one gap, the answer would be uncertain. Gaps break runs. Never
carry forward a value or treat a failed source as zero.

The first T7/1 release adds Health to eight historical editions.
Of 56 readings, 55 were available. Seven weeks were complete.
Cyber was high five times. Hazards, Geopolitics and Health were each
high once. On December 7, Cyber and Health were high together.
No week reached three highs.
We selected this window to show recent history. It is too short to
estimate typical rates. Later revisions can change a reconstructed week.

The [calendar](dashboards/index.html#history) starts on January 6, 2025,
the first Monday after January 1. A week without a public edition has
no high count. It breaks runs and weekly comparisons. A reviewed edition
with seven missing readings has a possible high count of zero through seven.
Only published editions enter the coverage totals.

The [source directory](dashboard-src/catalog.json) lists the original 65 entries and
three BTS shipping indicators and four Health sources. Weekly sources supply the seven measures.
Historical entries link to Shipping, disease reports or the earlier study. Candidates need more checks.
Evidence entries provide context. Link-only entries point to the provider.
We withhold sources on hold. These labels describe use in this dashboard.

For example, the Bureau of Transportation Statistics publishes information
about container ships and tankers. We link to its port dashboard. PortWatch
needs [coverage and rights checks](docs/validation/rights/portwatch.md).
Neither source can replace a missing rail observation. A reported port
call and a passage transit can describe the same ship.

## Container shipping

[Open Shipping](https://dullroar.github.io/mad-index/#shipping) to see the
Logistics comparisons. The [Bureau of Transportation Statistics](https://data.bts.gov/d/y5ut-ibwt)
released these [freight indicators](https://www.bts.gov/freight-indicators)
on December 15, 2026. MAD publishes its own percentile ranks and changes.
Only rail contributes a Logistics vote.

| Chart | What a higher rank means | Coverage since January 6, 2025 |
| --- | --- | --- |
| Ships waiting for berths | A larger queue of container ships. Los Angeles and Long Beach include drift and holding areas. | 89 snapshots through December 15, 2026 |
| Ships at anchor | More inbound container ships with anchored status. The total sums the East, Gulf and West coasts. | 89 snapshots through December 15, 2026 |
| Capacity of arriving ships | More vessel space in twenty-foot equivalent units. Cargo volume can differ. | 98 weeks through November 22, 2026 |

The US Maritime Administration supplies these statistics. Its queue
source includes the Marine Exchange of Southern California. Anchorage
uses IHS vessel tracking. Capacity uses the Customs and Border Protection
Vessel Management System. BTS warns that provisional figures can change.
The same ship can be in both counts. Never add them. A ship count gives
no duration. We link to the separate [berthing statistics](https://www.bts.gov/ports)
for port calls and time at berth.

Use the Monday week containing the BTS date. Compare each series with its
own eligible observations from January 2, 2023 through December 28, 2025.
Use the same half-tie formula as the seven areas. Omit the selected week
from its own reference. The reference contains 146 queue weeks, 148
anchorage weeks and 156 capacity weeks before that exclusion. Ranks
describe relative activity. They do not indicate the cause of a queue or
a loss of service.

For example, the national queue ranked 51.71 on December 15, 2026.
Los Angeles and Long Beach ranked 97.95 together. A local queue can be
unusually large even when the national queue is near its median.

## Health

Source: CDC. Original [NHSN data](https://data.cdc.gov/d/ua7e-t2fy)
are free. These links and MAD calculations imply no endorsement by
CDC, ATSDR, HHS or the U.S. Government.

[Open Health](https://dullroar.github.io/mad-index/#public-health).
The first release covers weeks ending January 11, 2025 through
December 12, 2026. Each Sunday to Saturday report appears under
the Monday it contains. A report can change after the week ends.
**Only national inpatient bed occupancy sets the Health flag.** It
measures use of hospital capacity across causes. The other six Health
measures can overlap and add no votes. The brief displays the difference
from the fixed reference median in percentage points. For example,
occupancy was 2.53 points above that median in the week of December 7.
The rank of 91.47 shows its position in the reference distribution.

**US hospital pressure.** MAD calculates ranks from the national
[CDC NHSN weekly hospital series](https://data.cdc.gov/d/ua7e-t2fy).
Compare Wednesday occupancy for inpatient and ICU beds separately.
Compare weekly new admissions per 100,000 for confirmed COVID-19 and flu
separately. Each measure must have at least 80% hospital reporting.
We chose this threshold to flag low participation. It cannot correct
for changes in the mix of hospitals. We show coverage even if we
withhold the rank. We use the same reference dates and tie rule as
Shipping. Exclude weeks that overlap voluntary reporting from May
through October 2024. The initial reference has 129 weeks per measure
before we remove the week under review. Ranks include all seasons.

**Disease reports.** MAD uses the [U.S. Disease Tracker](https://usdiseasetracker.org/)
from Johns Hopkins and partners. See the [repository](https://github.com/USDiseaseTracker/USDT),
[data documentation](https://github.com/USDiseaseTracker/USDT/blob/main/data/README.md)
and [MIT license](https://github.com/USDiseaseTracker/USDT/blob/main/LICENSE).
The offline page includes the license. Count each jurisdiction code with
a positive weekly case entry once per disease. Avoid double counting
across ages, regions and subtypes. Use confirmed measles entries.
Include probable cases for pertussis and invasive meningococcal disease.
Use only uploads after the reporting week. Flag negative corrections
separately. Leave a gap when no positive entry is available.

Direct reports and CDC NNDSS reports can use different dates. Missing
jurisdictions, reporting delays and corrections change the count. It
cannot tell us how many people became ill. WHO and ECDC notices are
separate links. Check the original authority before treating reports
as independent evidence.

## What the prospective test can tell us

The separate T6/1 study measures reporting reliability for its original
six sources. The T7/1 score uses those six readings plus the latest
reviewed CDC reading for the same week. A CDC revision can change the
public score. It cannot change what the study received by Friday.

The first observation starts February 22, 2027. Eight Friday cutoffs run
from March 5 through April 23 at 18:00 UTC. Use only eligible receipts in
hand by the cutoff. Preserve the first edition. Keep corrections separate.
The operational target is at least five areas reporting in at least seven
weeks. A missed Friday stays in the denominator. The trial tab distinguishes
scheduled dates, weeks awaiting review and reviewed results. Only the
historical example has a rolling comparison.

The two [earlier](plans/validation-shadow/plan.md)
[studies](plans/provisional-domains/plan.md) have their own eight Fridays.
Their January and February results cannot count toward this test.
See the [earlier sample](sample-dashboard.html), [resilience study](docs/validation/resilience.md),
[research record](docs/validation/source-research.md), [original plan](plans/archive/roadmap/PLAN.md)
and [project documentation](docs/README.md) for the background.

The public files supply weekly aggregates and analytical ranks. You can
rebuild the display from those inputs. Recomputing ranks from the original
feeds also requires the dated reference observations and permission to use
them. No provider archive or underlying market feed ships with the page.

## Source scope

The December 21 directory separates publisher jurisdiction, observation
region and shared inputs. Four votes describe US systems. They measure
rail, disaster declarations, diesel and hospital occupancy. CISA selects
known exploited vulnerabilities. That selection can reflect US priorities.
The catalog gives a review date, use and license evidence or an explicit
unknown. Retain credit and license with derived rows in each format.
Directory filters and the code license confer no data rights.

## Weekly context

RSV has no percentile. Compare only adjacent eligible admissions rates. A missing field leaves the four hospital ranks intact.

## History filters

Use the date range for the aligned calendar and choose an anchor area
(default Finance). Status selects anchor weeks for joint hits. Compare
with the other area's observation one week before, in the same week,
or one or two weeks later. Require both readings and both series in
any intervening week. Report the actual pair denominator. The selected
sample cannot estimate long-run frequency or causation. Local shipping
differences of at least 25 rank points use one complete dated panel.

## Review frequency

Count complete weeks separately from definite, possible and excluded
reviews with gaps. Report joint highs over paired observations. The
participation ratio is squared trace divided by trace of the squared
Spearman correlation matrix. Require 104 complete weeks with variation
in every area. Never weight votes with this diagnostic. No historical
summary is authorized in this release.

## Review a brief

Check missing reports, common causes, proximity to thresholds,
persistence, regional exposure and independent confirmation. Record
the owner role, decision time and leadership message privately.
Subscribe to [Atom](https://dullroar.github.io/mad-index/feed.xml)
or read the [latest brief](https://dullroar.github.io/mad-index/latest.json).
A changed revision under an existing week ID updates that week.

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

## Daily Pulse

Read the provisional banner, age, coverage and last good date together.
A clock before the last check or after expiry cannot confirm an alert.
An offline copy cannot know a later job outcome. Daily windows can
overlap. A partial week cannot establish a complete weekly rank.

## Reading a candidate change

More catalog entries can reflect reporting. A yield spread can move
in either direction as short rates change. Neither predicts default.
Earthquake counts include separate aftershocks. An impact estimate can
be withdrawn. A change in daily euro-area stress can mask a local move.
None of these candidates supplies a live reading here.
