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
