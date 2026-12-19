# CISA KEV source contract: CYB-01

Source ID: `cisa_kev`. Publisher: CISA. Version: prototype 1, 2026-12-19. Owner: prototype operator. Review before M0 acceptance and M1 implementation. Evidence: [bounded probes](../../plans/archive/prototype/records/probes.md), [rights review](../../docs/validation/rights/kev.md), [CISA mirror](https://github.com/cisagov/kev-data). The canonical JSON is `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json`. The official mirror preserves commit-addressed JSON from 2025-01-27. Access and rate limits require review before any further request.

## Meaning and scope

Count distinct CVEs added to CISA's curated catalog by recorded `dateAdded`, not exploitation date, incident count, harm or worldwide incidence. CISA selection and reporting change over time. No geographic denominator is claimed. The unit is a distinct CVE per completed ISO week. Count is an exact nonnegative integer; higher means more catalog additions.

## Fields and validation

Require an object with `title`, `catalogVersion`, `dateReleased`, `count`, and `vulnerabilities`. Require a nonempty list of records with unique syntactically valid `cveID` and canonical ISO calendar `dateAdded`; count must equal list length. Validate release timestamp as an offset-aware UTC instant. Preserve catalog version, source URL, retrieval timestamp, release timestamp, byte hash and adapter version. A complete catalog can contain zero additions in a week; an empty catalog, malformed response, duplicate IDs or count mismatch is invalid, not zero. The current catalog includes `forensicTriage`; it is optional for earlier archives. Allow unrelated optional fields without assuming that every version has them. Changes to required structure block scoring.

## Timing, aggregation and provenance

Use Monday 00:00 UTC inclusive through next Monday exclusive; compare the `dateAdded` UTC calendar date. Deduplicate by ID, never count a field edit as a new CVE. Detect changed dates, removals and backfills between snapshots; retain originals and record correction reasons where known. An edition cutoff is the following Friday 18:00 UTC. Use a snapshot only if its availability by cutoff is evidenced. If no source publication time proves it, use first-seen time as a conservative floor. A later retrieval alone cannot prove cutoff availability. A missing, stale, incomplete or invalid snapshot gives `NA`, with reason, never zero. Provisional inputs require explicit qualification and labeling.

The 2026-12-19 probe found a complete latest catalog and an official 2025-01-27 mirror commit, not full archive coverage. The current catalog can support a **retrospective** 2023-2025 reference only. Do not label pre-2025 as-of results without separate evidence. The tested pair found no changed dates among common IDs but does not prove no historical corrections or removals. Record excluded weeks, counts, baseline eligibility and snapshot hashes. Require at least 104 eligible nonconstant baseline weeks.

## Rights and operational checks

CISA's [CC0 notice](https://github.com/cisagov/kev-data/blob/develop/LICENSE) applies to the database, not third-party links or marks. The bounded historical retrieval is complete. The probe record approves local retention, transformation and replay for this experiment. New retrieval remains denied in the registry pending review. Public release, redistribution and source-derived fixtures are not approved; use synthetic fixtures. Preserve immutable permitted blobs outside Git and append a separate retrieval record for every request. No routine collection is authorized by the bounded probe. Verify schema, malformed, partial, empty, failed, duplicate, date correction, cutoff, true-zero and late-revision cases before adapter acceptance.
