# MAD Index — Mutually Assured Disruption Index

**Specification v0.3 (proposed)** · 2026-12-19

> **Historical proposal.** The [original roadmap](PLAN.md) and the
> [completion plan](../../completion/plan.md) cite these section numbers.
> See the [current specification](../../../SPEC.md) for implemented methods.

**Purpose:** Establish a reproducible, evidence-based weekly measure of observable global systemic stress and the potential for cascading disruption across interconnected systems, with explicit attention to AI as a risk amplifier and mitigator.

This is a proposed specification, not a description of an existing or validated index. Source documentation was reviewed on 2026-12-17; live collection, historical coverage, rights, and empirical performance remain to be verified. Normative requirements use **MUST**, **SHOULD**, and **MAY** in their usual engineering senses. Requirements apply to the release phase specified. Open design decisions are recorded rather than concealed as implementation details.

## 1. Motivation and scope

Modern society depends on interconnected infrastructure: finance, payments, communications, positioning/navigation/timing (PNT), logistics, energy, food, healthcare, public administration and the information by which decisions are made. A failure in one system can propagate into others, whether caused by an adversary, ordinary error, a natural hazard, geopolitical conflict or independent incidents occurring at the same time. AI changes the cost, scale, speed and accessibility of both disruptive and defensive capabilities. A common failure mode is the loss of confidence in a system's correctness even after its availability has been restored.

**Mutually Assured Disruption (MAD)** is the conceptual framing, not a claim that disruption is inevitable, that all actors are coordinated, that a new war has begun, or that classical nuclear deterrence and modern systemic risk are identical. No particular country, political party, vendor, model, or actor is presumed to cause the observed stress.

The principal question is:

> Relative to a documented historical reference period, are reliably observed stresses on interdependent global systems increasing, decreasing, or unusually widespread across domains?

### 1.1 Objectives

- Produce a weekly, reproducible, transparent dashboard and time series using primarily measured data, structured public records, and documented model-derived indicators, not an opinion poll or a volume-of-news index.
- Distinguish threat pressure, realized disruption, underlying exposure and resilience. Do not pretend these are interchangeable quantities.
- Expose cross-domain concurrence, geographic coverage, data gaps, revisions, trend direction and severe events that disappear in averages.
- Monitor evidence of AI-assisted harm and AI-enabled defense, without attributing all cyber or economic deterioration to AI.
- Make it possible for a skeptical reviewer to reproduce any published score from permitted input snapshots, a methodology version and a source registry; record any legal/reproducibility limitations.
- Provide enough historical evidence to demonstrate strengths and blind spots, including events the index misses.
- Minimize ongoing dependence on inference: deterministic collection, validation, calculations and rendering; optional grounded narrative only.

### 1.2 Scope and non-objectives

The initial product is a **global-facing observable-stress index**, not a comprehensive global risk inventory, existential-risk probability, or operational warning system. It samples a specified basket of global, multi-country and US-specific proxies. A US disclosure feed cannot be represented as a global incident census. The product MUST identify these differences at the metric and domain levels. No claim of representative global measurement may be made solely because some feeds are global.

The first release does not quantify all long-horizon nuclear, ecological, pandemic, demographic, or governance risks; it does not claim that every possible risk must manifest in a weekly series. It is not a substitute for a risk register, national emergency warning, real-time incident response, safety-critical decision, public policy judgment, economic forecast or investment advice. It will not rank actors, predict attack targets, publish exploit instructions or infer an adversary's intent from co-occurrence.

### 1.3 Related approaches

