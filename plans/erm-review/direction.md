# Does higher mean worse?

**No general rule supports that conclusion.** A percentile answers
“Where does this reading fall in its own history?” A manager also
needs to know what increased, why it could matter and whose exposure
is at stake. Keep these questions separate.

The [current design](../../DESIGN.md#what-each-area-measures) says a
higher reading has the same direction in every row. That holds for
the ranking calculation within one fixed comparison set. A larger
input cannot lower its midrank. Ties and the ceiling can hide changes.
It does not follow that every increase implies more harm. Two equal
percentiles in different areas do not imply equal impact.

## Seven weekly votes

These are interpretations of the [current measures](../../SPEC.md#measures).
They do not revise a vote.

| Area | What a larger input means | What needs checking before escalation |
| --- | --- | --- |
| Finance | Greater stress on the OFR global index. A move from −2 to −1 is an increase. | Which component and region moved? A global change can miss or offset a local one. Check actual funding exposure. |
| Cyber | More distinct entries added to the KEV catalog. | A batch can reflect reporting practice. Check timing, vendors and affected systems. One relevant addition may matter more than twelve unrelated ones. |
| Logistics | Longer mean rail terminal dwell across four carriers. | This is closer to a delay measure. Verify the carrier, traffic mix and route. Short dwell can coexist with a collapse in volume. |
| Hazards | More distinct US disaster declarations by declaration date. | Check the incident dates, footprint and severity. One widespread disaster can exceed many local ones. Zero declarations can coexist with an active emergency. |
| Geopolitics | A larger mean of the news-based GPR measure. | Check threat versus act coverage and independent event evidence. More coverage need not mean more events. |
| Energy | A larger **signed four-week percentage change** in diesel price. A smaller decline also ranks higher. | Rising prices can pressure buyers. Falling prices can pressure producers or signal a change in demand. Neither the price level nor the cause follows from the rank. |
| Health | Higher inpatient occupancy. The displayed value is the difference from the reference median. | At comparable capacity and participation, this suggests less spare capacity. Check reporting, season and changes in available beds. The rank cannot show patient outcomes. |

**A concrete counterexample.** In the [week of December 7](../../dashboard-src/weeks.json)
diesel was down 13.73% over four weeks. Its published rank was 0.00.
That is an extreme downward move. It adds no High to the current
upward-change rule. The same week had 12 Cyber additions at 99.04
and an inpatient rank of 91.47 with 80.04% reporting. These are
three different facts. Calling the first safe and the others dangerous
would go beyond the evidence.

## Other panels

| Reading | Interpretation to display |
| --- | --- |
| Ships waiting or at anchor | More ships in that state. Check arrivals and waiting time. The groups can overlap. |
| Arriving container capacity | More vessel space. Show activity with neutral colors. Capacity alone cannot establish delay, cargo moved or lost service. |
| ICU occupancy and admissions | Greater utilization or a higher admission rate in the reporting population. Show season and coverage. Keep RSV unranked. |
| Jurisdictions with positive reports | Wider observed reporting reach. Participation can change. Never label it national incidence. |
| Hospital reporting share | Greater participation. A decline is the quality concern. It must never raise a stress count. |
| Earlier Kp comparison | More hours above a geomagnetic threshold. Service loss requires separate evidence. Keep the earlier roster separate. |
| Shipping through a passage, inventory or reserve | A shortfall may matter. Check rerouting, season, demand and independent measurement coverage first. |
| Rates, currency or price moves | Either direction can matter. Keep the signed movement beside an optional magnitude comparison. Name the exposed party. |

## Proposed display and verification

Use this sentence in the Brief and exports.

> High means the reading ranks at least 90 against its own history.
> Three highs prompt a review. Check the measure and your exposure
> before judging the impact.

1. Require a plain-language interpretation for each series in its
   public definition. Record the native unit, transformation, time
   window, reference, intended concern, applicable tail (upper, lower,
   either or neither), role (vote, context or data quality), limits and
   one counterexample. Keep the current scoring rule separate from
   the proposed concern. Do not infer direction from the field name.
2. Label the existing flag **High rank**. Use “rose” and “fell” for
   movement. Reserve warnings for named conditions. A low rank is not
   an all-clear. Do not use a red arrow for increasing reporting share
   or arriving capacity. Include the same interpretation in accessible
   text, tooltips, exports and alert payloads.
3. Present Tail Stress as **upper-tail concentration** with its coverage
   bounds. It discards the lower half of each distribution. A high count,
   top-three mean or co-occurrence is a reason to inspect the inputs.
   None measures severity, independence or expected loss.
4. In synthetic tests hold the reference and coverage fixed. Check
   increasing inputs, ties, negative values, a gap, a near-threshold
   result, two equally large moves in opposite directions and neutral
   activity. For two-sided context, rank absolute changes against
   comparable absolute changes. Do not just invert a percentile. A lower
   tail alert also needs a named mechanism and a validated denominator.
   Do not apply a generic upward crossing alert to all Daily Pulse feeds.
5. Before a future method change, specify the outcome, expected sign,
   affected population and timing. Compare increases and decreases with
   independent cases and comparison periods. Report reversals, misses
   and uncertain results. Treat association in the reference period as
   descriptive. Require prospective evidence for predictive claims.
