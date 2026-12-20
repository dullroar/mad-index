# Prototype development

The reference interpreter is Python 3.12.8, pinned in `.python-version` and used by prototype CI. Python 3.12 through 3.14 are supported locally. The prototype has no third-party runtime or test dependencies; `requirements.lock` records this. The existing controls have their own pinned environment. Do not change that pin for prototype work.

Create a fresh environment with `python3 -m venv .venv` using a supported interpreter. Activate it for the platform. No package install or network access is needed for the prototype checks. From the repository root run:

```sh
PYTHONPATH=src:tests python3 -m unittest -v test_environment
python3 -m unittest discover -v -s tests
python3 scripts/secret_guard.py --tracked
python3 scripts/check_context.py
```

The full test and context gate in AGENTS.md also installs the separately pinned controls when needed. It requires those controls in the environment. The prototype test is deterministic and offline. Root discovery loads the source directory explicitly; an editable install is not required.

Keep source contracts and changes in version control. Use a branch and reviewed pull request or equivalent reviewed change. The read-only prototype workflow runs on proposed changes. The existing context workflow runs the secret guard and controls. Review formatting, lint and types in each change; no additional linter, formatter or type checker is required for this standard-library foundation. Add and pin tools only when a current need justifies them. Do not put credentials, private paths or source payloads in logs. Log only redacted identifiers and failure reasons.

## CLI and offline verification

From the repository root, Bash uses `PYTHONPATH=src python3 -m mad_index validate-config`. PowerShell uses `$env:PYTHONPATH = 'src'; python -m mad_index validate-config`. The same launch prefix applies to `render`, `replay --offline`, and other documented commands. Supply the manifest, external blob directory, history database, output directory and status path. See `python -m mad_index --help`. Never put source blobs or credentials in Git.

Prototype CI runs the environment test once in its early step, compiles the package and runs the remaining named offline modules. Runtime type contracts and invalid-input tests cover the current typed interfaces. Review style and formatting in changes; the standard library has no static type checker or formatter, and no new dependency is justified for this foundation. The existing context workflow separately runs the tracked and range secret guards and pinned controls. The prototype pipeline test blocks socket creation and uses isolated synthetic records only. Live smoke tests are opt-in, outside default CI and require a separately reviewed bounded request and source rights; current registry retrieval is denied. No live probe is implemented or authorized by this guide.

## Test ownership for the [original prototype](../../plans/archive/roadmap/PLAN.md#43-test-fixture-minimum)

| Requirement | Focused owner |
| --- | --- |
| KEV additions, duplicate, correction, out-of-window, zero and failed input | `test_kev`, `test_normalize`, `test_weekly` |
| OFR signed values, holidays, missing days, revisions, invalid fields | `test_ofr`, `test_normalize`, `test_weekly` |
| Midranks, ties, baseline eligibility and exact arithmetic | `test_baseline`, `test_composite` |
| Bounds, missingness, trends, labels and rounding | `test_composite`, `test_render` |
| Complete, incomplete, correction, denial, replay and redaction | `test_cli`, `test_pipeline` |
| Retrieval integrity and immutable provenance | `test_store`, `test_normalize` |

The synthetic pipeline exercises the standard CLI entry point in process with sockets blocked. It compares complete, partial and corrected JSON golden bytes and checks artifact hashes and repeated replay. Renderer tests separately own CSV and Markdown goldens and escaping. The CLI test owns subprocess launch, tampering and operational failures. These checks do not establish source rights, live availability, source historical vintages, independent replay by another reviewer or hosted workflow results.

The prototype workflow pins Ubuntu 24.04 because the pinned Python 3.12.8 build is available for that runner. Ubuntu latest moved to 26.04, for which setup-python could not find that exact build. Review runner and interpreter compatibility together before changing either pin.
