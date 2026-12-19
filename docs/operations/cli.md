# Local prototype CLI

From the repository root, make the source package available before running the examples. In Bash:

```bash
export PYTHONPATH=src
```

In PowerShell:

```powershell
$env:PYTHONPATH = 'src'
```

Use `python -m mad_index validate-config` to validate the default method and registry. The CLI performs no automatic network access. `collect --source cisa_kev` checks the registry and denies the current unapproved future retrieval. An authorized transport must be integrated separately.

Create a JSON manifest outside the repository. Pin each authorized retained snapshot by source, Store retrieval ID, SHA-256 and snapshot mode. Copy the method hash from `validate-config`. Set a Monday week, its following Friday 18:00 UTC cutoff, explicit vintage and UTC evaluation time. KEV coverage is a separately attested inclusive start and exclusive end, not inferred from entries. For example, use these fields, replacing hashes and IDs with verified local records:

```json
{"version":1,"config_sha256":"<method-sha256>","week_start":"2026-12-07","cutoff":"2026-12-18T18:00:00Z","vintage":"retrospective","evaluated_at":"2026-12-20T00:00:00Z","inputs":{"cisa_kev":{"retrieval_id":1,"sha256":"<kev-sha256>","snapshot_mode":"current"},"ofr_fsi":{"retrieval_id":3,"sha256":"<ofr-sha256>","snapshot_mode":"current"}},"reference_inputs":{"cisa_kev":{"retrieval_id":1,"sha256":"<kev-sha256>","snapshot_mode":"current"},"ofr_fsi":{"retrieval_id":3,"sha256":"<ofr-sha256>","snapshot_mode":"current"}},"kev_coverage_start":"2023-01-02","kev_coverage_end":"2026-12-18","reference_coverage_start":"2023-01-02","reference_coverage_end":"2026-12-18","history_weeks":13,"correction":null}
```

Use external paths for all inputs and outputs. For example:

```text
python -m mad_index normalize --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
python -m mad_index build-baseline --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
python -m mad_index score --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
python -m mad_index render --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
python -m mad_index replay --offline --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
```

Each stage recomputes from pinned inputs. Normalize writes normalized records, build-baseline writes reference manifests, and score writes its score artifact in a manifest-addressed staging area. Render writes the complete release in an atomic directory operation. `validate-release` and `replay --offline` recompute and compare all release bytes. No command pulls source data. Keep reference pins and reference coverage fixed across editions. An edition input may be null, or may pin a failed receipt with a null hash; it remains missing. The release ID binds canonical manifest, reference, registry and code hashes. To record a correction, set `correction` to an object with `supersedes` and `reason`; the prior release must exist, pass hash checks and match method, week and vintage. Keep both releases.

If a process stops during a write, retry the same command. A completed destination is accepted only if all expected bytes match. Orphan `.staging-*` directories do not block a retry; an operator can remove them after confirming that no writer is active. A conflicting destination is an error and is not overwritten. Status paths must not overlap inputs, blob storage or artifact directories.

Exit codes: 0 complete; 2 incomplete; 3 invalid input or mismatched release; 4 storage or access failure. `--status` writes a local status artifact outside the release. A retrospective reference is not an as-of history. An as-of edition excludes a snapshot first seen after each week's cutoff. `history_weeks` chooses one through 13 weeks. Do not publish local outputs without a separate rights and release decision.
