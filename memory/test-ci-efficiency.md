---
gist: "Read me when: you change test setup, CI coverage or merge evidence."
---

# Test and CI efficiency

Use the [full local gate](../AGENTS.md#local-and-hosted-verification)
for acceptance. The pinned controls environment must be on PATH for
discovery. The prototype workflow runs only a subset of the suite.

- Keep focused step gates. Profile the complete run before removing work.
  Reuse immutable setup and isolate mutable state. Map every retired
  assertion to a retained test.
- [Context CI](../.github/workflows/context.yml) checks tracked files,
  the PR commit range, controls, plan preflight and full discovery.
  Run [parity tests](../tests/test_levels_parity.py) after a test-level
  or workflow change. Report template smoke skips when the adoption
  history is absent. A skip gives no evidence for that test.
- [Prototype CI](../.github/workflows/prototype.yml) uses the pinned
  interpreter, compiles the package and runs named offline modules.
  For dashboard work also run the [snapshot checks](series-and-replay.md).
- Check both jobs on the current PR head. The merge helper checks
  [context](../docs/prit.md#merge-evidence). Verify prototype separately.
  Context checks out the PR head. Prototype uses the pull request merge
  revision. Check the run association and the checkout log for each.
  [Pages](../.github/workflows/dashboard-pages.yml) runs on relevant
  main pushes or manual dispatch.
