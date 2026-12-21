# Public activation review

activation: pending
reviewed-on: 2026-12-21

The owner authorized Step 12. The [source decisions](sources.md)
cover the bounded rehearsal and daily grant.
Follow the [recovery procedure](../../../docs/dashboard-operations.md#hosted-rehearsal-and-recovery).

## Weekly baseline

[PR 17](https://github.com/dullroar/mad-index/pull/17) merged at
18:11:43 UTC. At 18:22 UTC the [page](https://dullroar.github.io/mad-index/),
[JSON](https://dullroar.github.io/mad-index/latest.json) and
[Atom feed](https://dullroar.github.io/mad-index/feed.xml) each returned
HTTP 200. All bytes matched the offline build of
[the merge](https://github.com/dullroar/mad-index/commit/bc76d6ce356d7ebb9793c844cb8629c5eae57929).
Last-Modified was 18:12:19 UTC, 36 seconds after merge.
This measures the weekly artifact timestamp. First public availability
and daily collection and publication delays are unknown.

The public publisher ran in read-only mode against the merged files.
It identified one HTML change in the [website copy](https://github.com/dullroar/website/blob/b12bbeb7146e6f8234bac13b84df4d1319004dc6/site/dashboards/index.html).
The copy had 24,995 bytes. The reviewed page had 198,901 bytes.
The owner then retired website publication. Leave that copy alone.

## Isolated recovery checks

All 28 trial, public publisher, refresh and daily tests passed in a
clean export of the merge. STOP blocked publication. A synthetic trial
append updated the public files and then the mirror in memory only.
A size check with ten Interim weeks, eight trial weeks and 30 synthetic
daily observations produced 298,961 bytes of HTML, 43,145 bytes of JSON
and 206,457 bytes of Atom. Each file was below 500,000 bytes.

A simulated missed 22:30 UTC run left the prior receipt unchanged.
The next observation had no change estimate across missing windows.
A changed license stopped the request before data retrieval. The data
ref received no further write. Rebuilding with the daily path off
restored all three weekly files byte for byte in isolation.

## Authorized rehearsal

The [reviewed routes](sources.md) passed the bounded read-only check.
No weekly series changed. No review PR was due. The daily release
was more than 70 hours old at collection. The observation clock
starts at window close. Check expiry separately from receipt.

## Open checks

The operator retained local weekly PRs and withdrew the website
target. Hosted weekly verification remains pending. Do not change
[repository PR permissions](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository).
Verify the new public publisher, restricted data branch, daily release,
unchanged repeat, schedule, separate delay measurements and recovery.
Wait for the first real weekly change. Check the exact head, checkout,
required jobs and all three merged Pages outputs. The activation gate
returned 1 at the pending marker on 2026-12-21. Offline checks alone
cannot complete it.
