# What the current release supports

Checked on 2026-12-21 at `bd922082c45618fb123c07b5379bdf3057167d02`.
Use this revision when reproducing the examples. Later CDC snapshots can
change historical public scores.

## Reproduce the weekly examples

Read [the eight rows](../../dashboard-src/weeks.json) and join the
[inpatient series](../../dashboard-src/monitor.json) by Monday with
[the existing timeline](../../scripts/dashboard.py). Use the band stored
with each rank. Never count a calendar placeholder. Apply the proposed
Tail Stress formula in [step 02](steps/02-weekly.md) to the displayed ranks.

| Monday | Observation | Test this behavior |
| --- | --- | --- |
| 2026-10-19 | Cyber 89.74 | One Watch. Never round into High. |
| 2026-10-26 | Rail absent. One known High. | One or two highs. Tail Stress spans 36.14 to 52.30. Break the rail run. |
| 2026-11-16 | Finance 63.23 fixed, 90.26 rolling | Flag +27.03 and a band change. Finance keeps its fixed band. |
| 2026-11-23 | Inpatient rank 3.10 between 74.42 and 89.15 | Show holiday context. The dates cannot establish a cause. |
| 2026-12-07 | Cyber and Health high. Zero watches. Inpatient reporting 80.04%. | Tail Stress 48.70. Warn about coverage. Health still votes. |
| 2026-12-14 | No edition | No high count or stress score. Never show seven calm areas. |

Cyber is high in five of eight editions. Seven editions have all seven
readings. None has three highs. Eight selected weeks cannot estimate the
usual frequency of a review. No public table supplies all 156 reference
rows. The [older experiment](../../docs/validation/resilience.md) uses
different definitions and withholds some areas.

## Why RSV needs a separate calculation

The [monitor](../../scripts/dashboard_monitor.py) already requests both
RSV fields. Offline replay of the approved hospital snapshot matched
all four published hospital series. The input digest matched the
hospital entry in monitor.json. For each national Saturday, use the
Monday five days earlier. Keep the fixed reference dates, remove the
voluntary period as the collector does and require an admissions rate
and at least 80% reporting for that measure.

| Eligible RSV weeks | 2023 | 2024 | 2025 | Total |
| --- | ---: | ---: | ---: | ---: |
| Before self-exclusion | 0 | 8 | 52 | 60 |

The four current measures each have 129. The [rank function](../../scripts/bts_shipping.py)
needs 104 after exclusion. The monitor validator requires at least 105
before exclusion. Adding RSV to the shared ranked roster would reject
a good hospital refresh. Keep its calculation separate. A later release
cannot extend a fixed reference window without a new method decision.

## Where the proposed changes meet existing code

- [OFR](../../src/mad_index/collect/ofr.py) validates five category
  and three region fields but returns only the global index.
  [GPR](../../scripts/provisional_gpr.py) names both daily columns
  `GPRD_ACT` and `GPRD_THREAT`. The [sample](../../scripts/resilience_dashboard.py)
  already breaks vendor ties. None of these facts grants reuse of a new field.
- The CDC request selects USA only. A state panel needs another acquisition
  decision. A source can report daily observations in a weekly release.
- [The public tests](../../tests/test_dashboard_public.py) allow exactly
  one output. [Pages](../../.github/workflows/dashboard-pages.yml) copies
  only HTML. The [publisher](../../scripts/dashboard_publish.py) checks a
  fixed path list, a 500,000-byte read limit and an exact rebuild. Adding
  files or changing public inputs requires changes at all three boundaries.
- [Current operations](../../docs/dashboard-operations.md) already permit
  reviewed Health and Shipping updates before the trial. The local job
  also mirrors the merged page. Move ownership once and test both writers.
- The [catalog](../../dashboard-src/catalog.json) has 72 entries and eight
  holds. Only four of the five retirement decisions are catalog holds.
  ACLED appears in [source research](../../docs/validation/source-research.md)
  and the [withheld M2 decision](../completion/records/m2-07.md).
  Preserve that decision and the [rights record](../../docs/validation/rights/acled.md).

## Check rank direction on published readings

Use the same eight editions and Health join as above. Compare every
unordered pair of observed weeks within each area. The six areas with
eight readings each give 28 pairs each. Rail gives 21. Of 189 pairs,
11 have equal displayed readings. In the 178 remaining pairs a larger
reading never has a lower fixed rank. Six pairs have different readings
but equal displayed ranks. The diesel changes of −10.34%, −13.00% and
−13.73% all rank 0.00. Keep the native numbers visible.

This checks ordering at public precision only. The sample contains no
independent measure of harm. See the [direction review](direction.md).
