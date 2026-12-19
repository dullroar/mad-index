# CISA KEV rights and history review

metric: CYB-01
reviewed-on: 2026-12-19
probe: blocked
evidence: CISA publisher documentation and mirror commit metadata linked below; no feed or sample retrieved.

Disposition: candidate. The source license supports reuse, but project collection and publication require separate operator decisions. This review does not authorize a probe, routine collection or release.

## Publisher evidence

- [CISA KEV mirror README: formats, update schedule, usage and licensing](https://github.com/cisagov/kev-data#readme), reviewed 2026-12-19: CISA identifies cisa.gov as canonical and its GitHub repository as a mirror. It provides JSON, CSV and a JSON schema. Updates typically occur on weekdays during US Eastern business hours when entries change; the mirror normally follows the canonical source within minutes. This is an expectation, not evidence of a particular historical cutoff.
- [CISA mirror license](https://github.com/cisagov/kev-data/blob/develop/LICENSE), reviewed 2026-12-19: CISA distributes the KEV database under CC0 1.0. Third-party linked material has separate terms. The license does not authorize CISA logo or DHS seal use or imply endorsement. Record attribution and source/version for traceability.
- [Initial repository commit](https://github.com/cisagov/kev-data/commit/deef18897567a50bee65b8abed8b7c198499eff4) and [initial data commit](https://github.com/cisagov/kev-data/commit/2dd57cfafb7bfc237b22d9cb0749fe44923d8c3f): GitHub commit metadata dates both 2025-01-27. The mirror cannot establish 2023-2024 as-of snapshots from its own earlier history. CISA states its Git history aids change tracking and that the catalog lacks an easily accessible inline revision log. Commit availability and coverage after the initial commit still require verification; a mirror timestamp is not automatically the canonical publication time.
- [CISA 2021 BOD 22-01 fact sheet](https://www.cisa.gov/sites/default/files/publications/Reducing_the_Significant_Risk_of_Known_Exploited_Vulnerabilities_20211103.pdf): the catalog began as a living list and CISA planned regular updates. Its existence since 2021 does not prove surviving dated snapshots or completeness for every historical cutoff.

## Data and access

The intended official JSON endpoint is `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json`; the mirror identifies its JSON and [schema](https://github.com/cisagov/kev-data/blob/develop/known_exploited_vulnerabilities_schema.json). The planned unit is a distinct `cveID` with `dateAdded` in the completed week. It measures CISA catalog additions, not exploitation dates, attack counts, global coverage or harm. CISA curates entries under its criteria; changes in detection, reporting or policy may affect the series. Geographic coverage and observation bias need qualification.

Public documentation describes public files; no account or credential requirement was established for these files. Exact rate limits, successful response behavior, sample schema, completeness, date precision and publication lag remain unverified. No feed was accessed in this review. Verify unique IDs, additions versus revisions, removals, corrected `dateAdded` values and backfills from permitted snapshots; do not infer their absence from the present file. Preserve original and revised vintages separately.

## Rights and project decisions

| Use | Source-rights assessment | Project disposition |
| --- | --- | --- |
| Retrieval and bounded probe | CC0 applies to KEV database; respect access limits and third-party links. | Blocked pending explicit operator authorization and bounded request plan. |
| Local retention | CC0 supports copying KEV data. | Pending approved storage and retention policy. |
| Transformation | CC0 supports modification of the database. | Pending source qualification and reviewed method. |
| Aggregate publication | CC0 supports reuse; do not imply endorsement or use protected marks. | Blocked pending separate publication decision and release review. |
| Examples | CC0 supports KEV-derived examples; third-party linked content has separate terms. | Pending fixture review and project approval; synthetic fixtures are available. |
| Redistribution | CC0 supports redistribution of KEV database content, not linked third-party content. | Blocked pending explicit release approval and provenance review. |
| Replay | CC0 supports copying and reuse of KEV data. | Pending permitted retained snapshots, manifest, operator decision and evidence of historical availability. |

## Qualification and history gaps

The official mirror has an initial data commit on 2025-01-27. It offers potential 2025-2026 revisions, not proof that every release or cutoff was captured. No official pre-2025 archive has been established here. For 2023-2024, present-day `dateAdded` values can support only a labeled retrospective reconstruction unless independently qualified historical vintages prove availability. Do not infer historical knowledge from an event date or a later mirror commit.

After operator approval, a bounded recent snapshot probe should verify HTTP behavior, schema, count, unique IDs and a recorded retrieval time. A separately bounded older mirror snapshot should verify an actual commit, bytes, fields and provenance; compare eligible revisions and dates without treating a later snapshot as a historical as-of record. A few snapshots cannot establish full historical coverage. Record hashes, source timestamps and failures under the storage policy.

Go for CYB-01 only after source and retention rights, authorized probes, valid schema and uniqueness, history/vintage strategy, corrections and backfills, baseline completeness and review are established. If as-of history is not available, retain a clearly labeled retrospective mode or incomplete result. Do not silently substitute an archive.
