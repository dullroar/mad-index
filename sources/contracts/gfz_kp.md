# GFZ Kp source contract: HAZ-KP-01

Source ID: `gfz_kp`. This contract implements [decision 0003](../../docs/decisions/0003-third-domain.md) for local retrospective development. The [qualification record](../../plans/archive/incremental/records/i03.md) and [rights review](../../docs/validation/rights/gfz-kp.md) document the evidence and limits. The endpoint is `https://kp.gfz.de/app/json/`, with `index=Kp` and `status=def`. Routine retrieval is not authorized.

## Fields and timing

Require a JSON object with exactly `meta`, `datetime`, `Kp`, and `status`. Require `meta.license` to be `CC BY 4.0` and `meta.source` to be `GFZ Potsdam`. The three arrays must have equal lengths. Reject duplicate JSON keys, malformed times, invalid or nonfinite numbers, unknown status and metadata changes. The `datetime` values are canonical `YYYY-MM-DDTHH:MM:SSZ` UTC interval starts on the three-hour grid. `Kp` is an exact integer or decimal from 0 to 9 with fractional part 0, .333 or .667; do not round. A null, missing or negative value is ineligible. Only `def` is definitive. Exclude preliminary values and forecasts.

Each Monday-to-Monday UTC week requires exactly 56 unique valid definitive starts, at hours 00, 03, 06, 09, 12, 15, 18 and 21 each day. Report expected and valid counts and missing dates. An invalid or missing slot makes the week NA. A complete week with no qualifying slots is zero. Each Kp >= 7 interval contributes three hours; `kp-ge-7-hours` is an integer multiple of three from 0 to 168. Kp 7 is NOAA G3 strong, not G4 severe. Interval hours do not measure exact storm duration or actual infrastructure disruption.

The reference is 2023-01-02 inclusive to 2025-12-29 exclusive, 156 weeks, with at least 104 eligible nonconstant weeks. Preserve the source snapshot, UTC receipt and hash externally. The first-seen receipt does not prove historical availability at a cutoff. All use is retrospective; an as-of third-domain edition remains incomplete until a separate nowcast and cutoff contract is approved. The date horizon ends 2027-01-01; prospective work requires a reviewed extension.

## Rights and use

GFZ licenses the dataset under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit GFZ, the [data publication](https://doi.org/10.5880/Kp.0001), and [Matzka et al. 2021](https://doi.org/10.1029/2020SW002641); link the license and identify changes. The license permits more than this project currently authorizes. Decision 0003 approves local retention, transformation and replay of qualified data. It does not authorize routine retrieval, public output, source-derived fixtures or redistribution. Workers use synthetic fixtures. Keep source data and private receipts outside Git.
