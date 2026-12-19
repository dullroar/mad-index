# MAD-experimental-2

**Synthetic test:** yes · **Rights:** Local experimental use only; publication and redistribution are not approved\.

**Release:** synthetic\-revision · **Manifest:** synthetic\-manifest
**Week:** 2023\-02\-13 to 2023\-02\-20 exclusive · **Cutoff:** 2023\-02\-24T18:00:00\+00:00
**Edition vintage:** retrospective · **Method version:** 1\.0\.0 · **Config SHA-256:** c050fc976d77a4bef6d5936c1bf393ea904194129deefd7af91ded81d30cbf31

## Headline

**Score:** 80 (exact 80) · **Coverage:** 2/2
**Arithmetic bounds:** 80 to 80 · **Maximum observed:** FIN\-01 90 · **Breadth:** 1 · **Concurrence:** N/A

**Correction:** supersedes synthetic\-edition; synthetic correction

## Domains

| Metric | Raw (exact) | Percentile | Reference n / median / range | Quality and reason |
| --- | --- | --- | --- | --- |
| CYB\-01 | 3 cve\-count | 70 | 5 / 2 / 0–4 | valid |
| FIN\-01 | 4 fsi\-index | 90 | 5 / 2 / 0–4 | valid |

## Sources and provenance

### CYB\-01

- Source: CISA Known Exploited Vulnerabilities catalog — https://www\.cisa\.gov/sites/default/files/feeds/known\_exploited\_vulnerabilities\.json
- Retrieval ID: 1; SHA-256: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb; source version: 1; snapshot mode: current
- First seen: 2026\-01\-01T00:00:00\+00:00; source release: 2025\-12\-31T00:00:00\+00:00; calendar: NA
- Coverage evidence: NA to NA; expected: NA; valid: 0
- Missing dates: none; excluded dates and values: \[\]
- Reference: 2023\-01\-02 to 2023\-02\-06 exclusive; vintage: retrospective; SHA-256: 704cca96ac680ea3c30ccf1f7baecf8adb9d15978c6918f6d6cc322b78e9bb23; excluded weeks: 0; missingness: \{&quot;excluded\_weeks&quot;: 0, &quot;longest\_run\_weeks&quot;: 0, &quot;stress\_related&quot;: &quot;not established; later validation required&quot;\}

### FIN\-01

- Source: Office of Financial Research Financial Stress Index — https://www\.financialresearch\.gov/financial\-stress\-index/data/fsi\.csv
- Retrieval ID: 1; SHA-256: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb; source version: 1; snapshot mode: current
- First seen: 2026\-01\-01T00:00:00\+00:00; source release: NA; calendar: nyse\-cash\-equity\-2023\-2026\-v1
- Coverage evidence: NA to NA; expected: NA; valid: 0
- Missing dates: none; excluded dates and values: \[\]
- Reference: 2023\-01\-02 to 2023\-02\-06 exclusive; vintage: retrospective; SHA-256: 8c471b492170c72ec7ab1c45e37709c033d7402148eb8023125d0435e948533e; excluded weeks: 0; missingness: \{&quot;excluded\_weeks&quot;: 0, &quot;longest\_run\_weeks&quot;: 0, &quot;stress\_related&quot;: &quot;not established; later validation required&quot;\}

## Trends

NA — no comparable history supplied.

## Limitations

- Experimental two\-domain series; not the six\-domain v1 index\.
- A percentile is not a probability, forecast, or measure of harm\.
- Inputs have coverage and revision limits; no causal AI attribution is established\.
- Bounds are arithmetic limits, not confidence intervals\.
