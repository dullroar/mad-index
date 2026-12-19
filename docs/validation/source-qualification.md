# M0 source qualification assessment

Date: 2026-12-19

CISA KEV: eligible
OFR FSI: eligible
replay: local retrospective replay of the three retained probe snapshots, subject to M0 review and M1 implementation
recommendation: proceed

Eligibility and the recommendation are limited to local retrospective prototype development from the recorded inputs. They do not approve routine collection, publication, redistribution or a historical as-of claim. Formal M0 review must independently check the evidence and record acceptance. No score is calculated here. See the [probe record](../../plans/archive/prototype/records/probes.md), [registry](../../sources/registry.yaml), [KEV contract](../../sources/contracts/cisa_kev.md), [OFR contract](../../sources/contracts/ofr_fsi.md), and [event catalog](event-catalog.md).

## Two-domain evidence and gaps

| Source | Local qualification | Remaining limits |
| --- | --- | --- |
| CISA KEV | The operator approved local retention, transformation and replay. Two JSON samples have validated required fields, unique IDs and counts. The latest supports 156 nonconstant retrospective reference weeks. The [review](rights/kev.md) describes CC0 and third-party exclusions. | The 2025 mirror snapshot and latest snapshot do not prove all past releases, corrections or cutoff availability. Verify changes and keep originals. A failed or incomplete catalog is NA, not zero. |
| OFR FSI | The operator approved local retention, transformation and replay of the published OFR-computed index with credit. The sampled ten-column CSV contains finite numeric values and unique dated records. The contract uses the signed global column and exact decimal values. | The latest revised file is retrospective. It contains 748 of 749 expected NYSE sessions: 2024-02-14 is missing. Exclude that week; 155 complete nonconstant weeks remain under the proposed calendar. The file also contains 31 rows on full NYSE closures. Preserve and audit those rows. |

The arbiter accepted the NYSE cash-equity session convention for this local retrospective prototype on 2026-12-19. Scheduled and exceptional full-day closures are excluded from the mean; early closes are sessions. Preserve and audit all 31 closure-date rows. OFR's broader holiday convention remains unresolved; the rows do not establish OFR's intent. SPEC section 4.2 requires expected trading-day observations and a calendar. Record sensitivity to the calendar and review and version a future amendment if new evidence warrants a different rule. Formal M0 review independently checks this evidence and decision. Source dates and later HTTP modification times do not prove historical cutoff availability. Both feeds need independently evidenced vintages for as-of claims.

## Other candidates

All four remain candidates, with no probe or sample, and are excluded from this experiment. Rights, history, volume, cost and replay are not established.

| Source | Principal blocker |
| --- | --- |
| [IODA](rights/ioda.md) | No qualified fixed country roster or healthy monitored-hours denominator; interval semantics and applicable use rights need review. |
| [GDACS](rights/gdacs.md) | First qualifying alert publication times, complete event and episode history, comparable classifications and downstream rights remain unverified. |
| [PortWatch](rights/portwatch.md) | Comparable worldwide daily port-call aggregate, telemetry coverage and third-party rights are unverified. |
| [ACLED](rights/acled.md) | Account, license, AI use, geographic coverage, retention and publication conditions require resolution. |

## Storage, volume, cost and replay

The bounded probe recorded three HTTP 200 responses: 2,001,245 and 1,088,734 bytes for KEV and 519,692 bytes for OFR, totaling 3,609,671 bytes before metadata and filesystem overhead. These are actual captured bytes, not a forecast for full vintage history. Their retrieval timestamps span one second; that is not a measured end-to-end duration or a future backfill estimate. The record gives no monetary cost; unknown is not zero. Additional archive requests, storage growth, bandwidth, labor and cost are unestimated and require a separate authorized plan. No other source was retrieved.

Keep each permitted blob immutable in external source-separated content-addressed storage with separate timestamped retrieval records and hashes. Review retention at M0 and M1 and dispose when no longer permitted. Use synthetic fixtures; source-derived fixtures and public aggregates remain unapproved. A future offline replay must pin source hashes, method and calendar, retain originals and revisions, and report missing or incomplete inputs. The route is permitted locally but has not yet been implemented or independently reproduced.

## Verification and decisions

The M0-08 focused gate passed 12 tests with no skips. The reported Linux full gate passed 125 tests with one preexisting historical template skip; that skip is not a pass for the skipped test. M0-07 recorded nine synthetic diagnostics. These checks do not establish production adapter correctness or an as-of history. M1 still owes adapter, cutoff, missingness, revision and deterministic replay tests.

M0 review must independently review the calendar decision, retained evidence and local rights, and accept or reject progression. Review access limits before any further request. Publication and routine collection require separate decisions. The [predeclared event catalog](event-catalog.md) is an independent usefulness check, not an ingestion test or predictive validation. Its holdout remains unseen.
