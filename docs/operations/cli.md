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

## Three-domain local experiment

Use the approved method, schema and registry together. The defaults still select the original two-domain method. The following paths select the separate three-domain contract:

```bash
python -m mad_index validate-config --method methodology/experimental-3.yaml --schema methodology/experimental-3.schema.json --registry sources/experimental-3.yaml
python -m mad_index render --method methodology/experimental-3.yaml --schema methodology/experimental-3.schema.json --registry sources/experimental-3.yaml --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
python -m mad_index replay --offline --method methodology/experimental-3.yaml --schema methodology/experimental-3.schema.json --registry sources/experimental-3.yaml --manifest MANIFEST --blobs BLOB_DIR --history HISTORY_DB --output RELEASE_DIR --status STATUS_JSON
```

Use these three options with `normalize`, `build-baseline`, `score` and `validate-release` too. Version 2 has the same fields as the version 1 example, but `version` is 2 and both `inputs` and `reference_inputs` contain exactly `cisa_kev`, `ofr_fsi` and `gfz_kp`. Each pin has the same `retrieval_id`, `sha256` and `snapshot_mode` fields; edition and reference pins are independent. A null pin is missing. A failed receipt has a null hash. Pin the three-domain method hash and the original authorized receipt times. Version 1 remains exclusive to the original method.

The Kp reference must establish complete definitive three-hour slots. A complete week has 56 valid slots. Kp at least 7 contributes three hours per slot. The result is geomagnetic hazard context, not observed disruption. GFZ as-of values remain unqualified and are reported missing even if a receipt predates the cutoff. Identity and report schema version 2 distinguish this edition from the original. Corrections require the same manifest version, method, week, vintage and reference pins. No command collects data or authorizes publication.

## Six-domain local experiment

Select the [six-domain contract](../decisions/0005-expanded-basket.md)
with all three options. Use the same options for each stage.

```bash
python -m mad_index validate-config --method methodology/experimental-6.yaml --schema methodology/experimental-6.schema.json --registry sources/experimental-6.yaml
```

Set `version` to 3. Both pin maps must contain exactly `cisa_kev`, `ofr_fsi`,
`gfz_kp`, `ioda_bgp`, `stb_rail` and `ucdp_ged`. The last three require
`archive` mode for every supplied pin. They and GFZ are unavailable for
`as-of` scoring. Missing inputs leave bounds and no headline. Keep this
series separate from [T6/1](../../SPEC.md#t61-public-dashboard).
