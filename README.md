# Mutually Assured Disruption Index (MAD)

**[Sample dashboard](sample-dashboard.html)** · Download the HTML file and
open it in a browser. Select a highlighted rank to read a short note for
that week and domain. Try March 16 for three separate explanations.
The sample shows 49 weeks of Cyber, Hazard and GEO data. It gives bounds
for the full index because three other ranks are withheld.

How unusual was last week's stress across interconnected systems? How many
systems showed stress at the same time? MAD proposes to compare weekly
observations with a fixed historical reference and show the underlying evidence.

**Status ? local six-domain retrospective experiment.** The offline prototype,
three-domain experiment and MAD-experimental-6 candidate are implemented.

MAD-experimental-6 uses equal weights across CISA KEV (cyber), OFR FSI
(finance), GFZ Kp (geomagnetic hazard), IODA five-country BGP visibility
(network), STB four-carrier rail dwell (logistics), and UCDP GED weekly-contained
records (geopolitical). Each source has an independently reviewed contract and
a fixed 2023-2025 development reference. The headline requires all six eligible
domain percentiles. Partial editions retain arithmetic bounds and observed
concurrence evidence.

The [six-domain acceptance record](plans/archive/six-domain-expansion/records/s14.md)
documents verified local complete, partial and historical-cutoff editions and
offline replay. The [source inventory](docs/validation/source-research.md)
retains the original IODA outage, GDACS, PortWatch and ACLED research.
Prospective availability, validation and the public v1 release criteria remain
open.

A separate [provisional-domain comparison](plans/provisional-domains/records/p02.md)
uses GFZ nowcasts and the daily Caldara–Iacoviello Geopolitical Risk Index.
It produced complete six-domain scores for 44 of 49 retrospectively evaluated
2026 weeks. UCDP Candidate supplies a monthly violence-event cross-check.
The [dated GPR audit](plans/provisional-domains/records/p05.md) records revisions
and independently evidenced source availability. The
[companion shadow plan](plans/provisional-domains/plan.md) covers the eight
prospective cutoff windows needed for further qualification.

The [source resilience study](docs/validation/resilience.md) replays all 49
provisional weeks. It separates loss of coverage from evidence of disruption.
The companion report compares service incidents, domestic flights and new
critical CVEs with the original measures. It preserves every score and bound.

## Start here

- [Specification](SPEC.md) defines the indicators, scoring rules and limits.
- [Original implementation plan](PLAN.md) records the reasoning and roadmap through M6.
- [Six-domain expansion plan](plans/archive/six-domain-expansion/plan.md) records the accepted local candidate.
- [Completion plan](plans/completion/plan.md) covers M2 through M6. Read the
  [Ralph Looper goal](plans/completion/goal.md) before starting a step.
- [Archived prototype plan](plans/archive/prototype/plan.md) records M0 and M1.

Public access covers this repository. Data collection, redistribution,
scheduled runs and release of an index need separate review and permission.

## Layout

| Path | Purpose |
| --- | --- |
| [AGENTS.md](./AGENTS.md) | Rules for agents. `CLAUDE.md` points to it. |
| [REVIEW.md](./REVIEW.md) | Rules for automated code review. |
| [docs/](./docs/README.md) | Documents for humans. |
| [memory/](./memory/AGENTS.md) | Facts for agents. One file for each fact. |
| [plans/](./plans/AGENTS.md) | Work plans, run by agents. |
| [scripts/](./scripts/AGENTS.md) | Scripts for agents and CI. |
| [Dockerfile](Dockerfile) | Ubuntu shell environment. |

## Checks

```bash
python3 scripts/build_indexes.py --check
python3 scripts/plan_preflight.py plans/completion --notes
python3 scripts/check_context.py
```

These checks validate the repository and the plan. They do not run any steps.
See [Ralph Looper](docs/ralph-looper.md) for the execution process.

## License

The [MIT license](LICENSE) covers the project. Third-party data remains
subject to each provider's terms.

## Acknowledgement

The repository uses [repo-template](https://github.com/dullroar/repo-template),
which credits [Ponytail](https://github.com/DietrichGebert/ponytail).
