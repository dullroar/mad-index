# Updating the weekly dashboard

The public source lives in MAD. The website serves a copy of one
self-contained HTML file. The website has no dashboard build step.
Keep its home page under the site owner's control.

## When a collector changes

1. Review the source terms, coverage and definition. If observations
   change, regenerate the approved weekly aggregates and review the
   numbers, captions, highlights and screenshots together. Keep historical
   rows in `weeks.json` and reviewed Friday editions in
   `trial.json`. Do not add rows for weeks without an edition. Set `through`
   in `sources.json` to the last calendar Sunday reviewed. Check each source
   against `catalog.json`. A directory entry grants no collection rights.
2. Run the following commands with the website checkout on a work branch.
   Omit the website argument for a MAD-only check.

```sh
python scripts/dashboard.py --website /path/to/website
python scripts/dashboard.py --check --website /path/to/website
python -m unittest discover -s tests -p 'test_dashboard*.py'
```

3. Review the changes to [the public inputs](../dashboard-src/),
   [the output](../dashboards/index.html) and the website copy in
   `site/dashboards/index.html`. Open the page locally. Test dates across
   years, rank and status filters, shipping, missing rail, the earlier
   study, the Friday calendar and feedback links.
4. Include the rebuilt page in the PR. The context job runs a snapshot
   test on every PR. The page identifies the public source revision with a
   digest of collector code, scripts, source contracts, operations and
   methodology files. Any such change invalidates stale output. This
   checks the build. It cannot certify new measurements or source rights.
5. A merge to main publishes the verified HTML, latest.json and feed.xml to GitHub Pages.
   The local publisher checks the website default branch against the
   merged page. If the copy differs, it opens a website PR. Website
   deployment follows the normal site process. Leave site navigation alone.

## Reproduce the shipping analysis

