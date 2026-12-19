# Local exploratory edition record

observed-on: 2026-12-19
series: MAD-experimental-2
edition: complete
vintage: retrospective
manifest-ref: SHA-256 e75efed3a0cc6b876d63d8c1aec32f66e53f21b9b93c3e7e5a68f57e183e5f68

The delegated operator rechecked local retention, transformation and replay permissions in the registry and verified the retained [probe hashes](probes.md). Both sources deny further retrieval, data-derived examples, redistribution and aggregate publication. No new source request occurred. Only authorized local evidence and output artifacts are retained externally.

Use the documented [CLI](../../../docs/operations/cli.md) with the reviewed method, separately pinned reference and edition inputs, explicit evaluation time 2026-12-19T17:05:29Z, declared coverage and cutoff. The recent edition uses ISO 2026-W50, 2026-12-07 through 2026-12-14 exclusive, cutoff 2026-12-18T18:00:00Z. Run `normalize`, `build-baseline`, `score`, `render`, and `validate-release`. The first four stages returned 0 and `validate-release` returned 0 with matching hashes. Both reference manifests are eligible (156 CYB weeks and 155 FIN weeks). The recent edition is complete with both domains eligible; it uses reconstructed data because the snapshots were first seen after cutoff. Thirteen weeks of retrospective history are included.

| Local run | Edition and mode | Release ID | Manifest SHA-256 |
| --- | --- | --- | --- |
| Recent week | Complete, retrospective | `27fea9685856b4e3307fb43c26f252e055922132c6e128994a8098ad97cd33f7` | `e75efed3a0cc6b876d63d8c1aec32f66e53f21b9b93c3e7e5a68f57e183e5f68` |
| Historical control 1, 2023-02-06 | Complete, retrospective | `2c95ef76dd8d2b5bce53a7ba5d1fabddbb397ee3874c4a4b2daaea16ac33acb2` | `81f408eab768851c676d313ea40fc65482da58365e5252af0cc1a1f3723844a7` |
| Historical event, 2023-03-06 | Complete, retrospective | `fe2c7dc60aa2097ccd7b665722bcf8052ce318ba7ed6293e679d5357a283860c` | `d35ef4e2cd4a8d4fe9436f1a60168f638582093d130126eed002a5b73f829fb2` |
| Historical control 2, 2023-04-10 | Complete, retrospective | `e0c21aff2b95b7ba41ec32adcfb85d2b39cdb442cd51c2186a30932a7e990ef8` | `1c11d3f6488e55bb8bb752da9232f0c838893b4814186e0df3ccb10625779448` |
| Deliberate partial check, recent week | Incomplete, retrospective | `3afa90f5497077029eadf4a055311f039be31508cad9f0f953cfaabe068a6cab` | `6bf8b8bec81c5ed95d18a72a35fb4bd6b6cd189cc8618bb407bc9dfd1cbfee52` |
| Actual as-of availability check, recent week | Incomplete, as-of inputs with retrospective reference | `786810d0fca4c9260f2326b3e8795c09e1218e45d6e951f95b8d46ee4e384068` | `f6069cf209184abea6b6bc7c63fe6eb36c6a20f96b9e2272ec144f8566839fe3` |

The predeclared [event catalog](../../../docs/validation/event-catalog.md) historical comparison uses all three weeks without replacement. Each rendered and validated with exit 0 and byte-matching hashes. These weeks lie within the development reference period and do not establish independent holdout performance. The historical comparison outcome is preserved in the private summary, with no change to the selection. The deliberate partial case omits OFR edition inputs while keeping both reference inputs. The actual as-of case has neither eligible edition snapshot because both were captured after the fixed cutoff. Render and validate-release returned exit 2 with matching hashes for each incomplete case. Neither incomplete case has a headline value. The partial case is a verification exercise, not evidence of a source failure.

The local manifest, reference, normalized, score, identity, report, artifact-hash and status files for every run are retained outside Git. No source-derived result values are recorded here. The private summary contains the eligible recent and historical scores, raw values, comparison result, reference limits, and links to the retained Markdown reports. No predictive, causal, complete six-domain or historical as-of claim follows from the runs. Independent replay remains required before M1 acceptance.
