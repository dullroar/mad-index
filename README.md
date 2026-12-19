# Mutually Assured Disruption Index (MAD)

How unusual was last week's stress across interconnected systems? How many
systems showed stress at the same time? MAD proposes to compare weekly
observations with a fixed historical reference and show the underlying evidence.

**Status — prototype v0.1.** The offline M0 and M1 prototype is implemented.
There are no published scores, forecasts or alerts.

The first experiment, `MAD-experimental-2`, compares additions to the
CISA Known Exploited Vulnerabilities catalog with the OFR Financial Stress
Index. If either source lacks reliable data, the combined score stays
unavailable. The proposed six-domain series has separate acceptance criteria.

## Start here

- [Specification](SPEC.md) defines the indicators, scoring rules and limits.
- [Original implementation plan](PLAN.md) records the reasoning and roadmap through M6.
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
