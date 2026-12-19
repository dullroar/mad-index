---
gist: "Read me when: you are qualifying the remaining MAD domains or implementing the local expanded experimental basket."
---

# Six-domain expansion

Follow [decision 0004](../../docs/decisions/0004-six-domain-expansion.md), [SPEC](../../SPEC.md), [goal](goal.md) and [prior acceptance](../incremental/records/i12.md). The original [completion plan](../completion/plan.md) remains pending at m2-07. Work in disjoint branches. Review each source before approval. Select any distinct narrower proxy through reviewed contract, with no implicit substitution.

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [s01](steps/s01.md) | IODA BGP monitoring and event semantics | None | Worker |
| [s02](steps/s02.md) | Official logistics data, PortWatch and STB alternative | None | Worker |
| [s03](steps/s03.md) | UCDP GED and ACLED alternatives | None | Worker |
| [s04](steps/s04.md) | NET qualification | s01 | Operator |
| [s05](steps/s05.md) | LOG qualification | s02 | Operator |
| [s06](steps/s06.md) | GEO qualification | s03 | Operator |
| [s07](steps/s07.md) | Freeze the qualified experimental basket and implementation graph | s04, s05, s06 | Operator |

Run the three initial documentation reviews in disjoint worktrees. Use at most three worker jobs for independent reviews. Operator collection is limited to reviewed sources and bounds. A refused or unsuccessful qualification gets a documented disposition and does not halt independent source work. Do not approve a method until qualified evidence supports its precise roster. Add exact implementation steps after the contract decision, following the incremental plan's successful path for registry, strict method and schema, source adapters, normalized weekly calculations, reference/scoring, report, versioned manifest and independent replay. Preserve original two- and three-domain outputs and code-dependent release identities. Run the full level where shared changes require it and at the final plan head. Record external data receipt hashes only by permitted evidence, no raw data in Git.

## Preflight

Run `python3 scripts/build_indexes.py --check`, `python3 scripts/plan_preflight.py plans/six-domain-expansion --notes` and `python3 scripts/check_context.py` before work and after graph changes. Gates use Bash and synthetic tests. A missing required test or an unresolved source is never a success marker.
