---
gist: "Read me when: you change a measure, replay an edition or refresh either dashboard."
---

# Choose the correct series

Check [SPEC.md](../SPEC.md) before reusing a source ID, threshold or
fixture. The public dashboard, sealed trial and offline experiments
use different rosters. Check the series before comparing coverage.

- For the [T7/1 dashboard](../dashboard-src/), HAZ counts declarations,
  GEO uses GPR and ENE measures diesel price change. NET has no score.
  The [builder](../scripts/dashboard.py) joins inpatient occupancy to the
  same week for the seventh vote, Health. Daily Pulse adds no votes. Run
  `python3 scripts/dashboard.py --check`. A change under `src`, `scripts`,
  `sources`, `methodology` or `ops` can change the page digest. Review
  the inputs and regenerate with `python3 scripts/dashboard.py` when
  needed. Never edit the HTML output by hand. See [publication steps](../docs/dashboard-operations.md).
- The [T6/1 reliability trial](../DESIGN.md#what-the-prospective-test-can-tell-us)
  counts only the original six areas at the Friday cutoff. A revised Health
  reading can change a public score without changing trial coverage.
- For the [earlier public sample](../docs/validation/resilience.md), use
  `python3 scripts/resilience_dashboard.py --check`. Only three domains
  are public in this sample. Never fill the withheld cells from private data.
- For [offline replay](../docs/operations/cli.md), the default is two
  domains. Select the method, schema and registry together. The six-domain
  method uses definitive Kp, annual GED and BGP visibility. A change to
  any Python module in `src/mad_index` can change the release ID even
  when scores match. Replay with the original code and reference pins.
  Keep the blob store, history and releases outside Git.
- The [provisional comparison](../plans/provisional-domains/records/p02.md)
  substitutes GFZ nowcasts and GPR. Its improved coverage cannot change
  the [frozen holdout](../docs/validation/holdout-2026.md).
