---
id: 07b-review
status: done
depends_on: [07-interim]
touches:
  - dashboard-src/slices.json
  - dashboard-src/reference-summary.json
  - dashboard-src/interim.json
  - dashboards/index.html
  - dashboards/latest.json
  - dashboards/feed.xml
  - docs/validation/erm-results.md
  - docs/README.md
  - SPEC.md
  - DESIGN.md
  - plans/erm-review/records/weekly.md
lane: none
agent: operator
gate: "grep -Fxq 'weekly-review: complete' plans/erm-review/records/weekly.md && python3 scripts/dashboard.py --check && python3 -m unittest discover -s tests -p 'test_dashboard*.py' && python3 scripts/check_context.py"
claimed_by: ""
claimed_at: ""
evidence: "2026-12-21 · Ran the exact command in gate above. Exit 0. Offline review at 9961f68. See records/weekly.md for coverage and limits."
---

# Verify reviewed weekly data and report the limitations

Check the [direction assumptions](../direction.md) against the cases.
Document any reversal or unknown direction before proposing a change.

Use only separately authorized projections outside the trial. Review
each approved slice and reference summary against its pinned inputs and
the eligibility decisions from 01b. Preserve withheld results as gaps.
Record which outputs actually shipped and why others were withheld.
Review eligible elapsed Interim dates. Do not invent observations to
meet a schedule. Verify each affected output with a second calculation.

Compare the frozen cases to approved T7/1 aggregates. Publish only the
permitted descriptive summary, misses, timing, coverage and limitations.
Do not tune the method on these cases. Where inputs are unavailable
report that the comparison could not be made. Check the versioned spec
and limitations against implemented behavior. Verify no change to earlier
scores on unchanged inputs. Run keyboard, print, mobile, export and feed
checks and the full gate before a Phase 1 release. Record the exact
revision. Authority to publish remains separate.

Record the gate, date and result before marking done.

## Resume notes

See the committed changes and gate evidence above.