The [Cascade Institute polycrisis analysis](https://cascadeinstitute.org/wp-content/uploads/2024/04/Introduction-to-Polycrisis-Analysis-Guide-October-2024.pdf) emphasizes stresses, triggers and interactions; the [UN Global Risk Report](https://www.un.org/en/global-risk-report) and [WEF Global Risks Report 2026](https://www.weforum.org/publications/global-risks-report-2026/) assess broader risk landscapes, including perceptions. The [Global Risk Governance Monitor](https://www.globalriskgovernance.org/about/) distinguishes hazards from multipliers and governance capacity; its estimates are one analyst's judgments. The [Forecasting Research Institute LEAP risks report](https://leap.forecastingresearch.org/reports/wave9) elicits conditional forecasts of catastrophic risk under different AI scenarios. These are conceptual comparators, not inputs to the weekly numeric index. MAD is designed to complement them with transparent, frequently refreshed measurements, with correspondingly narrower claims.

## 2. Product and measurement architecture

### 2.1 Outputs

Every scheduled edition MUST have a machine-readable record and human-readable report containing:

1. A headline **MAD Observable Stress Score** (0–100), when eligible for publication, including version, week, reference period, change since the prior comparable week, and quality status.
2. Six core domain scores, raw indicator values and units, historical benchmarks, source coverage and limitations (see §4). A core score may be unavailable. Display unavailable values as `NA`, never as zero.
3. A domain maximum and breadth-of-stress measure (see §5.5); contextual history, not just a single number.
4. Three analytical panels: threat pressure, realized disruption, and contextual stress. These are tagged subsets of the six domains, not independently calibrated probability estimates or three extra inputs to the headline.
5. A separate evidence panel for AI amplification/mitigation, structural exposure, resilience and important events not covered by the numerical basket (see §6). Use `not measured` and `no qualifying evidence observed` accurately and distinctly.
6. Data quality dashboard: latest input observation and retrieval time, expected availability, snapshot status, geography, provisional/final status, exclusions, and coverage gaps.
7. Source/change log, methodology link, and reproducibility manifest. Include raw source links and public derivatives only to the extent permitted by rights.

The public product SHOULD display a time series of the index, comparable domains, missing-data flags and methodology changes. Avoid spurious decimals, traffic-light declarations of civilization's safety, unsupported causal arrows, or forecasts. The title MUST say “experimental” until the v1 release gate is met. A local CLI and static HTML/Markdown/JSON outputs are sufficient for the first usable prototype.

### 2.2 Frequency and clock conventions

- Collection: daily for high-frequency sources, with source-specific cadence and bounded retries; capture source versions as often as necessary to preserve vintages. Event-driven sources are checked on their declared cadence.
- Observation week: Monday 00:00 UTC inclusive to following Monday 00:00 UTC exclusive; label by ISO week and explicit calendar dates. Store timestamps in UTC; show the UTC definition and human-friendly publication date/time. Never silently substitute the host or reader time zone.
- Edition cutoff: Friday 18:00 UTC following the observation week. Include only input information available by that cutoff. An edition issued later because of a retry MUST retain the original cutoff for the as-published vintage. If no eligible data existed at cutoff, no belated data may silently become part of that vintage.
- Rolling indicators use precisely defined completed observation weeks. No partial current-week data contaminate the headline. Display current-week developments, if any, distinctly as contextual and unofficial.
- Publication: one edition per week; reruns idempotent. A failed or incomplete edition may publish a transparent partial report but MUST NOT invent a full score. See §7.

Friday cutoff is a design default giving sources time to publish and reconcile the preceding week, not a commitment to any particular local wall-clock time. The schedule and source-specific expected lag are versioned.

## 3. Source policy and registry

### 3.1 Eligibility

Prefer primary public agencies, international multilateral data, recognized standards bodies, transparent academic monitoring and interpretable commercial telemetry. A feed must have a defined observation unit, known collection method, quality/coverage information, documented cadence, feasible reproducible access, and understood usage rights. A source can be highly credible without being suitable for a numeric indicator. News and AI-classified aggregations may identify leads, not substitute for verified observations.

Each source entry MUST have: stable `source_id`; publisher and URL; documentation and data endpoint; geographic and population scope; origin (measurement, administrative report, or modeled estimate); schema, units, timestamps and source version; expected publication schedule/lag; historical coverage verified by sample; missingness and revisions policy; known bias, dependencies and coverage breaks; rate/volume limits and authentication requirements; license/terms, attribution, and permissions to retrieve, retain, process, publish aggregates and redistribute snapshots; approved storage and retention; review date; responsible maintainer; status `candidate|approved|suspended|retired`. Include exact field mappings and denominator eligibility in source-specific contracts before implementation. Do not infer permission to redistribute from public downloadability.

Use content-addressed or immutable snapshots where permitted. Restricted sources may require private storage and only approved aggregates publicly, or may be excluded entirely. Never log secrets, publish restricted raw data, or bypass access controls or rate limits. No public source contributes to an index release until its rights and operational behavior are verified. Unknown bias and unavailability are data-quality limitations, not evidence of safety.

### 3.2 Proposed core sources

The six-domain roster is the **target v1 basket**, not an unconditional assertion that every feed will pass qualification. First vertical slice: CISA KEV and OFR FSI; then IODA, GDACS, PortWatch and ACLED. Source access below is documented, not tested by this specification. Exact paths/field names beyond those documented must be obtained from live schemas and fixtures during M0/M1. If a source cannot support its specified measure, revise the approved source contract and methodology before freezing a release; do not quietly substitute a look-alike.

An incremental experimental series MAY add a qualified, distinct indicator to the existing two-domain experiment before all six target metrics qualify. Review the candidate against §3.1, record its coverage and rights, and freeze a separate metric ID, source contract, registry and method version before implementation. Prefer primary agencies and research institutions with durable data and independently documented measurement quality. A narrower hazard indicator has its own name and claims. Retain the original target sources and investigate their gaps. [Decision 0002](../../../docs/decisions/0002-incremental-expansion.md) governs this path.

An experimental roster MAY span all six domains with separately reviewed, explicitly narrower proxy contracts. Each proxy MUST disclose geographic scope, observation unit, timing, measurement differences and source limitations. A source-defined weekly reporting interval that differs from the Monday-to-Monday clock requires a reviewed assignment rule and its actual interval in the result. Such an experimental roster remains a separate series from the target v1 basket. [Decision 0004](../../../docs/decisions/0004-six-domain-expansion.md) authorizes investigation of the remaining domains.

| ID / source | Publisher, access, and frequency | Intended core metric; important qualifications |
|---|---|---|
| `cisa_kev` — [catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog), [official data repo](https://github.com/cisagov/kev-data), [JSON](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json) | CISA; documented JSON/CSV, event-driven updates, official mirror with schema and history | New unique CVEs added to the catalog, by recorded addition date, not date of first exploitation or attack count; US agency curation with international relevance, not a global vulnerability census. Track reporting/procedure changes and backfills. |
| `ofr_fsi` — [Financial Stress Index](https://www.financialresearch.gov/financial-stress-index/) | US Treasury Office of Financial Research; official full-data download, daily trading-day observations; published with two business days' lag | Global market-based FSI; 33 underlying variables. Measures stress in financial markets, not bank, payments, individual wealth or cyber incident outages. Confirm release/download format rather than assuming an API. Revisions and model changes matter. |
| `ioda` — [project](https://www.caida.org/projects/ioda/), [API](https://api.ioda.inetintel.cc.gatech.edu/v2/) | Georgia Tech Internet Outage Detection and Analysis; documented outage events and signal APIs, near real-time | Country-level detected outage event duration. Proxy for observable connectivity impairment, not individual users disconnected or exact economic loss. Country/ASN/region records overlap; use country events only, union intervals, and qualify observation coverage. Does not capture every application or service-specific outage. |
| `gdacs` — [overview](https://data.gdacs.org/About/overview.aspx), [API guide](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf) | UN/European Commission disaster awareness system; event-based structured API/feeds, alert classifications | New severe natural hazard alerts, not measured casualties or final damage. Alert levels incorporate modeled impact, hazard, exposure and vulnerability as applicable. Deduplicate event/episode updates; record changes in alert criteria. |
| `imf_portwatch` — [PortWatch](https://portwatch.imf.org/), [launch](https://www.imf.org/en/news/articles/2023/11/13/pr23390-imf-university-of-oxford-launch-portwatch-platform-to-monitor-and-simulate-trade-disruptions) | IMF/Oxford, with data sourced from UN Global Platform; published daily historical maritime activity since 2019; download interface | Global maritime port-call activity normalized against seasonal expectation. Activity is a proxy, not cargo loss, quality of delivery or total supply-chain disruption. Validate vessel class/port coverage, aggregate series availability, revisions and rights. Ship location telemetry itself can be impaired; treat missing data as missing. |
| `acled` — [weekly data/index](https://acleddata.com/platform/weekly-conflict-index), [codebook](https://acleddata.com/methodology/acled-codebook), [API guide](https://acleddata.com/api-documentation/getting-started) | Armed Conflict Location & Event Data; reviewed weekly event data, account/API or permitted official downloads | Count documented political-violence events in a frozen, consistently covered geography set, excluding peaceful demonstrations and nonviolent strategic developments; do not use fatality figures for scoring. Source types, access and publication rights must be qualified. Reporting coverage and lag vary; distinguish revisions. |

### 3.3 Candidate supplementary / later sources

These MUST NOT affect v1 headline scoring unless subsequently promoted through a documented methodology change, historical validation and a version increment. Their data are useful as diagnostic corroboration, contextual signals, or future independent indicators.

| Source and documentation | Candidate use; limitation / gate |
|---|---|
| [FIRST EPSS](https://www.first.org/epss/data) | Daily bulk scores and historical snapshots; proportion of a fixed, eligible CVE cohort with EPSS ≥ a stated threshold, or other qualified pressure measure; EPSS is a modeled exploitation likelihood, not a count or harm estimate. A changing CVE universe, model changes and shared evidence with KEV require validation; do not multiply or sum scores into a global breach probability. Use permitted bulk downloads, not lookup API for large collections. |
| [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), [cyber incident disclosure guidance](https://www.sec.gov/newsroom/speeches-statements/gerding-cybersecurity-incidents-05212024) | Track material cybersecurity incident filings under 8-K Item 1.05, and separately reviewed disclosures under other items. Deduplicate amendments and multiple filings about one incident; keep filing and event dates distinct. US public-company disclosure regime, not complete incident coverage; changes in reporting rules alter series. Not all significant outages are Item 1.05. |
| [Cloudflare Radar](https://radar.cloudflare.com/about) | Internet traffic/outages and attack trends as cross-check to IODA, not independent additive counts. Vendor-network exposure and noncommercial licensing (CC BY-NC 4.0 stated for Radar API/direct downloads) require review. |
| [GPSJAM](https://gpsjam.org/about), [FAQ](https://gpsjam.org/faq) | Daily aircraft navigation-quality reports as a GNSS interference proxy; qualify access and rights, stable observed-cell denominator, and aircraft coverage; do not infer ground-level loss, intent, or spoofing from degraded reported accuracy. No map scraping beyond permitted usage. |
| [NOAA SWPC Kp data](https://www.spaceweather.gov/products/planetary-k-index) | Observed geomagnetic hazard, e.g., hours with Kp ≥ 7, as a contextual stressor; this is not proof of an infrastructure incident. Distinguish observed and forecast Kp. Confirm schema versions. |
| [EIA Hourly Electric Grid Monitor](https://www.eia.gov/electricity/930-content/about.html) | US electricity load, generation and interchange; these are not direct outage counts. Research separately qualified service interruption or loss-of-load measures; no assertion of global power coverage. |
| [WHO Disease Outbreak News](https://www.who.int/emergencies/disease-outbreak-news) | Verified reports of acute public health events, reviewed and deduplicated; explicitly nonexhaustive. Consider structured severity/coverage and consistent historic scope before scoring. A publication count alone is insufficient. |
| [OECD AI Incidents and Hazards Monitor](https://oecd.ai/en/incidents-methodology) | Discovery of candidate AI-attributed incidents; media-based and LLM-classified, with a November 2024 methodology change. Must corroborate primary evidence for scored events; do not count stories as harm or use as the sole basis for AI acceleration. |
| [METR time horizons](https://metr.org/time-horizons/) | Historical research on agent task completion; legacy series no longer actively updated, and long measurements have limitations. Investigate independent, maintained evaluations with consistent protocols, cost and capability observations. Use as irregular context, not a weekly numerical multiplier. |
| [International AI Safety Report](https://internationalaisafetyreport.org/) | Scientific context for capabilities, misuse and system failures. Periodic research, not a weekly telemetry feed. |

Additional scope to research: independently reported cloud/identity/PKI and payment-rail availability, hospital and utility continuity, energy/food supply stress, observed incident restoration duration, shared-provider dependencies, internet exchange performance, regulatory capacity, and institutional trust. Prioritize public, quantitative, consistently defined inputs. Sentiment surveys (including measures of public confidence) may be contextual but cannot masquerade as physical or cyber telemetry. No special access to commercial models or proprietary telemetry is assumed.

## 4. Core indicator contracts (target v1)

One indicator per core domain initially, to prevent count weighting and correlated feeds from dominating the result. IDs are stable. Core raw values MUST be persisted at full available precision; normalize only in §5. Higher values indicate more stress in every contract (exceptions explicitly transformed below). Implementations must preserve raw values alongside transformed values. The following formulas are proposed exact contracts, subject to source qualification; any material change must amend this spec and be approved before scoring.

| ID / domain / class | Weekly raw indicator `x` | Week eligibility and limits |
|---|---|---|
| `CYB-01` Cyber threat pressure / threat | Number of distinct CVE IDs with KEV `dateAdded` in the seven UTC calendar dates of the week. Revisions to existing entries do not count as new CVEs; use the official identifier history and permitted snapshot. | Complete authoritative catalog and date fields as of cutoff; report data/release changes, new vs revised entries. A quiet publication week may not mean quiet exploitation. |
| `NET-01` Connectivity / disruption | `100 × affected_country_hours / observed_country_hours`. For each eligible country, intersect the union of valid country-level outage intervals with the observation week and that country's valid monitored intervals; sum the resulting duration across countries. Cap each country's contribution at its valid monitored hours (never greater than 168). Denominator = sum of valid monitored hours across the frozen country set, including healthy hours only where monitoring exists. | Eligible set and coverage evidence fixed before baseline; require ≥90% of potential country-hours valid and ≥80% of potential hours for every included country. An empty successful, coverage-confirmed outage result is 0; absent telemetry is not healthy. If API cannot establish healthy hours, qualify another rule or withhold score. Count country-hours equally, not user-hours; publish scope. |
| `FIN-01` Financial markets / contextual stress | Arithmetic mean of the OFR global FSI for expected trading-day observations dated within the week. | Require all officially expected observations (holiday calendar and source conventions); do not fabricate weekends or holidays. Source-defined no-trading weeks are `NA`. Retain signed values; higher = more stress. |
| `LOG-01` Maritime logistics / disruption proxy | Let `A` be official worldwide daily port-call total summed across the observation week. Let `E` be median of complete historical weekly totals within ±2 ISO week-of-year numbers of that week's season (using baseline weeks only, circular 52-week matching, fold week 53 into week 52). `x = 100 × (E − A)/E`. | Seven eligible daily observations; `E > 0`, at least 10 complete reference weeks in seasonal window; same aggregate/filter/ports and definitions, or demonstrably comparable provider series. High activity can itself indicate congestion; this measure detects shortfalls only, not congestion or event causes. If comparable global total is unavailable or source coverage is lost, withhold until contract revised. |
| `HAZ-01` Acute natural hazards / contextual stress | Count distinct `(event_type, event_id)` whose first qualifying orange or red GDACS alert is published in the week for the initial agreed hazard set: earthquakes, cyclones, floods, volcanic eruptions, wildfires, droughts, but only categories with comparable alert history; no silent changes. Record red/orange breakdown; do not count repeated episodes or escalations of a previously qualifying same event twice. | Requires historical episode/publication times, stable event types and alert definitions; final revised first alert may support retrospective mode only. If severe alert timestamps cannot be reconstructed, change formula/qualify source or omit from core through versioning. Contextual hazard severity is not observed physical damage. |
| `GEO-01` Geopolitical conflict / contextual stress | Count unique ACLED event identifiers for documented event types `Battles`, `Explosions/Remote violence`, and `Violence against civilians`, with event date in observation week, in a frozen qualified coverage set. Deduplicate official corrections and retractions. | Require complete successful retrieval for the approved country coverage, pagination and week; enforce publisher release lag; tag provisional counts and historical coverage changes. Counts are as-reported political violence, NOT a measure of severity, deaths, all geopolitical risk or cyber attribution. |

Source adapters MUST specify accepted date, range, country codes, event categories, interval units, missing value semantics, schema assertions and deterministic aggregation. If a source lacks a timestamp or denominator necessary for a claim, that indicator is not ready. No unknown value may be inferred from an absent event alone. Additional details, field mappings and fixtures go in `sources/contracts/<source>.md` after qualification, and are part of the versioned methodology.

## 5. Scoring and interpretation

### 5.1 Reference period

Proposed baseline: all complete ISO observation weeks beginning on or after 2023-01-02 and ending on or before 2025-12-29 UTC (156 calendar weeks; actual eligible count per series may differ). Use this fixed historical reference for v1; choose it before looking at 2026–27 outcomes. The same baseline years apply to each core domain. Require at least 104 eligible baseline weeks per indicator and check missingness is not clustered or systematically linked to stress/coverage. Maintain a per-series baseline manifest with source snapshot hashes, eligible dates, excluded weeks and reasons.

For seasonal logistics, the expected value `E` for a week outside baseline is calculated from baseline only. For baseline weeks, compute the reference value leaving out the target week (avoid self-reference); use the same matching rules and eligibility. This is a retrospective seasonal normalization, not a pre-event forecast. For honest walk-forward experiments (§9), use only past information and recompute references in each training window; never use future weeks to infer historical predictive performance. If a source cannot support the common reference period, either keep it separate or revise the target release and announce the comparability consequences. No source-specific invisible baseline shifts.

An alternative long baseline and same-week seasonal adjustments for other domains MAY be evaluated in sensitivity tests. A subsequent recalibration introduces a new score series and version; historical publications remain immutable.

### 5.2 Mapping raw values to indicator scores

For eligible weekly raw value `x` and frozen vector `B` of `n` eligible historical raw values for that indicator, compute the empirical midrank percentile:

```
P(x; B) = 100 * (count(b < x) + 0.5 * count(b == x)) / n
```

- `B` excludes missing/invalid weeks and uses the metric transformation in §4; comparison is in declared canonical precision (recorded in metric contract), avoiding binary floating point surprises.
- Values below all baseline observations yield 0; above all yield 100. Ties receive the same value; never break ties with date order.
- If baseline has too few observations or no variability, indicator is not eligible; document and revise rather than pretending otherwise.
- This rank is robust to scale differences and limits outlier influence. It loses information about the magnitude of extreme movements and can saturate; always retain/report raw numbers and historical range. A 50 is a midrange rank-like statistic, not “50% risk”; for discrete/tied distributions, even a zero raw count can have a nonzero percentile.
- Compute and store with sufficient precision (e.g. exact rational/decimal arithmetic for rank and weight calculations), round once for display only. Publish integers with defined round-half-up; do not classify by rounded values.

Example (synthetic): `B = [0, 1, 1, 4]`. For `x = 1`, `P = 50`; for `x = 5`, `P = 100`. This simple case MUST be a unit test.

### 5.3 Domain and headline scores

v1: a domain score `D_i` equals its one core percentile. The planned basket has six equal-weighted domains, selected for transparency rather than a demonstrated optimum. No higher frequency, reporting volume, or extra feed gives a domain more weight.

```
MAD(w) = (D_CYB + D_NET + D_FIN + D_LOG + D_HAZ + D_GEO) / 6
```

This is an uncalibrated composite of percentile-based proxies (including stressors and disruptions); it is **not itself a percentile of historical global risk**, not a probability, not a mortality indicator, and does not imply linear increases in harm. Equal weights and the choice of proxies are judgment calls; publish them, test alternatives and do not tune to make an anticipated crisis narrative look correct. Do not sum or multiply these domain values to calculate probability of a joint event. Additional indicators may enter only with an explicit within-domain policy and revised/versioned methodology.

### 5.4 Missingness and comparability

Publish the full six-domain score only if all six domains are eligible under the same methodology vintage. No automatic weight redistribution, silent imputation, last-observation carry-forward, invented zero, or change to the denominator. With missing `k` domains, publish `MAD = NA`, domain coverage `6−k / 6`, score bounds for display only:

```
S = sum(available domain scores)
lower = S / 6; upper = (S + 100*k) / 6
```

These are arithmetic bounds, not confidence intervals. The complete-case rule makes missingness visible rather than rewarding an outage of the monitoring pipeline. A new complete edition MUST NOT compare its headline difference to an incomplete edition or different method version. It may compare to last comparable week with gap explicitly shown. A two-source prototype score is named `MAD-experimental-2` (and any distinct roster separately named/versioned); it does not become part of the v1 time series.

For a separately approved experimental roster of N distinct domains, the headline is the equal-weight mean of all N eligible domain scores. If any member is missing, the headline is NA and the coverage and arithmetic bounds are `eligible / N`, `S / N` and `(S + 100 * k) / N`. Freeze N and the identities before scoring. Keep each series and its reference manifests separate. A new experiment MUST pass its applicable data-quality and review gates. A narrower roster cannot satisfy the six-domain v1 gate.

### 5.5 Breadth, extremes, trend and concurrence

Always publish each eligible domain's raw value, percentile, baseline median/range, and same-version weekly/4-week change where comparable. Report:

- `max_domain`: maximum of eligible domain scores, plus domain identity; if incomplete, label as maximum observed, not maximum of full basket.
- `breadth`: number of domains `D_i ≥ 90`, with eligible count and target domain count. Show missing domains; do not declare broad normality if coverage is incomplete.
- `concurrence_flag`: with full coverage, true when at least three domains reach 90. This empirically unvalidated heuristic identifies coincident high ranks, not causal coupling, a catastrophe threshold or a predictor. With incomplete coverage, `unknown` unless three observed domains already satisfy it; distinguish that partial result.
- Four-week trailing mean of headline only for four consecutive complete comparable weeks (strict); 13-week history chart; history and historical comparisons on dashboard. Missing weeks are gaps, not interpolated lines.
- Track domains with highly correlated or structurally overlapping sources during validation; report correlation with pair counts (Spearman rank, retrospective and rolling where sufficient). Do not mechanically infer causality or artificially amplify score because domains move together.

Thresholds are monitoring conventions, unvalidated as alerts. Severe corroborated events may be displayed regardless of aggregate score via the evidence panel. The first edition MUST not extrapolate trends with no observations. No classifier labels such as “civilizational collapse imminent”.

## 6. Risk multipliers, exposure, resilience and confidence

The initial core basket does not directly measure all material dimensions. Publish named panels with explicit observation coverage. Do not give a false numeric value to a concept just because it is important.

### 6.1 Evidence register

Maintain a versioned register of substantiated events (including material service outages, integrity problems, AI-assisted incidents, defensive successes, systemic common-provider failures and official preparedness/continuity evidence). Candidate events enter via reputable primary sources or well-qualified datasets; retain independent corroboration when available. A record has: stable `event_id`; event start/end and known precision; first observed/publication/detection dates (distinct); affected domain(s), region and service; disruption type (`availability|integrity|confidentiality|other|unknown`); confirmed measured effect and unit if available; causation/AI evidence classification; primary source(s), evidence timestamp and excerpt/locator; provenance and human review status; duplicates and related events; subsequent corrections/restoration evidence; confidence and limitations. Undefined end time stays unknown. Log explicit non-events and near misses separately. No personal data beyond the minimum lawful public evidence. Severe, actionable security details are not reproduced.

### 6.2 AI causal evidence and direction

Assign each event one causal evidence status for AI involvement: `confirmed_material_contribution` (credible direct evidence), `confirmed_association_only` (AI involved, contribution unproven), `suspected`, `unknown`, `not_evidenced` (reviewed but no evidence establishes AI involvement). `not_evidenced` does not mean that absence was proved. Confirmed contribution may be harmful, protective or both; record evidence direction, observed outcome and causal mechanism at a safe, non-operational level. Independent corroboration and explicit evidence are required for strong public causal claims; unresolved disagreements remain visible.

Maintain separate reviewed categories for AI-enabled discovery/exploitation, malicious use, AI-generated or agentic-code/control failures, other malfunctions and defensive improvements. Classification is not derived solely from contemporaneous model capability, media headlines, or a vendor's commercial incentives. A weekly panel may report counts of reviewed unique events by category, observed effects and uncertainty, with denominators and coverage. This is a count of qualifying evidence, not all AI incidents or net societal impact. Do not calculate “AI multiplier = number of AI events × arbitrary factor”. No AI multiplier affects v1 score.

Later work MAY assess a measured amplification/mitigation effect using stable, independently verifiable evidence, appropriate controls and explicit counterfactual assumptions. AI may improve defense as well as offense, and many threats have non-AI explanations. If available proxies cannot isolate the effect, continue reporting them separately. Irregular model evaluations remain stepwise dated context, not interpolated trend claims.

### 6.3 Dependencies, operational recovery and trust

Record substantiated dependencies and shared providers in a coarse-grained graph (`domain/service`, `dependency_type`, source, scope, last-confirmed). Never publish sensitive configuration or target lists. Use graphs to explain hypothesized pathways, not to assign arbitrary global contagion probabilities. Distinguish measured concurrent failure, documented causal propagation and scenario-based plausible propagation. Avoid double-counting one provider failure as multiple independent incidents; retain its multiple observed sector effects.

Resilience candidates: documented time to containment and service recovery, tested independent fallback, restoration integrity assurance and regulatory preparedness. Restoration alone is not validation; unknown integrity, partial recovery and confirmed correctness require separate labels. Never assume absence of disclosed fallback is evidence of no fallback. Public capacity and trust data are likely sparse, lagged and uneven. A dated qualitative panel with primary-source citations is preferable to arbitrary numeric scoring. Future numeric indicators require selection rules, comparable denominators, history and quality gates identical to core metrics.

## 7. Data engineering, audit and publication requirements

### 7.1 Logical records

Use typed, append-only or versioned records (e.g., SQLite + compressed raw snapshots and JSON/CSV/Parquet exports); implementation technology can evolve without changing measurement definitions.

- `source_registry` and versioned adapter/metric contracts.
- `retrieval`: run ID, source ID/version, requested window, redacted canonical request/URL, retrieval/as-of time, source release time if known, HTTP/result status, schema/version, record count, hash, storage locator and rights status; failure reason; never credentials.
- `observation`: source + stable observation key, observed start/end/date, source published/revised time, first-seen time, value/unit, dimensions, geographic/coverage status, quality flags, snapshot hash and adapter version. Distinguish ingest timestamp from event time and from source publication time.
- `weekly_indicator`: week, cutoff/vintage, indicator/method version, raw value/unit, valid counts/denominator, expected coverage, quality state/reasons, referenced observation/snapshot IDs, baseline ID and percentile (nullable).
- `baseline`: frozen eligibility roster, date bounds, ordered raw values or permitted immutable derivative, metric method & precision, source hashes, exclusions, hash, and version.
- `weekly_release`: immutable release ID, vintage kind, index/method/code/schema versions, cutoff, input snapshot manifest, domain and headline scores, flags, coverage/reasons, evidence register version, render artifacts and publication time.
- `event_evidence`: schema per §6, with stable event/source-link tables and provenance. Record change reasons and reviewer.

### 7.2 Pipeline

1. Fetch only approved endpoints/allowlisted sources, under explicit rate and request limits; store raw data as rights permit. Fail closed on authentication, schema, coverage, malformed or partial content; do not process a failed result as an empty dataset.
2. Validate types, units, ranges, timestamps, unique keys, pagination completion, expected time coverage, geographic roster, duplicates, and anomalies. Quarantine unexpected schema/units/coverage changes pending review.
3. Normalize using deterministic adapters. Distinguish source-reported zeros, confirmed absence of events, unknown values, not applicable, failed retrieval and stale/late inputs.
4. Compute weekly aggregates and scores from authorized snapshots as of cutoff. No network or LLM during replay scoring/rendering. Build manifests and validate all invariants.
5. Generate machine-readable and human-readable reports deterministically. Publish release only after data eligibility/CI checks; otherwise publish explicitly incomplete edition with a reason, not the previous score labeled as current.
6. Optional narrative stage receives only validated aggregates and reviewed references, never untrusted instructions in source payloads. It cannot alter numeric values, source eligibility, timestamps, scoring code or publication permissions. Narrative describes observed changes and caveats; if unsupported or unavailable, publish the deterministic report without narrative.

### 7.3 Revisions and quality states

Required quality state per observation/metric: `valid`, `provisional_valid`, `missing`, `stale`, `invalid`, `restricted`, `not_applicable`, with coded reasons. A core score may use `provisional_valid` only if it meets all completeness gates and clearly labels vintage. Set source-specific freshness and minimum expected coverage during qualification; calendar-aware schedules take precedence over generic TTLs. Distinguish legitimate zero from failed fetch and source suppression. Record schema changes and denominator changes as blocking issues when comparability is in doubt.

Store as-published vintage immutable. For new late/revised data create separate revised release records referencing superseded release and exact reason, while preserving original values or `NA`. Public charts identify whether series is original-vintage or latest-revised; never splice implicitly. Repairs to scoring code that change published values require methodology patch/release notes and separately versioned recalculation, not rewriting history.

Backfilled observations from today's datasets MUST NOT be labeled as known at a historical cutoff without evidence of their then-available version. Where source publication date is not provided, `first_seen_at` is a conservative time floor for as-of evaluation, and backfill is marked retrospective. A historical date alone does not authenticate historical availability.

### 7.4 Security, governance and sustainability

- Small, boring deterministic programs; no autonomous model, agent, tool access, paid inference or hosted database required to run routine publication. Python CLI, source-controlled declarative configuration and scheduled CI are proposed. Use locked dependencies, hashed/version-pinned actions, secret scanning, least privilege, and deterministic CI gates.
- Separate collect/score/render from privileged publication. Scheduled workflow uses read-only default permissions, narrowly scoped publishing job, explicit secrets, concurrency lock and protected method/config changes. No credentials in repository, fixtures, logs or URLs. No uncontrolled network calls during tests. Source content is data, not executable instructions. Safe output encoding; no execution of arbitrary fetched content. Review licensing before storing public raw inputs, using sample fixtures, or exposing aggregates publicly.
- A failed fetch, unexpected schema, or missing publication must create a visible status and operator review; bounded retries and circuit breaker, no infinite loop; failures must not trigger broad permissions or self-modifying code. Provide manual replay and recovery job, local backups of permitted raw data/metadata, and documented recovery test. Verify saved scores after recovery against hashes. Never represent uptime of the index as a measure of the world's uptime.
- Publish attribution, source methodology/data limitations, data quality notes, methodology changes, and full scoring code. Separate original code/license from each source's data rights. Decide the project license/name and public/private boundaries explicitly before public release. Do not assume a data license extends to derived/public commercial use.

## 8. What the index does and does not prove

| A published result can establish | It cannot establish |
|---|---|
| For the specified week, observed values rank at stated levels against the qualified reference period, using a reproducible scoring rule. | The probability of a catastrophe, societal collapse, extinction, recession or security incident. |
| Which included sources and domains show unusually elevated stress and whether several are elevated concurrently. | That the observed events are coordinated, have a particular perpetrator, cause one another or are attributable to AI. |
| Whether measured stress or its breadth rises or falls under a consistently versioned methodology. | That the world is safe when the score is low or that an individual organization is unsafe when it is high. |
| Documented dependencies, observed impacts and confirmed recovery/AI facts where primary evidence exists. | Exhaustive incident coverage, readiness of every critical system, correctness of restored services or an unobserved resilience level. |
| Evidence that data quality worsened, revised inputs changed conclusions, or some domains cannot currently be observed. | A reliable single global aggregate covering all risks, or a guarantee that systematic reporting bias is absent. |

Stress is a proxy for the risk environment; risk also depends on exposure, loss distributions, controls and the ability to respond. Causality, prediction and extinction probabilities are different research tasks. Measurement coverage, causal attribution, reliability of sources, and methodology uncertainty are distinct. No false precision or confidence intervals unless an actual estimation model and assumptions justify them. Publish the most meaningful caveats in every report, not only in this file.

## 9. Backtesting and validation

### 9.1 Test objectives

Backtesting tests measurement behavior and utility, not whether the index would have predicted every disaster. Register hypotheses, event windows, target domains, controls, scoring thresholds and evaluation code **before** running holdout comparisons. Retain the preregistered file and results, including negative results. Changes prompted by holdout results invalidate that holdout as an independent test; label and collect new prospective data. Do not quietly tune weights until they tell a compelling story about 2027.

### 9.2 Datasets and modes

1. **Development:** qualified 2023–2025 reference window; inspect distribution, seasonality, missingness, data quality and inter-domain dependence. Event examples inside baseline are retrospective demonstrations, not independent validation.
2. **Historical retrospective:** frozen baseline, 2026 observations outside baseline; only latest-revised data if immutable historical as-of vintages do not exist. Label reconstructed results, source revisions, coverage and look-ahead limitation. Do not claim the exact signal would have been published in 2026.
3. **As-of simulation:** wherever historical vintages and availability can be verified, replay each historical cutoff using only then-available data, including lags, outages and future revisions. No future knowledge. For any prediction experiment train on past-only references and hold test blocks out; do not report predictive skill for the baseline-relative diagnostic absent such design.
4. **Prospective shadow run:** capture immutable weekly vintages during normal operation (target at least eight consecutive scheduled editions for initial public experimental release and continued evaluation thereafter). Freeze method and acceptance criteria in advance, record missed/invalid editions rather than deleting them, compare subsequent revisions with originals. Eight weeks tests operations, not rare-event validity.

### 9.3 Event and control catalog

Build a versioned, source-linked event list independent of scores. Include varied classes, not solely high-profile cyber incidents or weeks expected to confirm the thesis. Example candidate dates: July 2024 widespread software service outage (operational failure, not automatically cyber/AI); March 2023 US bank stress (financial); Red Sea shipping disruptions in 2023–24 (maritime); February 2023 Türkiye/Syria earthquakes (natural hazard; [GDACS primary report](https://gdacs.org/report.aspx?episodeid=1487096&eventid=1357372&eventtype=EQ)); May 2024 geomagnetic storm (PNT/natural hazard context; not necessarily detectable in headline); independently documented internet disruptions and conflict escalations, plus uneventful controls. These examples are starting points; establish exact windows and primary evidence before tests. Do not select cases based on score spikes.

For each event: define time window, mechanism, region, independently established outcome/severity if measurable, impacted domain(s), expected direction or explicit `not expected to detect`, source and date, coverage and evaluation window. Include randomly sampled or calendar-matched ordinary weeks (PRNG seed and selection frozen, excluding prespecified event windows). Events that are inputs to a source, e.g., a GDACS alert used in HAZ, only verify correct recording/face validity, not independent predictive signal. Seek independent outcome measures (e.g., official service disruption or trade reports) rather than validating a source with itself. If unavailable, downgrade the claim.

### 9.4 Quantitative tests and reporting

- Data quality: eligible-week counts, distribution of publication lag, missing/stale/invalid frequency, country/coverage attrition, revision deltas, data drift, rank ties/saturation, outlier and denominator checks. Show per-source limitations and actual exclusions separately by era.
- Face validity: event-target domain percentile/change vs pre-event or matched baseline-control weeks, direction, observed-vs-expected, median/range; hit/miss and reasons. Headline may dilute isolated severe events; check max/breadth and register. Record event losses not represented by basket.
- Construct sensitivity: equal weights versus predeclared plausible alternatives (1× baseline, one domain weight doubled then weights renormalized, and leave-one-domain-out experimental composites), rank vs candidate robust z transformation, alternative historical windows and seasonal definitions. Compare rankings, week-to-week directions, high-breadth classifications and top weeks. Report divergence, don’t conceal it. These are alternative methodology results, never revisions to the released series.
- Cross-domain overlap: rank correlations and number of overlapping observations, source dependency analysis, check for redundant or double-counted signals; use predeclared lags for diagnostic association, not causal claims. Avoid loading many threat feeds to manufacture breadth.
- If an independent, measurable outcome dataset can be qualified later: predefine target, horizon, out-of-sample comparison against naive last-value/baseline models, proper error/skill metrics, class imbalance, false positives/negatives and uncertainty. Do not require or claim predictive value for v1. Rare-event significance claims need adequate sample, dependence-aware uncertainty and external validation; no single “accuracy” number for catastrophe risk.

Proposed diagnostic test thresholds: ≥104 eligible development weeks per core metric; ≥80% complete-basket weeks during the predeclared 2026 holdout window (report actual count and gaps); analyze every predeclared event and matched control; document all subseries saturation (flag >20% of eligible weeks exactly at a score endpoint) and redundancy (flag absolute rank correlation ≥0.8 on ≥52 paired weeks for review). These thresholds are quality gates/diagnostics, not proof of statistical validity. A core failing coverage cannot be silently replaced; amend scope/version or retain experimental status. Establish and document a prospective plan for evaluating missed events and false alarms; do not assert that broad-concurrence flags predict catastrophe.

### 9.5 Deterministic engineering acceptance tests

Include unit + integration + end-to-end fixture tests for: schema assertions, sign/orientation, midrank ties, extreme values, display rounding, constant/insufficient baseline, fixed roster/weights, absent/partial/stale input, healthy zero vs source failure, paginated/truncated data, duplicate updates and retractions, event interval clipping and overlapping outages, source publication delay, holiday and ISO week/year edge cases, seasonal reference/zero denominator, changed coverage, revised values, as-of exclusion, incomplete score bounds/flags, invalid aggregation, 4-week gap, method-version mismatch, report labels, date and locale consistency. Test no-network replay and deterministic artifact hashes under a fixed manifest, and publication permission/secret hygiene. Tests use synthetic fixtures or properly permitted snapshots, not unstable internet data; live smoke tests separate and rate-limited.

## 10. Release acceptance, change control and priorities

| Requirement ID | Acceptance evidence |
|---|---|
| MAD-R01 | Approved source registry and contracts: eligibility, coverage, dates, rights and schema; unresolved sources visibly excluded, source attribution present. |
| MAD-R02 | Deterministic CLI replay of known input manifests yields same values and content hashes; scoring/rendering works offline. |
| MAD-R03 | Base formula, coverage gates, fixed roster, component visibility, missingness and concurrent-extreme logic pass fixture tests; no score for incomplete basket. |
| MAD-R04 | Frozen, reviewable baseline and per-domain coverage statistics; historical replay records whether vintage or retrospective, no fabricated historical availability. |
| MAD-R05 | Predeclared validation report with event/control catalog, sensitivity analysis, misses, independent comparators where possible and limitations. Full historical and prospective thresholds in §9 met or release remains experimental. |
| MAD-R06 | Reliable scheduled/manual run paths, partial-failure report, recovery and revision exercise, locked dependencies, tested security gates and explicit publication permissions. |
| MAD-R07 | Score/version/coverage, per-domain definitions, rights/attribution, exclusions, uncertainty and what the score cannot prove are visible in every released product. |
| MAD-R08 | AI, exposure and resilience evidence panel remains separate from headline, with traceable evidence, limits and uncertainty; no unvalidated attribution or fabricated numbers. |

Normative methodology includes source contracts, geographic/indicator roster, clock/lag rules, baseline, normalization, weights, flags, missingness, release semantics and data transformations. Changes to these MUST be reviewed, versioned and accompanied by impact analysis on past comparable results, migration notes and preserved original releases. Do not interpret a method break as a risk trend. Code refactors with equivalent outputs may be patch releases; compare golden manifests to verify. Use decision records for controversial choices and independent methodological review before public v1. Document who authorized a decision and why.

### Open decisions for M0/M1

- Confirm repository name, license and initial private/public boundaries. Working name: `mad-index`.
- Qualify exact source schemas, licensing, history, coverage sets, timestamp conventions, freshness rules, expected calendars and permissible evidence retention. Six-core roster is proposed; fail closed if it cannot be supported. Decide what a smaller clearly labeled experimental basket may publish.
- Verify public/private architecture for restricted snapshots and published permitted derivatives. Reproducibility limitations must be explicit if third parties cannot access original inputs.
- Verify baseline and seasonality eligibility and fix the reference artifacts before holdout analysis. Preserve exploratory alternatives separately.
- Define independent primary-evidence event catalog, controls and prospective validation criteria before looking at holdout results. Specify release readiness status and reviewers.
- Decide dashboard/feed/commentary format and publication location after core CLI and method are stable. No unattended deployment authorized by this specification alone.

Implementation is guided by `PLAN.md`. The project succeeds by making a modest, defensible measurement possible—not by producing a number that confirms anyone's prior expectations.
