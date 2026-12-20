# Decision 0001: Two-domain prototype scope

Status: accepted for prototype design, subject to source qualification and review
Date: 2026-12-19

series: MAD-experimental-2
required-domains: 2
cutoff: Friday 18:00 UTC

## Scope

Use one candidate indicator each for cyber threat pressure (`CYB-01`, CISA KEV) and financial stress (`FIN-01`, OFR global FSI). Qualification, rights and usable history remain open. This decision does not approve collection, publication or release. The two-domain result is experimental. It is a separate series from the proposed six-domain v1 basket and is not its production headline. See [repository boundary](../../plans/archive/prototype/records/repository.md), [SPEC sections 2, 4 and 5](../../plans/archive/roadmap/SPEC.md) and [PLAN section 3](../../plans/archive/roadmap/PLAN.md).

## Clock and vintages

An ISO observation week starts Monday at 00:00 UTC inclusive and ends the next Monday at 00:00 UTC exclusive. Label it with the ISO week and calendar dates. The edition cutoff is the Friday after that completed week at 18:00 UTC. Use only information available by the cutoff for an as-published vintage. Preserve the cutoff on retries. Keep observation, source publication, revision and first-seen times distinct. When source publication time is absent, first-seen time is a conservative availability floor. Label a reconstruction from later data retrospective; do not claim it was known at the cutoff. Preserve the original edition and issue revisions separately.

## Reference and calculation

Use complete ISO weeks starting on or after 2023-01-02 and ending on or before 2025-12-29 UTC, as in SPEC section 5.1. Freeze a manifest with eligible weeks, exclusions and reasons, source hashes and method version. Each indicator requires at least 104 eligible weeks and variation. Investigate clustered or stress-related gaps. Synthetic shorter references are test-only.

Keep source values at full available precision. Compare KEV counts as exact integers and FSI values as exact decimal values from the source, without binary floating point or pre-ranking rounding. Source contracts must record the canonical representation and verify it against qualified inputs. Calculate the empirical midrank for an eligible weekly value x and reference B of n values:

`P = 100 * (count(b < x) + 0.5 * count(b == x)) / n`

Exclude missing and invalid reference weeks. Ties share a rank. Values below all reference values score 0; values above all score 100. Use exact rational or decimal arithmetic for ranks and weights. Each domain score equals its indicator percentile. The complete experimental score is `(D_CYB + D_FIN) / 2`; each domain has equal weight.

## Completeness and display

Both domains must be eligible under the same method vintage. Missing, invalid, stale or restricted input cannot become zero, be carried forward or cause weight redistribution. A verified zero is distinct from a failed retrieval. If either domain is missing, show `MAD-experimental-2 = NA`, coverage and reasons. For available score sum S and k missing domains, show arithmetic bounds `S / 2` and `(S + 100 * k) / 2`. These are not confidence intervals.

Example: CYB is 60 and FIN is missing. The score is `NA`, coverage is `1/2`, and bounds are 30 to 80. Do not present 60 as the full score.

Show eligible raw values and units, percentiles, baseline median and range, coverage, source and vintage limitations. Show `max_domain` as maximum observed when incomplete and `breadth` as the number of eligible domains at or above 90, with coverage. Show `concurrence_flag` as `N/A` for this two-domain experiment. Round displayed score integers once, half up; calculate thresholds using unrounded values. Show same-version changes only for comparable complete editions. A four-week mean needs four consecutive complete comparable weeks. Show gaps; do not interpolate. A percentile is not a probability or a forecast.

## Change control

Review and version changes to roster, reference, clock, transformations, precision, weights, flags or release semantics. Assess their effect on comparable results, provide migration notes and preserve original editions. Do not splice this series into a six-domain series. Source-specific eligibility, historical rights and publication decisions remain for qualification and owner review.
