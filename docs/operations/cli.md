# Local prototype CLI

Use `python -m mad_index validate-config` to validate the default method and registry. The CLI performs no automatic network access. `collect --source cisa_kev` checks the registry and denies the current unapproved future retrieval. An authorized transport must be integrated separately.

Create a JSON manifest outside the repository. Pin each authorized retained snapshot by source, Store retrieval ID, SHA-256 and snapshot mode. Copy the method hash from `validate-config`. Set a Monday week, its following Friday 18:00 UTC cutoff, explicit vintage and UTC evaluation time. KEV coverage is a separately attested inclusive start and exclusive end, not inferred from entries. For example, use these fields, replacing hashes and IDs with verified local records:

```json
{"version":1,"config_sha256":"<method-sha256>","week_start":"2026-12-07","cutoff":"2026-12-18T18:00:00Z","vintage":"retrospective","evaluated_at":"2026-12-20T00:00:00Z","inputs":{"cisa_kev":{"retrieval_id":1,"sha256":"<kev-sha256>","snapshot_mode":"current"},"ofr_fsi":{"retrieval_id":3,"sha256":"<ofr-sha256>","snapshot_mode":"current"}},"kev_coverage_start":"2023-01-02","kev_coverage_end":"2026-12-18","correction":null}
```

Use external paths for all inputs and outputs. For example:

```text
python -m mad_index score --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
python -m mad_index replay --offline --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
```

`normalize`, `build-baseline`, `score` and `render` each recompute the complete offline pipeline and write the same immutable release artifact set. `validate-release` recomputes and compares it. `replay --offline` does the same. No command pulls source data. The release ID binds canonical manifest and reference hashes; reference manifests, JSON, CSV, Markdown and hashes remain local. An existing artifact must match byte for byte. To record a correction, set `correction` to an object with `supersedes` and `reason`; retain the previous release. The operator must verify that the named prior release exists and that the reason is appropriate.

Exit codes: 0 complete; 2 incomplete; 3 invalid input or mismatched release; 4 storage or access failure. `--status` writes a local status artifact. A retrospective reference is not an as-of history. An as-of edition excludes a snapshot first seen after its cutoff. The current implementation emits no optional trend history. Do not publish local outputs without a separate rights and release decision.