The December 21, 2026 review covers analysis and publication of derived
ranks from the December 15 [BTS freight release](https://data.bts.gov/d/y5ut-ibwt).
BTS identifies the file as a US Government public domain work. The
[CSV export](https://data.bts.gov/api/v3/views/y5ut-ibwt/export.csv?accessType=DOWNLOAD)
can change. Use the retained file for an exact replay. Its SHA-256 is
`9828ea32cb08308a46d0ea5a1aba63817e3021876adac3d820b619dacce4896b`.

```sh
python3 scripts/bts_shipping.py /path/to/reviewed.csv --check
python3 scripts/dashboard.py --check
```

The [offline calculation](../scripts/bts_shipping.py) checks the digest
before reading the CSV. Omit `--check` to regenerate only the derived
shipping file. Keep the export outside Git. Review the definitions,
license, dates, coverage and revisions before changing the pin. Check
the [method](../DESIGN.md#container-shipping) and rebuild the dashboard.
The scheduled comparison excludes vessel records
and the separate weekly port calls and berth times dashboard.

## Scheduled publication

The T7/1 dashboard adds one Health vote for each edition. Verify the
inpatient rank, percentage points from the median, band and reporting
share. A missing or withheld observation leaves the Health cell empty.
Rebuild all seven votes on a revised CDC report. Keep the separate
T6/1 study seal, original six observations and reliability counts intact.

The dashboard review task checks [Health](../DESIGN.md#health) and
[Shipping](../DESIGN.md#container-shipping) at both daily runs, including
before the first Friday. It uses the CDC national series, the U.S.
Disease Tracker data file and the BTS freight export. The December 21
review covers derived analysis only. Check the CDC and BTS public domain
identifiers and the tracker license on each run. Keep the MIT notice.
Do not collect from the international links or other port dashboards.

Keep downloads by SHA-256 and a receipt log in the operator archive.
Replay all three files without network access with this command.

```sh
python scripts/dashboard_monitor.py /path/to/monitor-archive
```

The [collector](../scripts/dashboard_monitor.py) rebuilds the comparisons
for complete weeks. Keep the first BTS release for replay. Check revisions
in the proposed monitor file. Review missing dates, source changes or
license failures in the operator log. Keep the last reviewed data for
a failed source. Other valid updates can still go to review. Unchanged
results keep their snapshot date.

Use a reviewed copy of `dashboard.py`, `dashboard_publish.py`,
`dashboard_trial.py`, `dashboard_monitor.py`, `bts_shipping.py` and
`dashboard-src` outside the study. Set `MAD_TRIAL_SEAL` in the local
launcher from the previously approved digest. Do not trust a seal taken
from an unverified file at run time. Use the operator's signed-in GitHub
CLI session and the existing local study directory. Do not place tokens
or personal paths in source control.

```sh
python scripts/dashboard_publish.py --pilot /path/to/active-study --archive /path/to/monitor-archive
```

The command writes the local archive. GitHub access is read-only by default. The installed operator job uses
`--submit` to propose changes for review. It never merges them.
For the trial, the publisher reads only original editions after the cutoff, verifies
the sealed dates, reference, selected receipts and rank calculation,
and permits only the six named aggregates. It marks missing weeks after
the scheduled check. It refuses changes to published weeks. Review
corrections separately. No raw records, credentials, machine details,
private input files or full receipt logs are part of either PR.

The publication check runs daily at 12:45 and 18:15 Mountain time on
the signed-in host. Daily acquisition and Friday refresh are inputs
to a single Friday edition. They cannot change the public observation
before the cutoff. The two earlier studies use other rosters. Their
calendar counts advance with UTC time and make no claim of successful
collection. No changes mean no PR. An open refresh PR defers further
proposals for that repo until a later check.

Stop the job on a rights change. A STOP file in the study directory
also stops the publisher. After a page redesign, update the reviewed
local publisher before adding trial results. Include all files under
`dashboard-src`, including `catalog.json`, `monitor.json`, `shipping.json` and `comparison.json`. Check the
pinned render against the merged HTML before activating the new publisher.
Keep the collection runtime and its seal unchanged. A changed template,
unexpected fields, a changed study seal or a failed GitHub request
requires review. Use the local task history and publisher log.
Never run unreviewed PR code with access to study files or credentials.

## Weekly context

Keep slices.json empty until an independent field and vintage review authorizes each digest. Remove or re-review a dependent slice before a snapshot change. See [withheld fields](validation/rights/erm-fields.md). Additional endpoints require qualification.

## Upgrade the public publisher

After merge, stage the reviewed public code and inputs separately from
the sealed trial. Run the three-file check and compare an offline build.
Run a read-only check with STOP, then test with synthetic trial rows
in isolation. Keep the previous version available for rollback.
Only the approved operator can switch jobs. A stale file or an output
of 500,000 bytes or more stops publication. Recheck size with all
18 upcoming weeks and daily retention before activation. The site
mirror still receives HTML alone. Subscription links go to Pages.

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

## Provisional data

Keep daily.json empty on main. Only a validated separate payload can
supply the combined Pages build. Never copy that payload into a weekly
PR or the website mirror. Verify freshness in run history as well as
the published observation window. No hosted route is approved.

## Source boundaries

[Hosted decisions](validation/rights/erm-public.md) withhold all new
requests. Local approved updates still retain replay bytes. For a
future hosted review use an explicit allowlist, memory-only processing
and independent terms checks before data. A permission failure stops
that route. Never publish a failed measurement as zero. SEC, NOAA and
EPSS need separate approved contracts before adapter work.

## Hosted rehearsal and recovery

The hosted refresh is disabled. No hosted collector is registered.
Do not change the pinned runtime. Keep the existing local monitor,
trial, STOP file and website mirror under their present ownership.

1. Obtain separate operator approval for each endpoint, budget, terms
   digest, units, calendar, scope, allowed derivation and delay. Review
   a code change to register only those adapters. Check the source matrix.
   Rehearse in isolation with read-only credentials. Check the empty,
   data-only daily-data branch and restrict its writers. Its only file
   is dashboard-src/daily.json. Never check out or run code from it.
2. Check the repository controls before authorizing activation.
   MAD_REFRESH_ACTIVE must equal true for collection and data writes.
   MAD_REFRESH_STOP set to true stops hosted refresh and Pages. Cancel
   running jobs too. The local STOP file cannot stop a hosted job.
   The main branch remains the only code owner for manual runs.
3. Check the 13:30 and 22:30 UTC targets against actual run times.
   Check the last successful scheduled run independently of a data
   change. A delayed start, failure and missed run differ. Use Actions
   history and the last published window. Never backdate a receipt.
4. Verify the aggregate handoff. Cap each JSON payload at 85,000
   bytes before base64 encoding. Only the daily writer advances its
   data ref. Compare the expected parent, exact tree, contents and
   fast-forward result. A competing update stops the run. Rebuild
   on the current main and data heads after any conflict. Verify that
   all three canonical files match. The next run retries a missing or
   stale deployment without an empty commit.
5. Review monitor changes in a PR with checks on the exact head.
   Confirm the first real weekly change and the HTML-only site copy.
   Only then transfer monitor responsibility. Leave the trial and
   website under local control. Never have two active monitor writers.
6. On a rights change, stop the affected publication and review prior
   output. To roll back, stop hosted jobs, reconcile proposals, restore
   the reviewed weekly build and last permitted data through review,
   verify offline replay and resume one approved writer. Record both
   deployment and collection lag. Do not infer a live check from CI.

## Publication paths

The merged weekly page and website mirror use reviewed inputs only.
The optional combined Pages build identifies the code and daily data
revisions. New daily data can never change the weekly brief. Hosted
refresh remains disabled pending a separately approved rehearsal.
