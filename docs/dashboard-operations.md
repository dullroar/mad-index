# Updating the weekly dashboard

GitHub Pages is the sole publication target. Keep the three weekly
artifacts in MAD. Do not submit a website PR or change the old copy.

## When a collector changes

1. Review the source terms, coverage and definition. If observations
   change, regenerate the approved weekly aggregates and review the
   numbers, captions, highlights and screenshots together. Keep historical
   rows in `weeks.json` and reviewed Friday editions in
   `trial.json`. Do not add rows for weeks without an edition. Set `through`
   in `sources.json` to the last calendar Sunday reviewed. Check each source
   against `catalog.json`. A directory entry grants no collection rights.
2. Run the following commands on the MAD work branch.

```sh
python3 scripts/dashboard.py
python3 scripts/dashboard.py --check
python3 -m unittest discover -s tests -p 'test_dashboard*.py'
```

3. Review the [inputs](../dashboard-src/) and [output](../dashboards/).
   Open the page locally. Test dates across
   years, rank and status filters, shipping, missing rail, the earlier
   study, the Friday calendar and feedback links.
4. Include the rebuilt page in the PR. The context job runs a snapshot
   test on every PR. The page identifies the public source revision with a
   digest of collector code, scripts, source contracts, operations and
   methodology files. Any such change invalidates stale output. This
   checks the build. It cannot certify new measurements or source rights.
5. A merge to main publishes the verified HTML, latest.json and feed.xml to GitHub Pages.
   The Pages workflow adds provisional records only when enabled.

## Review a correction

