# Daily Pulse and publication

This is a proposed design for [Phase 2](plan.md). Daily Pulse is a
provisional watch. A reviewed T7/1 edition is the only weekly result.

## What a reader sees

1. **What changed since the last comparable observation?** Show the UTC
   window, age, native change, scope and a fixed-rule summary. Name an
   alert, its source and its reason. Keep 30 calendar days of validated
   aggregates initially. Show a 14-day trend and gaps. Reassess 120 days
   after measuring page size, load time and publisher limits.
2. **What do we know about this week?** Give all seven areas a row.
   Report partial counts as partial. For example, three additions by
   Tuesday cannot be compared to a full week of additions. A later
   revision can also lower a count. Never call a daily rank a weekly High.
   If h areas have a High on complete, eligible weekly inputs and
   m areas lack complete inputs, show the range h through h + m. Label the range conditional on those
   inputs holding. With none complete show “0 of 7 complete” and no
   prediction. Do not alert on a possible review merely because of gaps.
3. **Can I trust the latest reading?** Show source, footprint, expected
   release, observation through date, issue time when known, first
   successful receipt, latest published observation and revision. Name
   any shortfall. Give the prior good date separately. Never carry it
   into an empty slot. Distinguish a missed run from a failed feed and
   a successful check with no new release.

### Calendar and thresholds

- Daily observations and trailing seven calendar days use separate
  series IDs and reference pools. Use complete UTC days or an explicit
  provider calendar. Require all expected sessions. For a count, require
  complete coverage. Use a comparable daily or overlapping seven-day
  reference entirely within the 2023–25 window. Report the sample size
  and ties. Overlapping windows are dependent. Require at least 104
  distinct eligible Monday weeks of history, variation, a source-specific
  completeness test and an approved comparison before publishing a rank.
  Otherwise show only eligible unranked context. Store no raw levels
  from daily providers.
- Compare like windows one and seven calendar days apart. Label business
  session comparisons explicitly. For GPR respect the weekly release.
  For OFR use its actual session lag. Do not manufacture daily timestamps
  for rail, diesel, hospital or shipping reports.
- For a first release use a new confirmed PAGER Orange or Red product
  and a completed Kp interval at least 7 as candidate event rules.
  Neither implies local impact. For a series with an approved
  upper-tail concern, test a crossing from below 95 to at least 95 on
  adjacent eligible observations. Require a [direction review](direction.md)
  for every rule. Do not apply this threshold to neutral activity, source
  coverage, lower-tail concerns or two-sided measures.
  Show ties and flag repeat crossings separately. A gap gives unknown
  onset. Freeze each rule and test revision and retraction behavior
  before enabling it. Do not present these as emergency notifications.
- Use an immutable key of series, window, method and initial vintage.
  Append a correction linked to that key. Show the previous and new
  derived values and dates. Highlight a band change or shift of at least
  two rank points. Keep original weekly inputs, including trial rows,
  intact. Expose only validated revision metadata. A digest alone cannot
  reconstruct discarded provider bytes.

## Two publication paths

| Writer | Allowed change |
| --- | --- |
| Hosted Daily Pulse | Only daily.json on a dedicated daily-data branch after checks |
| Hosted Health and Shipping | PR against main for monitor.json and corresponding static outputs |
| Interim import | PR for interim.json and affected outputs |
| Local trial publisher | PR to append trial.json after sealed checks and regenerate affected outputs |
| Website publisher | Mirror the verified merged weekly page to the existing website path |

The hosted job can collect approved open and non-commercial feeds.
Each derived row must carry its license and attribution reference through
every display, feed, download and print path. Keep the terms available
offline. A source must permit automated use and the specific transformation.
Neither a CDC revision nor a complete daily window can cross into a weekly
vote without the reviewed path.

Use a data-only branch with one file at `dashboard-src/daily.json`.
No code, workflows, raw files or credentials belong there. Keep a
validated empty daily fixture on main for the reproducible weekly build.
Build the three canonical Pages outputs from the reviewed main code,
reviewed weekly inputs and a validated daily file at an exact revision.
Only the Pages artifact adds the automatic daily observations. Include
both revisions. Link the weekly-only mirror to the canonical Daily Pulse.
Show the date and a clear unavailable state on an offline copy without
daily observations. Never overwrite the merged weekly snapshot from
the daily job.

On a daily run, validate and build before advancing the data ref. Use
a fast-forward guarded by the expected head. On a weekly merge, check
the tracked weekly build first, then include the latest compatible
validated daily revision. Serialize both through one Pages deployment
path. Recheck both heads and rebuild if either moved. Do not depend on
a second workflow firing from a token push. A failed deployment leaves
the prior public artifact intact. Detect a difference between data head
and deployed revision and retry the deployment even on a no-change run.

## Schedule and recovery

Use 13:30 and 22:30 UTC and manual dispatch on the trusted default branch.
These are target start times. [GitHub documents possible delays, dropped
jobs and inactive schedules](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
Report the last successful scheduled check separately from the latest
changed snapshot. Use run history for checks that do not alter data.
Set source-specific due times and grace periods with the rights decision.
Show age and expiry even on a static copy. A failed run cannot update
a published page. Test an external check of the last run and a manual
restart. Do not generate empty commits to keep a schedule alive.

1. Validate pinned terms before acquisition. Request only approved URLs.
   Use conditional requests where supported. Verify an unchanged response
   against a prior validated version. Allow for newly complete windows
   even when the provider file has not changed. A license change stops
   the affected route. Withhold affected publication pending review.
   For other source errors keep independent successes and record the
   failure. Do not invent a fresh observation date.
2. Collect in a read-only job with no study access. Use memory or
   disposable runner storage. Do not upload provider files, response
   bodies or private logs. Transfer only validated aggregate candidates.
   Revalidate them in the publication job. Use pinned actions, minimal
   repository permissions, a size cap and an exact path allowlist.
3. Serialize weekly proposals. Respect any existing refresh PR.
   On a moved base, re-read and rebuild. Do not overwrite a review,
   force-push, auto-merge or publish an unreviewed branch. Coalesce
   unchanged results. If a missed run leaves a gap, recover only
   from authorized dated evidence. Otherwise record a gap. Show
   review lag separately from feed lag.
4. Verify workflow permissions and the trigger with a real authorized
   rehearsal. [GitHub token rules](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)
   can require approval for PR checks. Require successful checks on
   the exact head. A PR alone does not establish successful publication.
5. Keep the current local monitor active until the hosted rehearsal
   passes. Then remove its duplicate monitor submission role, preserve
   approved external replay archives and leave the trial collector and
   website mirror under local control. Keep the existing local STOP
   behavior. Add an independent hosted stop. A local file cannot stop
   Actions. To recover, disable the schedule, reconcile open PRs and
   restore the last reviewed public publisher before resuming one writer.
