---
gist: "Read me when: you are qualifying the remaining MAD domains or implementing the local expanded experimental basket."
---

# Six-domain expansion

Archived after completion on 2026-12-19. Step front matter and the fixed source registry retain the original execution paths. For an evidence path beginning `plans/six-domain-expansion/`, use the corresponding file under `plans/archive/six-domain-expansion/`.

Follow [decision 0004](../../../docs/decisions/0004-six-domain-expansion.md), [SPEC](../roadmap/SPEC.md), [goal](goal.md) and [prior acceptance](../incremental/records/i12.md). The original [completion plan](../../completion/plan.md) remains pending at m2-07. Work in disjoint branches. Review each source before approval. Select any distinct narrower proxy through reviewed contract, with no implicit substitution.

| Step | Result | Depends on | Executor |
| --- | --- | --- | --- |
| [s01](steps/s01.md) | IODA BGP monitoring and event semantics | None | Worker |
| [s02](steps/s02.md) | Official logistics data, PortWatch and STB alternative | None | Worker |
| [s03](steps/s03.md) | UCDP GED and ACLED alternatives | None | Worker |
| [s04](steps/s04.md) | NET qualification | s01 | Operator |
| [s05](steps/s05.md) | LOG qualification | s02 | Operator |
| [s06](steps/s06.md) | GEO qualification | s03 | Operator |
| [s07](steps/s07.md) | Freeze the qualified experimental basket and implementation graph | s04, s05, s06 | Operator |
| [s08](steps/s08.md) | Typed weekly evidence and page bundle | s05, s06 | Operator |
| [s09](steps/s09.md) | STB adapter | s05, s08 | Worker |
| [s10](steps/s10.md) | UCDP adapter | s06, s08 | Worker |
| [s11](steps/s11.md) | Qualified network adapter | s04, s08 | Worker |
| [s12](steps/s12.md) | Six-domain method and registry | s07 | Worker |
| [s13](steps/s13.md) | Normalization and weekly evidence | s09, s10, s11, s12 | Worker |
| [s15](steps/s15.md) | Strict reference and scoring | s13 | Worker |
| [s16](steps/s16.md) | Versioned six-domain reports | s13 | Worker |
| [s17](steps/s17.md) | Versioned offline CLI and replay | s15, s16 | Worker |
| [s14](steps/s14.md) | Local real-data acceptance and replay | s17 | Operator |

Run the three initial documentation reviews in disjoint worktrees. Use at most three worker jobs for independent reviews. Operator collection is limited to reviewed sources and bounds. A refused or unsuccessful qualification gets a documented disposition and does not halt independent source work. Do not approve a method until qualified evidence supports its precise roster. Source contracts that already qualified can proceed to isolated adapters while the last qualification runs. The full method requires s07 approval. Use the implementation steps, following the incremental plan's successful path for registry, strict method and schema, source adapters, normalized weekly calculations, reference/scoring, report, versioned manifest and independent replay. Preserve original two- and three-domain outputs and code-dependent release identities. Run the full level where shared changes require it and at the final plan head. Record external data receipt hashes only by permitted evidence, no raw data in Git.

## Preflight

Run `python3 scripts/build_indexes.py --check`, `python3 scripts/plan_preflight.py plans/six-domain-expansion --notes` and `python3 scripts/check_context.py` before work and after graph changes. Gates use Bash and synthetic tests. A missing required test or an unresolved source is never a success marker.
