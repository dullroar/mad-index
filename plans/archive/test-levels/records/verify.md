---
gist: "Read me when: you need the result of the full-level check of the test-levels plan."
---

# Full-level check of the plan head in a fresh clone

verified-head: f3113d5c90c785df134618dcb20c0303b74d04e2
runner-commit: 7d2c558d2920380fcfb2a4a09409a3f37b44ff0b
verdict: fresh

An operator script made this record (`plans/test-levels/tools/verify_fresh.sh`, step `l04-verify`, `agent: script`). It ran the commands below in a new scratch clone of the step head with the tested runner. No model ran.

| # | Command | Result |
| --- | --- | --- |
| 1 | `git -C <runner> rev-parse HEAD` | `7d2c558d2920380fcfb2a4a09409a3f37b44ff0b` |
| 2 | `git clone <worktree> <scratch>/fresh` | head `f3113d5c90c785df134618dcb20c0303b74d04e2` |
| 3 | `python3 -I <runner>/lib/levels.py validate test-levels.toml` | `levels: ok test-levels.toml` |
| 4 | `python3 -I <runner>/lib/checkpoint.py check <scratch>/fresh test-levels <scratch>/rt/fresh/test-levels <head> --level full` | exit 0, 11 s |
| 5 | `python3 -I <runner>/lib/evidence.py status <scratch>/fresh test-levels <scratch>/rt/fresh/test-levels` | `verdict fresh: all conditions hold` |
| 6 | Test IDs of the acceptance record | passed 111, failed 0, skipped 0, duplicate 0 |

Output of the full level:

```text
check: command 1: 0.2 s: python3 scripts/secret_guard.py --tracked
check: command 2: 0.2 s: PATH="$(python3 -c 'from scripts.check_context import pinned, ensure_environment; print(ensure_environment(*pinned()).parent)'):$PATH" python3 -m deterministic_controls check --root . --profile ci --format json
check: command 3: 0.0 s: python3 scripts/plan_preflight.py --all
check: command 4: 0.0 s: PATH="$(python3 -c 'from scripts.check_context import pinned, ensure_environment; print(ensure_environment(*pinned()).parent)'):$PATH" python3 -c 'import deterministic_controls'
check: command 5: 10.1 s: PATH="$(python3 -c 'from scripts.check_context import pinned, ensure_environment; print(ensure_environment(*pinned()).parent)'):$PATH" python3 -m unittest discover -v -s tests
check: total 10.6 s; load average 0.4
CHECK PASSED: full at f3113d5c90c7 tree 48f039202cc4
```

## Not checked here

- Hosted CI: the operator checks it on the exact head of the pull request.
- The PowerShell shell: the declaration has Bash commands only.
- Skipped tests: 0 (see the counts above).
