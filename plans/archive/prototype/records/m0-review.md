# M0 review decision

approved-on: 2026-12-19
scope: MAD-experimental-2
local-replay: approved

Role: orchestrator and arbiter acting as delegated operator under the repository owner's instruction to continue and do the bounded probes. Accept M0 evidence for the local two-domain prototype implementation only. The [source qualification assessment](../../../../docs/validation/source-qualification.md) recommends proceeding under the reviewed convention. The [repository boundary](repository.md) and [scope decision](../../../../docs/decisions/0001-prototype-scope.md) remain in effect.

## Review of measured evidence

- Independently rechecked all three retained blob SHA-256 values against the [probe record](probes.md) and verified read-only storage. Separate retrieval records and the operator's structural diagnostics are retained outside Git. The samples support local KEV and OFR adapter work.
- KEV is a complete recent catalog plus an earlier official mirror snapshot, with the documented differences and limitations. The retrospective reference has 156 weeks with nonconstant counts. The mirror starts in 2025 and does not establish earlier as-of history.
- OFR exposes the published index CSV with unique dated rows and finite values. Under the declared NYSE cash-equity session convention, the reference has 155 complete nonconstant weeks. The missing 2024-02-14 session excludes its week. Preserve the 31 additional closure-date observations in evidence and exclude them from the trading-session arithmetic mean. Early closes are included; full scheduled and exceptional closures are excluded. This independently sourced calendar implements the expected trading-day rule in SPEC section 4.2. OFR's broader holiday convention remains unresolved. Record sensitivity in future validation and review/version a method amendment if additional evidence warrants it. Do not change the calendar based on results.
- Both sources satisfy the local reference-count requirement of 104 eligible varied weeks for a retrospective calculation. They do not prove historical as-of availability. The recent probe was captured after the observation edition cutoff; first-seen and publication times remain separate. Use retrospective vintage labels or incomplete output when as-of evidence is missing.
- Reviewed the [KEV contract](../../../../sources/contracts/cisa_kev.md), [OFR contract](../../../../sources/contracts/ofr_fsi.md) and [registry](../../../../sources/registry.yaml). The permission function permits retention, transformation and replay for the two approved local sources and denies retrieval, examples, redistribution and aggregate publication for both. The other four candidates deny all uses. A later request requires a separate reviewed decision. Only synthetic fixtures are approved in Git.
- Rechecked the [storage policy](../../../../docs/operations/storage.md) and retained evidence. Keep the three immutable blobs and metadata for M1 local replay, recheck hashes before use, review retention again at M1, and dispose when rights or the approved purpose end. No raw evidence or private paths in Git.
- The M0-08 focused gate passed all 12 tests, and the full Linux level ran 125 tests with zero failures and one pre-existing history-dependent skip. The M0-10 focused gate, range secret check and pinned context checks passed. The [event catalog](../../../../docs/validation/event-catalog.md) predeclares the independent case and controls without holdout results.

## Decision

Proceed to M1. Implement the deterministic offline prototype with the frozen two-domain roster, original cutoff, exact rational ranking, explicit data quality, retained source hashes and manifest. No new live retrieval, recurring collection, publication, redistribution, dashboard, forecast or deployment is approved. Do not treat the retrospective reference as validated predictive evidence or as the six-domain index. Apply M1 gates and review independent replay before considering any next plan.
