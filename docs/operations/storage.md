# Storage and replay policy

restricted: external
publication: deny-by-default

This policy does not authorize retrieval, retention, redistribution or release. Resolve source-specific rights and retention before use. See the [current specification](../../SPEC.md#scoring-audit-and-replay). For the original requirements see [SPEC sections 3.1 and 7](../../plans/archive/roadmap/SPEC.md) and [PLAN section 3](../../plans/archive/roadmap/PLAN.md).

| Class | Location and access | Retention, replay and disposal |
| --- | --- | --- |
| Permitted immutable blobs | External source-separated content-addressed storage. Authorized operators only. | Retain and replay only as source rights permit. Remove expired blobs and backups under the approved retention policy. |
| Retrieval metadata | External storage separate from blobs. Limit access to authorized operators. | Keep a redacted record per retrieval. Apply the source retention policy to records and backups. Metadata can be restricted. |
| Restricted evidence | External access-controlled storage separate from releasable files and Git. | Allow replay only by persons with rights. Delete evidence and backups when retention ends. Record disposal without disclosing content. |
| Synthetic fixtures | `tests/fixtures/` in Git when needed. Use invented data without secrets or personal information. | Repository readers can replay fixtures. Remove obsolete fixtures through review. |
| Releasable derivatives | External staging separate from raw and restricted storage. Only authorized operators may approve release. | Retain and distribute only with source rights and release approval. Delete unapproved or expired staging copies and backups. |

`data/` and `reports/` are ignored safety boundaries for accidental local output. They are not access controls. Keep operational evidence outside the repository. Never commit raw dumps, secrets or restricted evidence. Review staged files and use the secret guard; ignore rules do not protect tracked files.

## Retrieval and replay

Evaluate SQLite for append-only retrieval records and content-addressed files for permitted immutable blobs before other infrastructure. This is a design choice, not an implemented store. A second retrieval with identical bytes references the existing blob but adds a record with its own UTC timestamp, status and provenance. Never rewrite the blob or erase a failed retrieval. A changed response produces a new blob and record. Preserve original vintages and link revisions.

A replay manifest identifies method, cutoff, permitted snapshot hashes, retrieval records and versions. Replay offline from exact authorized inputs. Keep private paths and credentials out of tracked manifests and logs. A reviewer without source rights can run synthetic fixtures and inspect approved redacted metadata or derivatives; they cannot independently replay restricted inputs without access. State that limitation.

Review every class for secrets, personal data, source terms and disclosure rights before sharing. Redact credentials, private paths and sensitive request fields. A hash or metadata record is not automatically safe to publish. A separate authorized release decision and source-specific rights are required.
