#!/usr/bin/env bash
# Run me when: step l04-verify runs. The driver runs this script in the step worktree (agent: script).
# It checks the plan head in a fresh clone with the tested runner and writes records/verify.md.
# It never writes in the runner checkout. The scratch directory is removed at the end.
set -euo pipefail
R="${RALPH_RUNNER:-${REPOS_ROOT:?set RALPH_RUNNER or REPOS_ROOT}/ralph-looper}"
[ -d "$R" ] || R="$(dirname "$R")"   # accept the driver path as well as the checkout
for f in lib/levels.py lib/checkpoint.py lib/evidence.py; do
  [ -f "$R/$f" ] || { echo "l04-verify: runner has no $f: blocked" >&2; exit 2; }
done
runner_commit=$(git -C "$R" rev-parse HEAD)
S=$(mktemp -d "${TMPDIR:-/tmp}/l04-verify.XXXXXX")
trap 'rm -rf "$S"' EXIT
git clone -q . "$S/fresh"
head=$(git -C "$S/fresh" rev-parse HEAD)
RT="$S/rt/fresh/test-levels"
mkdir -p "$RT"
validate=$(cd "$S/fresh" && python3 -I "$R/lib/levels.py" validate test-levels.toml 2>&1)
start=$(date +%s)
set +e
check=$(python3 -I "$R/lib/checkpoint.py" check "$S/fresh" test-levels "$RT" "$head" --level full 2>&1)
check_rc=$?
set -e
secs=$(( $(date +%s) - start ))
status=$(python3 -I "$R/lib/evidence.py" status "$S/fresh" test-levels "$RT" 2>&1 || true)
export VALIDATE="$validate" CHECK="$check" CHECK_RC="$check_rc" SECS="$secs" STATUS="$status" \
  HEAD_SHA="$head" RUNNER_SHA="$runner_commit" SCRATCH="$S" RUNNER="$R" EVIDENCE="$RT/evidence.jsonl"
python3 -I - <<'PY'
import json, os
e = os.environ
def clean(text):
    return (text.replace(e["SCRATCH"], "<scratch>").replace(e["RUNNER"], "<runner>")
                .replace(os.path.expanduser("~"), "<home>"))
ids = {}
try:
    with open(e["EVIDENCE"], encoding="utf-8") as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    for r in reversed(rows):
        if isinstance(r.get("ids"), dict):
            ids = r["ids"]; break
except OSError:
    pass
vlines = [l.strip() for l in e["STATUS"].splitlines() if l.strip().startswith("verdict ")]
verdict = "fresh" if vlines and vlines[-1].startswith("verdict fresh") else "not-fresh"
ok = e["VALIDATE"].strip().startswith("levels: ok") and e["CHECK_RC"] == "0" and "CHECK PASSED" in e["CHECK"]
out = f"""---
gist: "Read me when: you need the result of the full-level check of the test-levels plan."
---

# Full-level check of the plan head in a fresh clone

verified-head: {e["HEAD_SHA"]}
runner-commit: {e["RUNNER_SHA"]}
verdict: {verdict if ok else "not-fresh"}

An operator script made this record (`plans/test-levels/tools/verify_fresh.sh`, step `l04-verify`, `agent: script`). It ran the commands below in a new scratch clone of the step head with the tested runner. No model ran.

| # | Command | Result |
| --- | --- | --- |
| 1 | `git -C <runner> rev-parse HEAD` | `{e["RUNNER_SHA"]}` |
| 2 | `git clone <worktree> <scratch>/fresh` | head `{e["HEAD_SHA"]}` |
| 3 | `python3 -I <runner>/lib/levels.py validate test-levels.toml` | `{clean(e["VALIDATE"]).strip()}` |
| 4 | `python3 -I <runner>/lib/checkpoint.py check <scratch>/fresh test-levels <scratch>/rt/fresh/test-levels <head> --level full` | exit {e["CHECK_RC"]}, {e["SECS"]} s |
| 5 | `python3 -I <runner>/lib/evidence.py status <scratch>/fresh test-levels <scratch>/rt/fresh/test-levels` | `{clean(vlines[-1]) if vlines else "(no verdict line)"}` |
| 6 | Test IDs of the acceptance record | passed {ids.get("passed","?")}, failed {ids.get("failed","?")}, skipped {ids.get("skipped","?")}, duplicate {ids.get("duplicate","?")} |

Output of the full level:

```text
{clean(e["CHECK"]).strip()}
```

## Not checked here

- Hosted CI: the operator checks it on the exact head of the pull request.
- The PowerShell shell: the declaration has Bash commands only.
- Skipped tests: {ids.get("skipped","?")} (see the counts above).
"""
os.makedirs("plans/test-levels/records", exist_ok=True)
with open("plans/test-levels/records/verify.md", "w", encoding="utf-8", newline="\n") as fh:
    fh.write(out)
print(f"l04-verify: verdict {verdict}, check exit {e['CHECK_RC']}")
PY
python3 scripts/build_indexes.py >/dev/null
