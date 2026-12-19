# GFZ planetary Kp source review

Reviewed: 2026-12-19. Disposition: candidate. This documentation review does not qualify the source or authorize a request. No source data or holdout outcomes were accessed.

## Use decisions

The [GFZ data publication, DOI 10.5880/Kp.0001](https://doi.org/10.5880/Kp.0001), reviewed 2026-12-19, licenses the dataset under CC BY 4.0. GFZ asks users to cite the data publication and [Matzka et al. 2021](https://doi.org/10.1029/2020SW002641) and identify GFZ as source. Apply the [CC BY 4.0 conditions](https://creativecommons.org/licenses/by/4.0/), including attribution, license link and indication of changes. Confirm the precise rights and metadata of the response before acquisition. Separate operator authorization is required for retrieval.

| Use | Decision |
| --- | --- |
| Retrieval | License supports access; bounded operator authorization and endpoint limits remain prerequisites. |
| Retention | Permitted under CC BY 4.0 with its conditions; retain provenance and license. |
| Transformation | Permitted under CC BY 4.0 with attribution and changes identified. |
| Aggregate publication | Permitted under CC BY 4.0 subject to its conditions and separate publication approval. |
| Examples | Source-derived examples permitted with license conditions; workers use synthetic fixtures. |
| Redistribution | Permitted with CC BY 4.0 conditions; preserve citation and license information. |
| Replay | Permitted for retained licensed data with attribution; actual historical cutoff vintages remain unverified. |

The public documentation does not establish a request-rate limit, API credentials requirement, service-level guarantee or special AI restriction. Verify these before use; absence of a stated restriction is not operational authorization. The DOI applies to the identified dataset, not automatically to unrelated products or third-party material.

## Measurement contract proposal

Use the dimensionless planetary Kp index, derived from a global network of 13 observatories, as documented by [GFZ](https://kp.gfz.de/en/about-kp), reviewed 2026-12-19. It is global geomagnetic hazard context, not a measurement of power, positioning, navigation or timing disruption. Local conditions can differ from the planetary index. Use the fixed proposed threshold Kp >= 7 and count three hours for each qualifying complete three-hour interval. The weekly unit is hours, from 0 to 168 in increments of 3. This assigns the full interval when its index meets the threshold; it does not measure the actual duration above threshold within the interval.

The worksheet calls this a severe threshold. On the [NOAA geomagnetic scale](https://www.spaceweather.gov/noaa-scales-explanation), reviewed 2026-12-19, Kp 7 is G3 strong; G4 severe starts at Kp 8. Keep the prescribed Kp >= 7 threshold, but label it G3-or-higher, not NOAA severe. Do not tune it to scores.

A week is Monday 00:00 UTC inclusive to the next Monday 00:00 UTC exclusive. Expect exactly 56 distinct starts at 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00 and 21:00 UTC each day; each denotes its following three-hour interval. Check interval identity independently of row count, including duplicate, off-grid, missing and out-of-window starts. A complete valid week has 56 valid observed slots; only then can no qualifying slots mean zero hours. A failed response, absent slot, unknown status, duplicate or missing value makes the week incomplete, not zero. Do not infer coverage from an aggregate count. The DOI archive description says its ASCII missing marker is -1; verify API JSON missing representation and accepted Kp scale and decimal encoding before parsing. Reject -1, null, invalid and unknown markers; never interpret them as low activity. Compare the actual Kp numeric value with 7, not a rounded display value.

GFZ's [data page](https://kp.gfz.de/en/data), reviewed 2026-12-19, states API times refer to interval starts. It offers `index=Kp` and optional `status=def`. The DOI archive reports definitive values since 1932 and nowcast since 2019; definitive monthly publication typically occurs in the second week of the following month. The [2021 paper, page 15](https://gfzpublic.gfz.de/pubman/item/item_5004610_8/component/file_5007000/5004610.pdf?mode=download) explains that early nowcasts use incomplete station data and can change when more observations arrive. A hybrid can replace nowcasts with definitive values. Preserve status and receipt time per vintage; validate that values cover completed intervals and exclude forecasts. Never relabel provisional nowcasts as definitive. The DOI publication says corrections to already published archive values require a new DOI; check DOI and version for changes. API revisions and historical availability are not proven by that archive policy.

For prospective editions use only permitted observed nowcast or definitive values demonstrably available by the following Friday 18:00 UTC cutoff, with explicit status and preserved receipt; definitive values will often not yet exist. A later definitive download is retrospective and cannot establish a past cutoff vintage. Test provisional-to-definitive differences without overwriting prior vintages. The precise nowcast-to-definitive policy and compatibility need operator review before any series is frozen. Forecasts and partial-interval estimates are excluded.

## Bounded qualification

The following is a reproducible proposal, not a feed call. After operator approval, query the documented API `https://kp.gfz.de/app/json/` with `index=Kp`, `start`, `end`, and `status=def` for definitive samples. Start and end select interval start timestamps. Use these fixed UTC requests, with end at the final expected slot, to avoid relying on exclusive-end behavior:

- `https://kp.gfz.de/app/json/?start=2023-02-06T00:00:00Z&end=2023-02-12T21:00:00Z&index=Kp&status=def`
- `https://kp.gfz.de/app/json/?start=2025-11-03T00:00:00Z&end=2025-11-09T21:00:00Z&index=Kp&status=def`

For bounded development history request each year separately using the same endpoint, `index=Kp&status=def`, with `start=2023-01-01T00:00:00Z` and `end=2023-12-31T21:00:00Z`, then the corresponding 2024 and 2025 year boundaries. Apply the frozen common 156-week reference separately; exclude partial boundary weeks. The documented API has no established page protocol. Treat each response as one request and one response page; stop if pagination or truncation is indicated. Check exact boundary semantics, response fields and status values against the documentation and sample before trusting coverage.

Cap all qualification at 10 HTTP requests including retries, 10 response pages, 10,000,000 total response bytes, 30 seconds per request and 15 minutes elapsed. The monetary charge cap is $0; stop before requesting if a charge is possible or unknown. Stop before any cap, unknown terms, unexpected status, invalid schema, incomplete response or unexplained revision. The API guide does not establish service rate limits; obey any published lower limit. Do not expand the budget without separate approval. Do not request 2026 holdout values or inspect holdout scores.

Record exact request, response status, UTC receipt, bytes, SHA-256, source DOI, schema, per-slot status and validation results in external evidence. Verify all 56 expected slots per sample week and every expected slot in the chosen history. Compare permitted archived nowcast and definitive vintages if independently available and separately authorized. A complete development reconstruction does not prove historical as-of availability or prospective delivery. Require complete coverage, nonconstant reference eligibility, rights, status semantics and cutoff evidence before acceptance; otherwise retain the candidate as unqualified.