Compare the source issue date with the receipt and affected observation
dates. Identify all affected weeks, reference pools and dependent
comparisons. Preserve the original release. Show the old and new values,
ranks, threshold decisions and cause in the review PR. Keep the original
trial receipts and sealed result unchanged. Use the stable week ID and
compare the content revision in the feed before and after the merge.
Do not infer an original publication date from a later download.
See [revision limits](../DESIGN.md#data-revisions).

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

The [weekly workflow](../.github/workflows/dashboard-weekly.yml) checks
[Health](../DESIGN.md#health) and [Shipping](../DESIGN.md#container-shipping)
at 13:30 and 22:30 UTC. It runs independently of Daily Pulse. Follow
the [approved terms, credits and request limits](validation/rights/erm-public.md#hosted-weekly-review).
It uses the CDC national series, the U.S.
Disease Tracker data file and the BTS freight export from the Bureau
of Transportation Statistics and Maritime Administration. The December 21
review covers derived analysis only. Credit Johns Hopkins, its partners
and the reporting jurisdictions. Check the CDC and BTS public domain
identifiers and the tracker license on each run. Keep the MIT notice and cite the [U.S. Disease Tracker repository](https://github.com/USDiseaseTracker/USDT)
and [dataset documentation](https://github.com/USDiseaseTracker/USDT/blob/main/data/README.md).
Source: CDC. [NHSN data](https://data.cdc.gov/d/ua7e-t2fy) are free.
Use of CDC data and links implies no endorsement by CDC, ATSDR, HHS
or the U.S. Government.
Do not collect from the international links or other port dashboards.

Keep the earlier downloads and receipts in the local operator archive.
To replay an earlier release, use its matching checkout and archive.
Hosted checks discard the raw responses. A hash can identify a file
but cannot reconstruct it. Use the aggregate diff to review a later
change and the tracked inputs to reproduce the render.

```sh
python scripts/dashboard_monitor.py /path/to/monitor-archive
```

The [collector](../scripts/dashboard_monitor.py) rebuilds the comparisons
for complete weeks. Keep the first BTS release for replay. Check revisions
in the proposed monitor file. Review missing dates, source changes or
license failures in Actions. Check the warnings in `collect` for the
feed, stage and error type or HTTP status. A terms failure blocks the proposal.
On `UnexpectedTrackerSource`, check the source labels and case definitions
in the approved Tracker file. On December 23, 2026, the file included
`CDC_MEASLES` before the [data dictionary](https://github.com/USDiseaseTracker/USDT/blob/main/data/data_dictionary.csv)
listed it. Use the [reviewed rules](../DESIGN.md#health).
Keep the last reviewed data for a failed source. Other valid updates can still go to review. Unchanged
results keep their snapshot date.

Stage the reviewed dashboard scripts, including the daily, slices and
reference modules, bts_shipping.py and dashboard-src outside the study.
Verify the file manifest and the exact merged three-file render.
Set `MAD_TRIAL_SEAL` in the local
launcher from the previously approved digest. Do not trust a seal taken
from an unverified file at run time. Use the operator's signed-in GitHub
CLI session and the existing local study directory. Do not place tokens
or personal paths in source control.

```sh
python scripts/dashboard_publish.py --pilot /path/to/active-study
```

This command reads GitHub. The local trial publisher uses `--submit`
to propose changes after the cutoff. Keep `--archive` off while the
hosted monitor owns collection. Never run both collectors together.
For the trial, the publisher reads only original editions after the cutoff, verifies
the sealed dates, reference, selected receipts and rank calculation,
and permits only the six named aggregates. It marks missing weeks after
the scheduled check. It refuses changes to published weeks. Review
corrections separately. No raw records, credentials, machine details,
private input files or full receipt logs are part of a refresh PR.

From the first trial Friday the local publication check runs daily
at 12:45 and 18:15 Mountain time on
the signed-in host. Daily acquisition and Friday refresh are inputs
to a single Friday edition. They cannot change the public observation
before the cutoff. The two earlier studies use other rosters. Their
calendar counts advance with UTC time and make no claim of successful
collection. No changes mean no PR. An open refresh PR defers further
proposals for MAD until a later check.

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
18 upcoming weeks and daily retention before activation. Check Pages
links in the offline file. Never restore a publisher with website access.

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
PR. Verify freshness in run history and the published window.
The [source decision](validation/rights/erm-public.md#approved-scope)
defines the one daily grant and the separate weekly grants.

## Hosted rehearsal and recovery

Keep the local trial and its STOP checks separate. The two public
workflows have independent activation controls and a shared stop.

1. Obtain separate operator approval for each endpoint, budget, terms
   digest, units, calendar, scope, allowed derivation and delay. Review
   a code change to register only those adapters. Check the source matrix.
   Rehearse in isolation with read-only credentials. Check the empty,
   data-only daily-data branch and restrict its writers. Its only file
   is dashboard-src/daily.json. Never check out or run code from it.
2. Check the repository controls before authorizing activation.
   MAD_REFRESH_ACTIVE must equal true for daily pulls and data writes.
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
5. Leave MAD_WEEKLY_MODE unset to disable weekly checks. Set it to
   `preview` for a manual read-only check on main. Check all sources.
   Verify that the proposal job skipped. Before scheduling hosted
   collection, remove the local archive argument and verify the trial launcher.
   Keep default token permissions read-only. Enable the repository
   option for Actions to create and approve PRs. Only the proposal job
   needs write access. Set MAD_WEEKLY_MODE to `review` for scheduled
   proposals. The workflow never approves or merges. A failed source
   keeps its reviewed data. Check the health job even if a PR opens.
   Approve pending CI runs on a bot PR after inspecting the changes.
   Check the exact head, review the aggregate diff and verify all
   three Pages files after merge. A preview does not prove this path.
6. On a rights change, stop the affected publication and review prior
   output. To roll back, stop hosted jobs, reconcile proposals, restore
   the reviewed weekly build and last permitted data through review,
   verify offline replay and resume one approved writer. Record both
   deployment and collection lag. Do not infer a live check from CI.

## Publication paths

After a stop, clear MAD_WEEKLY_MODE and set MAD_REFRESH_ACTIVE to false. Check the reviewed
weekly build and all pending PRs. Clear MAD_REFRESH_STOP only after
review. Dispatch the Pages workflow on main to restore the weekly
files without reading daily-data. Compare all three live responses
with the tracked bytes. Recheck rights and branch ownership before
resuming the daily writer. Keep local STOP independent.
