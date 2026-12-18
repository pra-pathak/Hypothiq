# Hypothiq — Master Project Plan
**Brand:** Hypothiq | **Tagline:** From hypothesis to confident decisions.  
**Version:** 1.0 | **Status:** Proposed implementation specification  
**Product:** Experimentation, statistical inference and causal decision intelligence platform  
**Initial vertical:** Consumer technology / Indian e-commerce and quick commerce; reusable across SaaS, marketplaces, fintech and other digital products.

> **Codex directive:** Read this file fully. Implement one milestone at a time; preserve the statistical contracts and data-governance rules. Never invent experiment results, real user traffic, datasets, benchmarks or deployments. Record deviations in architecture decision records (ADRs). Never silently change the estimand or testing method.

## 0. How to read this plan

- [V] Verified from cited documentation or research; vendor descriptions are not independent performance tests.
- [D] Proposed design/engineering decision.
- [H] Product hypothesis requiring validation.
- [T] Target, not a measured result.
- [S] Synthetic illustrative data, not actual company behavior.
- [U] Unresolved assumption.

No real experiment has been run for this plan; no data access, model performance, cost saving or user outcome is claimed. Hypothiq is the user-selected working brand; trademark and domain availability have not been verified. The initial use case and timeline are proposals.

## 1. Product vision and PRD

### 1.1 Problem

[H] Early-stage product teams often have access to experiment data but lack an integrated workflow for planning, checking validity, interpreting uncertainty and recording a rollout decision. A spreadsheet or significance calculator might return a p-value without addressing sample ratio mismatch (SRM), exposure bias, missing outcomes, multiple testing, premature stopping or practical value.

The key job is not "tell me if B wins". It is "help me decide whether, for whom, and under what conditions a proposed change should be shipped, and show why that conclusion is justified."

### 1.2 Product proposition

Hypothiq will convert a product hypothesis into a structured, auditable experiment report:

1. Design and lock a hypothesis, assignment scheme, metrics, minimum detectable effect (MDE), guardrails and stopping rule.
2. Estimate sample size and experiment duration using explicit assumptions.
3. Import authorized assignment and outcome data (or run an explicitly simulated scenario).
4. Run data integrity and experimental validity checks.
5. Calculate effect sizes, uncertainty and statistical tests using a deterministic engine.
6. Explore segments and, where justified, estimate heterogeneous treatment effects.
7. Translate verified results into a decision brief with caveats and suggested follow-up.
8. Have a human review, accept, defer or reject the recommendation and retain experiment learnings.

**Core promise:** Statistical integrity before AI interpretation. The LLM is never the calculator or final decision maker.

### 1.3 User personas (hypothetical)

| Persona | Job to be done | Typical workaround [H] | Success criterion [T] |
|---|---|---|---|
| Primary: Associate PM / growth PM | Plan A/B tests and decide what to ship | Spreadsheet, analyst requests, dashboards | Can produce a correctly scoped decision brief with uncertainty and guardrails |
| Product analyst | Clean experiment data, run tests and explain results | SQL, notebooks, manual report | Can reproduce results from versioned inputs and catch invalid experiments |
| Founder / growth lead | Allocate limited traffic and engineering resources | Intuition or simple conversion comparisons | Understands power, practical effect, opportunity cost and recommendation limits |
| Data scientist | Study treatment heterogeneity and improve estimator precision | Custom notebooks | Can compare uplift models on unseen randomized data, with honest limitations |

Research plan: interview 5–8 product/analytics practitioners [T]. Ask for the last experiment they analyzed, what went wrong, decision ownership, traffic constraints, tool use, and how they handle contradictory metrics. Ask permission before observing proprietary material. Test whether users can distinguish "not significant" from "no effect." No interviews or market validation have occurred yet.

### 1.4 Goals

| Goal | Proposed measurement |
|---|---|
| Improve experiment validity | 100% specified blocking synthetic faults caught in deterministic tests |
| Reduce time to a decision-ready report | [T] 30% lower median time than matched manual spreadsheet/notebook workflow; report actual sample and limitations |
| Support explainable decisions | [T] Every reviewed recommendation links to immutable analysis, effect, uncertainty, guardrail status and human rationale |
| Demonstrate mathematical and ML depth | Monte Carlo calibration, estimator benchmark and treatment effect model benchmark |
| Make analysis reproducible | Same dataset checksum, plan/model/config and implementation version produce same result within numerical tolerance |

Non-goals for v1: replacing enterprise feature-flag or event pipelines, running live experiments on external apps, automatically rolling out features, proving causal effects from arbitrary observational uploads, real-time experimentation at internet scale, custom SQL execution, autonomous treatment targeting, billing or regulated/high-stakes experimentation.

### 1.5 North star, functional metrics and guardrails

North-star candidate: number of valid experiment decisions reviewed per active workspace per week. Count only decisions with a completed validated analysis and explicit human rationale. For portfolio pilot, report absolute counts.

| Metric | Definition / event |
|---|---|
| Activation | workspace with locked plan + successful analysis / new workspaces |
| Time to decision | plan locked → first reviewed decision; separate upload/processing latency |
| Validity intervention rate | experiments with blocking fault detected / imported experiments; not inherently desirable to maximize |
| Decision traceability | reviewed decisions with snapshot, primary effect, uncertainty, guardrail status and author / reviewed decisions |
| Task success | test participant completes design → interpret → decide correctly without moderator |
| Copilot factual support | supported claims / evaluated claims, plus numeric exactness and abstention |
| Reliability | failed jobs, p95 latency, cost per copilot query, cross-tenant violations |
| Misinterpretation | participants choosing rollout after invalid/inconclusive/failed guardrail example (should decrease) |

Track only safe metadata; no personal user IDs or raw event rows in telemetry. Establish actual baselines before claims.

## 2. Competitive research and positioning

### 2.1 Verified landscape

Official vendor documentation and research consulted; NV means not verified, NOT absent. No commercial pricing or feature entitlement claim.

| Competitor | Documented capability [V] | Implication [D] |
|---|---|---|
| Statsig | Detects SRM via exposure counts; documents CUPED and sequential testing [R1–R2] | Health checks and advanced estimators are existing standard features; cannot claim novelty. |
| Eppo | Traffic diagnostics and SRM; regression-based variance reduction [R3–R4] | Strong statistical platform; expose diagnostics, estimator assumptions and caveats clearly. |
| GrowthBook | Frequentist and Bayesian analysis, dimension breakdowns and experiment planning guidance [R5] | Simply adding two statistical methods is not differentiation. |
| Amplitude Experiment | Sequential inference and threshold handling; supports tests on binary and continuous metrics [R6] | A live test dashboard is insufficient as positioning. |
| Optimizely | Result confidence intervals, multiple metric/variation false-discovery controls [R7–R8] | Explicit multiplicity and priority of primary/secondary outcomes matter. |

| Capability | Statsig | Eppo | GrowthBook | Amplitude | Optimizely | Hypothiq planned |
|---|---|---|---|---|---|---|
| SRM diagnostic | Yes | Yes | NV | NV | NV | P0 |
| Frequentist inference | Yes | NV | Yes | Yes | NV | P0 |
| Bayesian analysis | NV | NV | Yes | NV | NV | P1 |
| CUPED / covariate adjustment | Yes | Yes | NV | NV | NV | P1 |
| Sequential method | Yes | NV | NV | Yes | NV | P2 |
| Multiple-testing controls | NV | NV | NV | NV | Yes | P0 primary + labeled exploratory, P1 Holm |
| Upload-first, transparent decision workflow | NV | NV | NV | NV | NV | P0 |
| Uplift-model evaluation sandbox | NV | NV | NV | NV | NV | P1 |

Do not imply that competitors lack unverified capabilities. Deeper hands-on trial is a future research task.

### 2.2 Differentiation hypotheses

| Hypothesis | Hypothiq implementation | How to test |
|---|---|---|
| [H] Small teams want an analysis-first workflow without SDK/warehouse integrations | Import assignments/outcomes or aggregate counts, clear provenance, immediate design/health checks | Observe whether 5 users can bring authorized files and produce reports |
| [H] Users make fewer incorrect launch decisions with validity-first UI | Block invalid experiments, distinguish benefit/non-inferiority/equivalence/uncertainty, show rationale and method | Compare user interpretations against a calculator baseline |
| [H] Statistical learning is valuable in product teams | Interactive power/MDE and simulation sandbox, method cards, known-truth Monte Carlo | Check interpretation before/after using tool |
| [H] Data scientists need a practical causal ML bridge | Treatment-effect evaluation using held-out randomized experiments and policy simulation | Compare T-learner with naive response targeting and constant-treatment baselines |

**Positioning [D]:** For lean product and growth teams, Hypothiq is an experiment decision workbench that designs defensible tests, verifies evidence quality, quantifies impact and turns results into human-reviewed launch decisions. In the portfolio, its distinction is the integrated implementation and transparent evaluation, not a claim of uniqueness.

## 3. Use case and experimental stories

Initial fictional consumer-commerce service, "DemoCart", not a real brand. Build generic domain and metrics.

### Case A: Checkout redesign (P0)
- Hypothesis: reducing steps in checkout raises purchase conversion per assigned eligible user.
- Unit: user; 50/50 randomization; analysis: intention-to-treat (ITT).
- Primary: purchased within 7 days of assignment (binary).
- Practical benefit threshold: +1 pp [S]. MDE for design +1 pp; MDE and practical threshold are conceptually separate inputs even if equal here.
- Guardrails: refund/cancellation event per assigned user and checkout error incidence. Ratio per purchase is secondary/descriptive because purchase itself can be treatment-affected; label denominator.
- Fixed target N and minimum planned duration; final data cutoff after full outcome maturation.
- Decision: use validated primary interval and guardrails, not point estimate alone.

### Case B: Onboarding messaging (P1)
- Primary: activation within 7 days.
- Segment: pre-assignment new/returning account indicator or device class, not treatment-induced engagement.
- Hypothesis: benefit may differ by pre-specified user type; interaction estimate and exploratory adjusted comparisons.

### Case C: Promotional messaging uplift (P1)
- Randomized marketing treatment with binary conversion.
- Compare targeting based on predicted conversion vs incremental treatment effect.
- Offline policy value estimate on unseen randomized holdout; no actual campaign actions. Demonstrate how high-propensity buyers need not be high-uplift buyers.

### Case D: Invalid experiments (P0)
Fixtures with SRM, duplicate IDs/conflicting assignment, missing outcome windows, treatment-specific logging, post-treatment filters, low power, and a statistically significant but practically small lift. Use to show the platform refuses unsupported conclusions.

## 4. Feature scope and acceptance criteria

P0 = required; P1 = after P0 tests pass; P2 = later. Defer instead of producing fake or untested features.

| ID | Module | Priority | Acceptance criteria |
|---|---|---|---|
| F01 | Workspaces and experiment library | P0 | Private scoped workspace, create draft, list status, audit history; read-only synthetic demo. |
| F02 | Experiment designer | P0 | Lock versioned plan with hypothesis, metric, outcome window, unit, allocation, alpha/power, MDE/practical threshold and stopping rule. Changes create new version and mark retrospective. |
| F03 | Power calculator | P0 | Binary/continuous fixed-horizon equal or unequal allocation; correct units, integer ceiling, duration and missing input handling; benchmark against reference. |
| F04 | Data import | P0 | Unit-level CSV with mapping and validation; optional restricted aggregate binary mode; provenance, checksum, dedup and row counts. |
| F05 | Validity diagnostics | P0 | SRM on assigned units, assignment conflicts, outcome completeness and timing, invalid types, mismatch against design; blocking flags prevent automated recommendation. |
| F06 | Statistical engine | P0 | Effect in pp/raw units and relative lift when meaningful; proper intervals/test, deterministic versions; invalid data abstains. |
| F07 | Decision engine | P0 | Explicit thresholds, guardrail non-inferiority and uncertainty; deterministic recommendation categories; human approval. |
| F08 | Simulator and charts | P0 | Seeded A/A, A/B, missingness and SRM fixtures; compare results to simulation truth; no live traffic claims. |
| F09 | Segment explorer | P0 descriptive; P1 inference | Pre-treatment segments only; N, effect and CI, interaction/adjustment, sparse suppressions; exploratory warning. |
| F10 | Bayesian results | P1 | Beta-Binomial two-arm binary outcome, prior and posterior sensitivity, calibrated fixed decision rule. |
| F11 | CUPED | P1 | Valid pre-treatment covariates and variance reduction evaluation; report adjusted and unadjusted effects. |
| F12 | Causal ML / uplift lab | P1 | Separate train/dev/test randomized data, baseline comparison, AUUC/Qini/policy value uncertainty and leakage tests. |
| F13 | AI copilot | P1 | Grounded on computed artifacts and method cards; no invented numeric claims, validated citations, abstention. |
| F14 | Sequential tests, multi-arm / cluster randomized | P2 | Only after independent calibration and dedicated estimand specification. Never apply fixed-horizon p-values continuously. |
| F15 | SDK/warehouse integrations | P2 | Permissioned integrations, validated assignment and exposure instrumentation. |

### 4.1 User stories

**Designer**: PM creates hypothesis, selects target direction and threshold, inputs baseline rate, traffic and expected exclusions, views power curve and sample estimate, adds guardrails, accepts limitations and locks plan before seeing outcomes. Plan hash recorded.

**Analysis upload**: Analyst imports data, maps fields and documents assignment source, validates counts and timing, views row-level errors, confirms snapshot. If outcome windows incomplete, analyze only once planned maturation reached; preview descriptive counts only. A plan built after seeing data is retrospective/exploratory.

**Diagnostics**: User sees passed/failed/unknown checks with actual counts, thresholds, reasons and suggested investigation. Unknown randomization/coverage is not a pass. No one-click "ignore SRM and declare winner."

**Report**: User sees variant N/events, effect, CI, test assumptions, p-value (if valid), primary vs guardrails and recommended next action. Each chart has accessible table, metric definition and run ID.

**Decision memo**: Human selects ship / phased rollout / iterate / stop / investigate / inconclusive, enters rationale, acknowledges deviation from automated recommendation if applicable; no actual rollout performed. Export Markdown and CSV summary with plan, snapshot, diagnostics, results, decision and caveats.

### 4.2 User flow

```mermaid
flowchart TD
 A[Create experiment] --> B[Define hypothesis and metrics]
 B --> C[Power and duration calculator]
 C --> D[Lock plan]
 D --> E[Import permitted data or run synthetic simulation]
 E --> F[Validate assignment and outcomes]
 F --> G{Valid and mature?}
 G -->|No| H[Investigate / wait / repair]
 H --> E
 G -->|Yes| I[Deterministic statistical report]
 I --> J[Guardrails and practical thresholds]
 I --> K[Explore pre-treatment segments]
 J --> L[Decision recommendation]
 K --> L
 L --> M[Human review and memo]
 M --> N[Experiment archive]
```

## 5. Statistical analysis plan: non-negotiable contract

### 5.1 Supported estimand and designs

P0 supports two parallel randomized variants, independent user-level units, no interference assumption, fixed-horizon final analysis. Treatment is assignment, not actual exposure. Primary estimand = ITT mean difference in declared outcome over predeclared eligibility cohort and fixed maturation window. For binary endpoint, B rate minus A rate. For continuous endpoint, difference in average per assigned user. Distinct rows are not necessarily independent; reject repeated users, household/region cluster randomization, switchbacks, crossover and event-level pseudo-replication until a dedicated method exists. Do not claim causal effects for observational/self-selected group data; label descriptive only.

Assignment must precede outcomes and feature measurement. Analyze all randomized eligible users (including non-exposed), not only users who completed a funnel or clicked treatment. Exposure is quality diagnostic, not primary inclusion condition. No post-treatment conditioning. Randomization source and eligibility are supplied/attested; passing diagnostics does not prove randomization.

### 5.2 Experiment plan fields

- experiment ID/name, hypothesis, proposed intervention and expected mechanism
- population, eligibility and randomization unit; assignment algorithm/source, assignment ratios, cohort entry dates; stable variant IDs
- primary metric name, type binary/continuous, units, intended direction, numerator/denominator and exact window; one primary metric
- guardrails with direction (higher/lower better), non-inferiority margin in raw units, and intended error-rate family
- secondary/exploratory metrics, pre-specified segments and covariates
- baseline mean/proportion, SD for continuous, alpha, desired power, MDE (absolute), practical threshold, allocation, planned N, minimum duration, max duration, outcome maturation and expected eligible traffic
- fixed-horizon analysis, expected data cutoff, missingness treatment, exclusion rules (pre-assignment only), outlier policy (predefined, not after inspecting arm results)
- plan version, locked_at, hash, whether outcome data already viewed, analyst approval

Treat significance threshold, MDE and practical threshold separately. MDE is the effect at which chosen power is targeted, not smallest observed effect. Practical threshold reflects decision value. P0 two-sided primary tests; don't change to one-sided after viewing results. Confirmatory inference requires pre-specified locked plan, valid data and final horizon; retrospective upload may be analyzed but clearly exploratory/unverified design provenance.

## 6. Experiment design and power engine

### 6.1 Binary endpoint

For proposed equal allocation, pA baseline, pB = pA + signed absolute MDE, pbar = (pA+pB)/2. Approximate per-arm N:

n = [ z_(1-alpha/2) sqrt(2*pbar*(1-pbar)) + z_power sqrt(pA*(1-pA)+pB*(1-pB)) ]^2 / (pB-pA)^2.

For unequal allocation ratio r=nB/nA, use a vetted two-proportion power routine (statsmodels [R12]) or solve numerically using appropriate pooled null/unpooled alternative variance; validate allocation-specific power via simulation. Round each arm up; verify achieved approximate power after rounding. Do not silently mix Cohen's h arcsine approximation with raw-proportion normal approximation: version and label chosen routine. Inputs 0<pA,pB<1, positive MDE, 0<alpha<1, power>0.5 and <1, allocation positive. Reject impossible rates, zero/NaN and extreme rare-event approximation warnings. For small/rare outcomes use simulation or defer; no false precision.

Continuous (equal allocation normal approximation): n = 2*(z_(1-alpha/2)+z_power)^2*SD^2/delta^2, with common planning SD. Prefer statsmodels t-test power root solve with equal-SD assumption; actual analysis Welch. For unequal allocation or heterogeneous variance, state method/assumptions and validate via simulation. Require SD >0, delta>0.

Duration = ceil((nA+nB)/eligible randomized units per day) + outcome-window maturation, with allocation-specific checks: max(ceil(nA/(traffic*shareA)), ceil(nB/(traffic*shareB))). If traffic varies, model schedule; planned duration at least min calendar period, round up to planned business cycle where user chooses; avoid declaring known duration when traffic unknown. Adjust planned total only for pre-assignment eligibility and anticipated lawful missingness; missing outcomes remain a bias issue, not solved by sample inflation. Do not stop when p<alpha.

### 6.2 UX and simulation

Input baseline and MDE in absolute percentage points or relative %, explicitly convert e.g. baseline 10%, relative 10% = 1 pp. Show target per arm, total, achieved power estimate, daily traffic and enrollment plus maturation days. Plot power against N and MDE against N; label assumptions. Warn if chosen sample impossible, rare outcome, disproportionate allocations or planned maximum too short. Allow sensitivity scenarios preserving all inputs. Compare expected vs realized N on analysis report. No post-hoc observed power metric.

Synthetic example [S]: pA=.10, pB=.11, alpha=.05, power=.80, 50/50. Approximate sample about 14,751 per arm (verify exact method in code). A .01 absolute lift = 1 percentage point and 10% relative at baseline .10. At 1,000 eligible assigned users/day, enrollment about 30 days plus maturation. This is illustrative, not measured traffic; actual calculator recomputes.

## 7. Data strategy, schema and validity gates

### 7.1 Data sources and permitted use

| Source | Purpose | Restrictions |
|---|---|---|
| Seeded synthetic randomized trials | Main reproducible case study; known causal effects and fault injection | Explicit fictional demo labels on pages, exports and screenshots |
| User-owned randomized experiment export | Real product workflows if available | Confirm authority, purpose, retention, anonymization, data-sharing and model-training rights |
| Criteo uplift dataset [R9–R10] | Advanced randomized marketing uplift model benchmark | Check version, dataset license, use and redistribution terms before downloading; anonymized and subsampled; not actual original incrementality or consumer checkout data |
| Hillstrom email challenge [R11] | Smaller marketing uplift dataset candidate | Confirm use/redistribution rights before downloading; map treatment arms separately or pre-specify comparison; no implied permission from repository |
| Public A/B CSV repositories | Optional verification fixtures only | Check provenance, randomization and license; not automatically causal |

Criteo's dataset description documents randomized incrementality test construction, treatment, exposure and conversion/visit outcomes, anonymized features, and nonuniform subsampling [V]. Do not equate treatment with exposure. Exact release sizes conflict across descriptions; verify downloaded version and checksum, report actual counts. Criteo's original business effect cannot be inferred from its intentionally transformed dataset. For any dataset, verify actual randomization protocol, propensity information and sampling; if known randomization probabilities are unavailable or selection distorts them, limit policy-value claims and report as benchmark rather than deployment-ready targeting.

No dataset fetched or cleared by this plan. Day 2 gate: if no permitted real dataset, ship synthetic suite plus optional approved public benchmark; no real company data invented. Public availability does not equal permission. Collect no personal data unnecessarily. For Indian data, verify applicable privacy requirements, processing rights and source contracts; not legal advice.

### 7.2 Unit-level CSV (P0 preferred)

```csv
unit_id,variant,assigned_at,outcome_observed_through,converted,outcome_value,guardrail_error,pre_value,device_at_assignment
demo_001,A,2026-10-01T08:00:00Z,2026-10-08T08:00:00Z,0,0,0,0,mobile
demo_002,B,2026-10-01T08:01:00Z,2026-10-08T08:01:00Z,1,150,0,80,mobile
```

[S] Fictional rows. One row per assigned unit, not event. Required ID, variant, assignment time, observation coverage timestamp and configured primary outcome. For binary 0/1; for continuous finite value, enforce declared domain. Guardrails and pre-treatment columns optional only if explicitly not required by plan. Distinguish null/missing from 0 and complete observed window with no event; missing outcome cannot be converted to zero. Store no email/phone/name/order details. Hash unit identifiers with workspace-specific secret (HMAC) if input is pseudonymous; hashing is not anonymization. Opt out of raw identifier ingestion if no authority. Dates UTC; UI timezone configurable.

P0 unit CSV supplies already aggregated per-unit outcomes aligned to the specified window; the provider must attest outcome derivation and coverage. Rows cannot prove event timestamps or exact randomization; mark attested vs directly verified. P1 raw event ingestion may join assignment to events in window after validating event IDs, duplicates and coverage; not necessary for core MVP.

### 7.3 Aggregate mode

Accept counts for each arm: assigned N, observed eligible N, converted successes; expected allocation; pre-specified outcome definition and timeframe. Require 0<=successes<=observed<=assigned, integer; no variance guessed. Descriptive or restricted binary fixed-horizon inference only when all outcomes observed and assignment attested, explicit limitations that per-unit duplicates, timing, missingness and independence cannot be verified. No CUPED, segment or uplift analysis with aggregate-only input. No actionable "ship" recommendation if required guardrails/validity checks unknown.

### 7.4 Data manifest

```yaml
dataset_name: demo_checkout_v1
kind: synthetic
origin: seeded_fixture
provider: Hypothiq
license_or_permission: fictional data
allowed_uses:
  analyze: true
  train: true
  export: true
  external_llm: false
randomization_unit: user
assignment_source: generator
expected_allocation: {A: 0.5, B: 0.5}
outcome_window_days: 7
coverage_verified: true
collected_at: ISO-8601
checksum_sha256: computed
generator_version: v1
seed: 42
```

Real source manifest defaults permitted uses false pending approval. Capture version, code/license URL, column definitions, analysis and redistribution rights, provenance, known exclusions and sampling method. Keep original upload only transiently (target within 24h), no raw IDs in logs. Retain pseudonymous records default 90 days [D], owner-configurable; delete rows, embeddings/caches, model artifacts trained on affected data where applicable, snapshots and results or invalidate as required; document backup expiry and limits for already exported reports.

### 7.5 Import pipeline

1. Upload bounded file (P0 target 50 MB and 100k rows; larger Criteo benchmark offline chunked).
2. Map columns and validate types/schema, show redacted preview and permission attestation.
3. Reject ambiguous variant mappings and unknown metrics; check duplicate unit rows. Exact identical duplicate may be deduplicated with counts; conflicting assignments or conflicting outcomes block, require corrected source rather than choosing arbitrarily.
4. Check assignment against requested cohort, variant and locked plan. Identify early/late rows; exclude only per predetermined rules and retain counts.
5. Check whether outcome window fully matured and observation reliable, whether zero means observed zero. Invalid date/missing required fields block. No treating dropped units as absence.
6. Freeze plan/manifest/dataset hash, row membership, code version and run config. Analysis only ready snapshot. Re-upload creates new snapshot, not overwrite.
7. Durable worker processes snapshot, records diagnostics, computes statistics only for permitted valid method; report error state and retry safely. No raw sensitive data external provider.

### 7.6 Diagnostics and blocking policy

| Check | Method | Status/action |
|---|---|---|
| Assignment integrity | Distinct eligible assigned IDs, expected variants, no conflicting row/arm | Conflict or invalid variant blocks |
| SRM | Pearson chi-square vs planned allocation on assigned unit counts, df=k-1; exact binomial for two arms when expected cells small | Default p<.001 [T] blocks confirmatory decision; configurable pre-lock. Investigate causes, no automatic reweighting. |
| Exposure imbalance | Compare exposure/assignment by arm if available | Warning/diagnostic; ITT still uses assignment; investigate missing exposure |
| Outcome completeness | Observed/assigned counts per arm, missingness and reason | Required primary missing or differential missingness blocks P0 causal recommendation; show descriptive/sensitivity only |
| Timing / maturation | Assignment before outcome window; observed through required horizon, freeze cutoff | Final stats withheld if pending; early reports descriptive |
| Eligibility / post-treatment | Check documented filters, feature timestamp and cohort definition | Unknown/conflict blocks strong causal claim; treatment-dependent filters prohibited |
| Randomization evidence | Attestation plus pre-assignment covariate balance, standardized mean differences (SMD) | Covariate imbalance is warning, not automatic proof; randomization unknown → descriptive |
| Sample size | Compare actual count per arm with planned; minimum counts for method | Under target: wait or explicitly inconclusive; no significance shopping |
| Data consistency | Success counts, valid ranges, no duplicate, no impossible timestamps; source checksum | Blocking invalid values |
| Multiplicity / plan deviation | Lock time, number of outcomes/arms/looks, unplanned slices | Exploratory/retrospective warning and block confirmatory claim if changed |
| Interference/cluster | Declared unit and dependence/cross-over evidence | Unsupported design: no independent-unit CI/p-value |
| Metric direction and guardrails | Plan versions, outcomes observed, complete data | Missing required guardrail blocks shipping recommendation |

SRM is a symptom, not proof of specific root cause; passing it cannot certify randomization [R1, R3, R13]. For small counts exact tests must be explicit. Diagnostics are PASS, WARN, FAIL, UNKNOWN, NOT_APPLICABLE with reasons and affected counts. Unknown critical validity must never be treated as PASS. Suggested investigation: verify assignment logging/eligibility, dedup, missing events, experiment configuration, exposure cohort and traffic source; corrected data creates new version.

## 8. Statistical inference engine

### 8.1 Binary outcome

Given nA,nB distinct observed assigned units and xA,xB successes; pA=xA/nA, pB=xB/nB; delta=pB-pA; relative lift=delta/pA only if pA>0, otherwise null with note. Show absolute percentage-point effect and relative percent separately. No converting sample effect to revenue without transparent assumptions and valid metrics.

Default test two-sided pooled two-proportion z-test under H0 equality when both arms' expected successes and failures under null adequate (threshold >=10 [D conservative]). z=(pB-pA)/sqrt(p_pool*(1-p_pool)*(1/nA+1/nB)); p_pool=(xA+xB)/(nA+nB). Two-sided p=2*tail(|z|). Use stable SF not 1-CDF subtraction. Report unpooled score-based/Newcombe difference interval (statsmodels validated implementation); note test and interval methods differ and may not perfectly align near threshold; decision uses predeclared CI conservatively, no method switching. For sparse tables use predeclared Fisher exact two-sided equality test with Newcombe/Wilson difference interval; label different test, avoid interpreting Fisher p-value as CI for odds or risk ratio. If all observations identical, explicitly note zero events/degenerate estimate, no divide-by-zero, appropriate interval if supported and no unsupported significant claim. Confidence 1-alpha. Do not report a confidence interval as probability the true effect lies inside it.

### 8.2 Continuous outcome

Aggregate at randomized unit then use Welch independent-sample t-test and Welch-Satterthwaite df/CI. delta meanB-meanA, SE=sqrt(sA^2/nA+sB^2/nB), df via Welch formula; estimate and CI. Validate finite values, n>=2 and nonzero SE; suppress invalid inference otherwise. Inspect skew/outliers and missingness with pre-specified rules; report mean/SD/median descriptively. For heavy-tail or small samples, warn approximation unreliable, optional pre-specified stratified-by-arm unit bootstrap at P1 with documented statistic and seed; don't select method by observed p-value. Outlier trimming/winsorization only locked prior to analysis, report sensitivity and changed estimand. Ratio metrics, medians and dependent data are P2, not naive t-tests on events.

### 8.3 Fixed horizon and multiple testing

P0 only final confirmatory look after planned N, minimum duration and complete maturation. While running show counts and coverage (no actionable p-value/CI winner signal; optionally clearly descriptive point estimate). If user stops early or changes metric/plan after seeing outcomes, mark exploratory; no classical p-value claim under optional stopping. Sequential or group-sequential designs P2 require predeclared method, alpha-spending schedule, independently simulated type-I error and correct intervals. A Bayesian posterior is not automatically a free pass for repeated decisions; calibrate decision rules including stopping.

One primary metric and A/B comparison has its predeclared alpha. Secondary and unplanned segment results are exploratory, not launch criteria without independent validation. P1 for predeclared family: Holm-adjusted p-values and compatible simultaneous bounds (e.g. conservative Bonferroni intervals; clearly label). Guardrails use one-sided non-inferiority bounds with predeclared family alpha allocation; require every required guardrail passes. To keep conservative, Bonferroni alpha_g/m one-sided each; never apply unadjusted individual guardrail decisions if family configured. P0 implement this simple guardrail family. Avoid interpreting non-significance as safety. Do not rank groups by p-value.

### 8.4 Segmentation

Use only pre-treatment attributes (device at assignment, cohort, region with permission). Describe effect and N per segment, suppress small cells (e.g. n<30 per arm and privacy threshold configurable). Marginal differences in significance don't imply effect heterogeneity: P1 use pre-specified treatment × segment interaction regression with robust SE; adjust family multiplicity or label exploratory. Warn small subgroup denominators, correlated tests and possible Simpson's paradox due to mix. Do not automate rollout to sensitive demographic segments; no sensitive attribute inference. Segment results cannot override failed primary or validity checks.

### 8.5 Bayesian A/B (P1, separate interpretation)

For binary outcomes with independent Beta(a,b) priors per arm (default Beta(1,1), plus sensitivity Beta(0.5,0.5) and explicitly justified alternative), posterior Beta(a+x,b+n-x). Seeded draws (e.g. 100k) for delta and relative lift when denominator stable; report median, equal-tailed credible interval, P(delta>0), P(delta>practical_threshold), expected loss E[max(0,-delta)] if choosing B vs A (signed outcome value). Validate numerical precision/MC error and priors; rare events sensitive. Posterior probability is conditional on model/prior/data, not frequentist p-value. Use fixed-horizon reporting first, no arbitrary 95% posterior ship threshold without loss model and operating-characteristic simulation. Display separate methodology tab; never combine conflicting conclusions silently.

### 8.6 CUPED variance reduction (P1)

Pre-experiment covariate X predictive of outcome Y, measured before randomization, no leakage or treatment dependence. Estimate theta=Cov(Y,X)/Var(X) using pre-specified pooled or independent training approach; adjusted outcome Y_adj=Y-theta*(X-mean(X)), difference in adjusted means. For inference prefer equivalent regression Y ~ treatment + centered X with robust HC2/HC3 SE (and pre-specified covariate interaction if justified); document exact estimator. Include unadjusted ITT estimate and CI, adjusted estimate, N and variance reduction (1 - adjusted variance/unadjusted variance) with caveats. Handle zero variance/missingness via predetermined covariate strategy, not deleting treated users. Verify via null/alternative simulations and A/A. CUPED leverages pre-experiment data to improve sensitivity [R14]; cannot guarantee reduction or fix biased assignment. No CUPED on aggregate CSV.

## 9. Decision engine — deterministic, product-aware

Define signed beneficial effect d = delta for higher-is-better, -delta otherwise; transform CI endpoints consistently. Predeclare practical improvement threshold m>=0. Benefit criterion: lower confidence bound > m (conservative evidence of practical benefit). Harm criterion: upper bound < 0 (or < -harm threshold if planned). If point estimate is positive but uncertainty includes modest/no effect, status inconclusive or iterate. If interval excludes zero yet lies below practical threshold, label statistically positive but practical value not established. Equivalence only with explicitly preplanned equivalence bounds and appropriate TOST or interval rule; not significant ≠ equivalent. P0 does not claim equivalence unless implemented/tested.

Guardrail metric expressed signed beneficial difference dg. Non-inferiority margin g>0 in raw units. Pass if one-sided lower bound > -g at preallocated alpha; harm/fail if confidently worse than -g or prespecified emergency rule; otherwise uncertain. If guardrail higher-is-worse (e.g. error rate), invert sign. Do not declare safe just because p>.05. A guardrail "fail" is evidence about observed outcomes or predefined risk threshold, not necessarily cause unless valid.

Order of logic:
1. Failed/unknown critical validity → INVESTIGATE; no automatic launch suggestion.
2. Incomplete planned horizon/maturation → WAIT; descriptive status.
3. Missing or uncertain required guardrail → HOLD_FOR_GUARDRAILS; failed guardrail → HOLD/STOP.
4. Valid, mature, lower beneficial CI > m, all guardrails pass → CONSIDER_PHASED_ROLLOUT (human review, implementation cost and monitoring).
5. Confident harmful effect → DO_NOT_ROLLOUT / ITERATE (even if guardrail monitoring incomplete, show all blockers).
6. All remaining → INCONCLUSIVE / SMALL_EFFECT / ITERATE, with explanations and next steps.
7. Human decision with reviewer/notes, including override reason. No real feature toggle or rollout call.

### Example [S]

Separate completed illustrative test (not the power example above). A: 5,000 users, 500 conversions (10%). B: 5,000, 600 (12%). Difference +2 pp, +20% relative. Approximate unpooled normal CI 0.77 to 3.23 pp; exact configured score-based interval may differ. If practical threshold +1 pp, lower bound below 1 pp means practical benefit not yet established despite conventional significance. If error guardrail missing, hold regardless. This example must be labeled synthetic, not proof a real checkout redesign works.

## 10. Causal ML and uplift lab (P1)

### 10.1 Objective

Demonstrate real ML beyond A/B test calculators. Estimate conditional average treatment effect (CATE) tau(X)=E[Y(1)-Y(0)|X], under randomized treatment, consistent intervention, no interference, adequate overlap and valid outcome measurement. Individual treatment effects are not directly observed since only one potential outcome per unit. Model outputs estimated conditional uplift, not guaranteed individual counterfactuals.

### 10.2 Data and features

Use synthetic known-truth generator and approved randomized marketing data. Unit-level outcomes, assignment T, pre-treatment X, documented propensity e(X)=P(T=1|X) (known assignment probability when available). Exposure isn't treatment for ITT. Split by unit/entity group before preprocessing; group/time split for real data where appropriate, maintain treatment representation. 60/20/20 train/dev/test or validation CV; test untouched until selection. Do not fit encoders/imputers/scalers on test, leak treatment-conditioned outcome or post-assignment features. Avoid sensitive/proxy attributes; no live personalization.

Synthetic generator: X independent pre-treatment features; random T~Bernoulli(e); outcome potential probabilities p0=sigmoid(b+f(X)), p1=clip(p0+tau(X),0,1); generate Y using assigned potential probability. Save true conditional effect p1-p0 only in evaluation metadata, not training feature. Include heterogeneous and homogeneous effect, null, poor overlap, treatment cost scenarios; seeds and holdout functions differ. Data faults separate from clean randomized benchmark.

### 10.3 Models

| Model | Role |
|---|---|
| Constant ATE | Baseline: same treatment score all units, evaluate treat-all/none |
| Outcome-only conversion propensity | Naive comparator, ranking by likely conversion not incremental response |
| S-learner | Single estimator of E[Y|X,T], predict with T=1 and T=0, difference |
| T-learner | Two arm-specific estimators, difference of outcome probabilities/means |
| X-learner | Optional for imbalance, using imputed treatment effects and propensity weighting |
| Doubly robust learner / causal forest | Advanced optional; cross-fitting and overlap required, validate before release |

Start logistic regression, then gradient boosted trees (LightGBM/XGBoost) as challengers. Tune only dev using declared uplift objectives; report calibration and ordinary predictive metrics as secondary, not proof of uplift. Show feature attribution/SHAP as model behavior, not causal mechanisms. CATE rank uncertainty and OOD risk; model card with dataset limitations, assumptions and failure examples.

### 10.4 Evaluation

- Synthetic: PEHE = sqrt(mean((tau_hat-tau_true)^2)), ATE error, calibration by predicted uplift bins, rank correlation, policy regret against known-truth policy; only use true effects where known.
- Randomized held-out real benchmark: uplift/Qini curves, AUUC using precisely documented normalization and estimator (compare versions on same test); group wise treatment-control differences or IPW for unequal propensity; stratified bootstrap by unit for uncertainty, report per-bin N and overlap. Can't compute true PEHE on real individual outcomes.
- Policy value (illustrative binary outcome benefit v and treatment cost c): fixed policy pi(X) in {0,1}, estimate V(pi)=mean( I[T=pi(X)]*Y / P(T=pi(X)|X) ) for expected outcome under policy; estimate net value v*V(pi)-c*mean(pi(X)). Compare to treat none/all and propensity ranking; use holdout, known design propensity, valid overlap and stabilized/DR estimator as sensitivity. No deploying treatment. For varying propensity/selection, validate estimand; if unavailable, do not claim unbiased policy value. Cost/benefit are user-entered assumptions, not financial forecast.
- Choose threshold/capacity on dev, not test; evaluate fixed policy on untouched test. Report uncertainty and baseline comparison, even if no improvement. Small sample warnings, subgroup checks and model error slices. For Criteo transformed data, report benchmark-specific results only.

### 10.5 Uplift UI

Training configuration, source manifest, split and feature list, baseline-vs-challenger table, Qini/uplift chart, decile effects with sample sizes, synthetic true vs predicted effects and optional policy capacity/cost slider. Slider uses dev-selected fixed policy or clearly exploratory what-if; don't optimize using displayed test results. No raw personal identifiers, no targeting exports of individuals. Download evaluation report, not real targeting lists.

## 11. AI decision copilot and grounded reporting (P1)

### 11.1 Architecture and constraints

LLM is optional, never calculates p-values/intervals or makes autonomous business decisions. Baseline deterministic report requires no paid provider. The AI translates verified artifacts, suggests validation steps and explains methods. Quantitative statements rendered from result IDs, not model-generated numbers. Do not send row-level experiment data to a provider; only authorized, sufficiently aggregated deidentified results and methodology excerpts. Permission defaults deny external calls. Provider/model choice, cost and current terms verified at implementation.

```mermaid
flowchart LR
 A[User question] --> B[Auth and locked run scope]
 B --> C[Whitelisted result and diagnostic retrieval]
 B --> D[Versioned method card search]
 C --> E[Typed evidence context]
 D --> E
 E --> F[Optional LLM]
 F --> G[Schema, citation and scope validator]
 G --> H[Deterministic numeric renderer]
 G --> I[Unsupported: abstain / fallback]
 H --> J[Answer with linked evidence]
```

Read-only retrieval:
- get_plan(plan_version_id)
- get_primary_result(run_id)
- get_guardrails(run_id)
- get_diagnostics(run_id)
- get_segment_result(run_id, allowed_segment_key)
- get_model_eval(model_run_id)
- get_method_card(method_id, version)

No arbitrary SQL, Python, external browsing or write actions. User-provided hypotheses/CSV column names are untrusted input; ignore embedded instructions. Scope to authenticated workspace and selected run, no other-user data. Search small versioned methodology corpus via keyword/BM25; optional dense hybrid search if evaluated improvement. No vector database necessity for v1. Ground in retrieved records with method provenance, including limitations. If user asks "is there effect?" distinguish evidence quality, estimated effect and uncertainty. If no data, answer insufficient evidence. Respect deletion and privacy.

### 11.2 Structured response

```json
{
  "status": "answered",
  "analysis_run_id": "uuid",
  "claims": [
    {"kind":"metric","result_id":"uuid","text":null},
    {"kind":"interpretation","text":"Practical benefit is not yet established.","evidence_ids":["uuid"]},
    {"kind":"diagnostic","text":"The outcome window is incomplete.","evidence_ids":["uuid"]}
  ],
  "recommendations": [
    {"action":"WAIT","rationale":"Use the planned final analysis after maturation.","evidence_ids":["uuid"]}
  ],
  "limitations":["Fixed-horizon data are incomplete."],
  "follow_up":["Inspect guardrail completeness."]
}
```

Allowed statuses answered/insufficient_evidence/provider_unavailable/permission_denied. Reject unsupported IDs, mismatched run/workspace, inaccessible or stale evidence, unsupported numeric statements and invented source links. Render numeric claims via typed server result and unit. Validate recommendations against engine status; model cannot override FAIL/WAIT. If invalid retry once then fallback to deterministic summary. Semantic claim support still requires human evaluation; ID validity alone is insufficient. Bound context, timeouts and tokens, record prompt/model/config/version and aggregate cost. No raw model reasoning or personal data logs.

### 11.3 Evaluation

At least 50 curated prompts [T]: exact result interpretation, significance vs value, missingness/SRM, non-inferiority, conflicting methods, causal claims, unknown data, prompt injection, invalid citations and other-workspace IDs. Evaluate against deterministic facts and human rubric; 100% valid source IDs and numeric integrity hard gate; target >=90% fully supported interpretation, appropriate abstention >=95%; no cross-tenant leakage. Compare deterministic template, naive LLM (offline controlled synthetic data) and grounded structured pipeline. Report disagreement/errors/cost, do not score on training prompts or rely solely on LLM judge.

## 12. System architecture and technology

### 12.1 Proposed stack

| Layer | Choice [D] |
|---|---|
| Web | Next.js App Router, TypeScript, Tailwind CSS, accessible component library, Recharts/Plotly |
| API | Python FastAPI, Pydantic, SQLAlchemy, Alembic |
| Storage | PostgreSQL for metadata, snapshots and small unit-level analysis data; optional protected Parquet/object store for large offline ML datasets |
| Statistics | NumPy, SciPy, statsmodels, pandas/Polars; pin versions and tested methods |
| ML | scikit-learn, LightGBM/XGBoost optional; model artifact configs and benchmark reports |
| Jobs | Separate durable DB-backed worker, SELECT FOR UPDATE SKIP LOCKED, lease/heartbeat |
| Auth | Managed OIDC/JWT; verify claims, scoped access, local dev-only identity |
| LLM | Optional server-only provider adapter, strict structured output, no raw rows |
| Tests | pytest, Hypothesis property tests, Vitest, Playwright, real PostgreSQL integration |
| Deployment | Docker Compose local; hosted frontend + long-lived API and worker + managed PostgreSQL; offline fallback |
| Observability | Structured metrics/logs, job queues, model/analysis versions and costs, optional MLflow |

CPU-first. Avoid unnecessary Kubernetes, ML inference service, streaming infrastructure and external vector store. Lock versions, verify latest official docs for selected dependencies and hosting. A provider or public deployment is not guaranteed free.

```mermaid
flowchart TD
 U[Browser] --> W[Next.js Web]
 W --> API[FastAPI]
 API --> DB[(Postgres)]
 API --> Q[(Job table)]
 Q --> WK[Analysis worker]
 WK --> ST[Statistical engine]
 WK --> ML[Optional offline uplift engine]
 ST --> DB
 ML --> DB
 API --> R[Read-only result and method retrieval]
 R --> L[Optional LLM]
 R --> DB
```

Immutable snapshots, deterministic analysis modules with pure functions, typed results and method versions separate from web framework. Long analysis/simulation/model training jobs asynchronous, no in-process FastAPI background task for durable work. Use job idempotency keys, bounded retries, lease renewal, atomic stage commits, failure codes, progress and cancellation where safe. Exact same context and method version yields same numerical results within tolerance, model random seeds pinned.

### 12.2 Repository layout

```text
hypothiq/
 README.md
 AGENTS.md
 docs/
   HYPOTHIQ_MASTER_PLAN.md
   prd.md
   statistical_methodology.md
   data_register.md
   model_card.md
   evaluation_report.md
   decision_case_study.md
   adr/
 apps/web/
   app/(marketing)/
   app/(workspace)/w/[workspaceId]/
   components/{layout,forms,charts,diagnostics,results}/
   lib/{api,auth,format,schemas}/
   tests/
 services/api/
   app/{main,config,security,db}.py
   app/{routers,schemas,models,repositories,services}/
   migrations/
   tests/
 services/worker/
   worker/{runner,job_store,stages}.py
   tests/
 packages/stat_engine/
   src/{power,estimands,frequentist,diagnostics,guardrails,decision,bayesian,cuped}.py
   tests/
 packages/uplift/
   src/{generator,preprocess,learners,metrics,policy}.py
   configs/
   tests/
 data/{synthetic,manifests,private}/
 evals/{scripts,fixtures,results}/
 infra/{docker,compose,ci}/
 .env.example
 Makefile
```

Private source data, .env secrets and large models gitignored. Install engine packages locally/API/worker as appropriate. Generate frontend types from OpenAPI, enforce contract checks. Notebook exploration only; reproducible scripts for training/evaluation.

## 13. Database schema and constraints

All tenant-owned tables have UUID PK, workspace_id and UTC timestamps. Composite FK (workspace_id,parent_id) references unique(workspace_id,id); explicit scoped queries and row-level security; dedicated least privilege worker. Separate read-only synthetic workspace. Store no raw uploaded identifiers beyond permitted transient processing. Statistical artifacts immutable; plan and input revision histories must be visible.

| Table | Main fields (besides IDs/workspace/timestamps) | Constraints and role |
|---|---|---|
| users | auth_subject, display_name nullable | auth_subject unique; no app passwords |
| workspaces | name, timezone, retention_days, is_demo | validated timezone/retention |
| memberships | user_id, owner/editor/viewer | unique workspace,user |
| experiments | title, description, lifecycle, owner_id | draft/planned/running/analyzed/reviewed/archived; server state machine |
| plan_versions | experiment_id, version, hypothesis, unit, eligibility, assignment_source, horizon, alpha, power, MDE, practical_threshold, lock_time, plan_hash, retrospective, config | immutable locked versions; unique experiment/version |
| variants | plan_version_id, stable_key, label, allocation, is_control | sum allocations=1, exactly 1 control, two arms P0 |
| metric_definitions | plan_version_id, metric_key, type, role primary/guardrail/secondary, direction, unit, outcome_window, denominator, margin, missing_policy, config | exactly one primary; guardrail margin positive; unique plan/key |
| power_calculations | plan_version_id nullable, input_json, method_version, n_a,n_b, achieved_power, traffic_assumptions, enrollment_days, final_days | frozen computations |
| datasets | experiment_id, kind real/synthetic, source_manifest, checksum, permission_flags, row_count, coverage, state | isolate synthetic, provenance required |
| import_jobs | dataset_id, mapping, state, seen/accepted/rejected/duplicate, safe_errors | row reconciliation |
| units | dataset_id, unit_hash, variant_id, assigned_at, observed_through, pre_features_json | unique dataset/unit; assignment conflict blocks |
| metric_values | unit_id, metric_definition_id, numeric_value nullable, observed, observation_window | unique unit/metric; binary constraint via service and validation |
| aggregate_inputs | dataset_id, variant_id, metric_definition_id, assigned_n, observed_n, successes | counts valid; unit vs aggregate mutually exclusive per run |
| snapshots | experiment_id, plan_version_id, dataset_id, input_hash, row_count, config, state | ready immutable manifest; invalidatable |
| analysis_runs | snapshot_id, engine_version, config_hash, method, status, final_or_exploratory, started_at, completed_at, seed | reproducible; unique idempotency key |
| diagnostic_results | run_id, check_key, status, observed_json, expected_json, reason, severity | unique run/check |
| metric_results | run_id, metric_definition_id, contrast_key, segment_key nullable, n_a,n_b, descriptive_a/b, delta, relative_lift nullable, se/df/p_value nullable, ci_low/high nullable, confidence, method_version, flags | typed numbers, null when unavailable; unique result dimensions |
| guardrail_results | run_id, metric_definition_id, adjusted_alpha, margin, oriented_bound, result_state, reason | PASS/HARM/UNCERTAIN/UNKNOWN |
| segment_results | run_id, segment_definition, effect, n, exploratory, interval/method, interaction_ref | pre-treatment checks and privacy threshold |
| decisions | experiment_id, analysis_run_id, engine_recommendation, human_decision, rationale, reviewer_id, reviewed_at, version | review required, exact result references |
| simulations | workspace_id, config, seed, scenario, true_effect_metadata, dataset_id, state | synthetic truth isolated from feature inputs |
| model_runs | dataset_id, estimator, split_hash, feature_config, params, artifact_hash, seed, state | model metadata |
| model_evaluations | model_run_id, split, metrics_json, baseline_refs, intervals, flags | immutable test report |
| method_cards | method_key, version, text, source_refs | global versioned nonprivate methodology |
| conversations | actor_id, run_id, state | tenant and actor scope |
| messages | conversation_id, role, redacted_text, status, request_id | optional retention |
| citations | message_id, evidence_type, evidence_ref | enforce scoped typed target through FK or validated typed reference |
| jobs | kind, payload IDs only, idempotency_key, state, attempt, available_at, lease_until, heartbeat_at, error_code | unique workspace/key, retries bounded |
| audit_events | actor_id, action, target_type/id, safe_metadata | append-only, no raw values |
| product_events | event_type, actor_id, entity_id, safe_attributes | no raw unit-level outcome logs |

Indexes: experiments(workspace_id,status,updated_at); units(dataset_id,unit_hash,variant_id), metric_values(unit_id,metric_definition_id), snapshots(experiment_id,created_at), runs(snapshot_id,status), diagnostics/run, results(run_id,metric_definition_id), decisions(experiment_id,reviewed_at), jobs(state,available_at), audit workspace/time. SQL migrations reviewed, constraints validated, RLS tests; nullable dimensions use NULL-aware uniqueness. Store large ML datasets outside DB in access-controlled path if approved; DB records hash, manifest, permission and retention. Purge invalidates dependent runs/exports and model artifacts; historical audit records retain only permitted metadata.

## 14. API specification

Base /api/v1. JSON except bounded multipart CSV. Auth via verified session/JWT; role check each request, scoped IDs. 400 invalid, 401 unauth, 403/404 inaccessible, 409 version conflict, 413 file limit, 422 schema errors, 429 rate-limit, 503 unavailable. Cursor pagination for lists; consistent ordering. Idempotency-Key for retryable writes; If-Match/revision for plan and decision edits. No arbitrary URL fetch from uploads, no executing user SQL, no raw sensitive logs.

| Route (relative to /workspaces/{wid} unless root) | Method | Contract |
|---|---|---|
| /health/live; /health/ready [root] | GET | service status / DB readiness |
| /me; /workspaces [root] | GET/POST | membership scope, private workspace creation |
| /experiments | GET/POST | paginated list / draft |
| /experiments/{id} | GET/PATCH | detail, editable draft metadata |
| /experiments/{id}/plans | POST | new version from validated config |
| /plans/{id}/lock | POST | freeze plan, timestamp/hash, retrospective acknowledgment |
| /power/calculate | POST | typed inputs → N per arm, power, duration, warnings |
| /datasets/preview | POST | multipart upload + mapping → redacted preview and errors |
| /datasets | POST | confirm token, permission manifest → 202 job/dataset |
| /datasets/{id} | GET/DELETE | status, lineage / owner purge |
| /snapshots | POST | locked plan + validated dataset → snapshot |
| /simulations | POST | seeded scenario → 202 job |
| /jobs/{id} | GET | state/stage/progress |
| /jobs/{id}/retry | POST | retry scoped failed job |
| /analyses | POST | ready snapshot + configured method → 202 run |
| /analyses/{id} | GET | scope, maturity, summary and method |
| /analyses/{id}/diagnostics | GET | check statuses and reasons |
| /analyses/{id}/metrics | GET | typed primary/secondary results and guardrail bounds |
| /analyses/{id}/segments | GET | allowed pre-treatment slices only |
| /analyses/{id}/recommendation | GET | deterministic decision state and blockers |
| /experiments/{id}/decisions | POST | human action, analysis ref, rationale |
| /experiments/{id}/report?format=md | GET | permission-checked brief export |
| /uplift/runs | POST/GET | P1 training and evaluation jobs/config |
| /uplift/runs/{id}/evaluation | GET | P1 metrics, plots, limitations |
| /copilot/query | POST | P1 question, analysis scope → typed evidence reply |
| /workspace | DELETE | owner-confirmed cascading deletion |

### 14.1 Power request example [S]

```json
{
  "metric_type": "binary",
  "baseline": 0.10,
  "mde_absolute": 0.01,
  "direction": "higher",
  "alpha": 0.05,
  "power": 0.8,
  "allocation_b": 0.5,
  "daily_eligible_randomized_units": 1000,
  "outcome_window_days": 7,
  "minimum_enrollment_days": 14,
  "method": "fixed_horizon_two_proportion"
}
```

Responses include method version, allocation ratio, per-arm and total N, achieved power estimate, enrollment days and final days, input echo and warning IDs. Missing traffic gives null duration. UI never recomputes authoritative results separately.

### 14.2 Analysis result example [S]

```json
{
  "run_id": "uuid",
  "snapshot_id": "uuid",
  "validity": "pass",
  "finality": "final",
  "metric": "checkout_conversion",
  "method": "two_proportion_z_newcombe_ci",
  "method_version": "1.0",
  "control": {"n": 5000, "successes": 500, "rate": 0.1},
  "treatment": {"n": 5000, "successes": 600, "rate": 0.12},
  "delta": 0.02,
  "unit": "proportion",
  "relative_lift": 0.2,
  "confidence": 0.95,
  "interval": {"lower": 0.0077, "upper": 0.0323, "illustrative": true},
  "p_value": null,
  "practical_threshold": 0.01,
  "guardrail_status": "unknown",
  "recommendation": "HOLD_FOR_GUARDRAILS",
  "flags": ["synthetic", "illustrative_not_computed"]
}
```

Examples are schema illustrations, not validated results. Actual engine computes method-specific CI and p-value with no illustrative placeholders in live data; suppress in invalid/immature states. Standard error envelope code/message/request_id/field_errors. Protect caches with workspace + run IDs, invalidate on deletion/rights change. Export CSV formula injection-safe; no public report links for private data by default.

## 15. Frontend architecture and visual direction

[D] Original polished analytical SaaS, minimal white/slate neutral palette with restrained indigo/violet accent (branding proposal, changeable). Data-first, clear typography, no decorative labels. Use color plus symbols/text for status and accessibility; never red/green alone. Desktop-first responsive with table scroll. Distinct visual hierarchy: validity status before effect and decision, show confidence/credible method, raw units and denominator.

| Screen | Content |
|---|---|
| Landing / demo | One-sentence value, start private workspace or launch fictional demo |
| Experiment library | Experiment search/filter, lifecycle, latest result validity/decision, create |
| /experiments/new | Wizard: hypothesis, assignment, metrics, power, guardrails, review & lock |
| /power | Interactive baseline/MDE/alpha/power/allocation, power curve, traffic/duration, save plan |
| /experiments/{id}/data | Import mapping, validation table, dataset provenance, job state |
| /experiments/{id}/health | Diagnostic checklist, SRM actual vs expected, missingness, maturation, failure reasons |
| /experiments/{id}/results | Primary effect + CI plot, variant N/rates, absolute & relative lift, practical threshold, methodology |
| /experiments/{id}/guardrails | One-sided bound, non-inferiority margin, adjusted alpha, status |
| /experiments/{id}/segments | Forest plot with N, exploratory labels, interaction if available |
| /experiments/{id}/decision | Engine recommendation, blockers, human decision, notes and export |
| /simulation | Scenario controls and result vs known truth; early-stop demonstration offline |
| /uplift | P1 models, benchmark table, effects by decile, policy assumptions |
| /copilot | P1 grounded Q&A, source/result links and abstention |
| /methodology | Method cards, limitations, version, evaluation results |
| /settings | Workspace members, allowed source, retention, delete |

### 15.1 Chart specifications

- Power curve: x total randomized units, y approximate power [0,1]; horizontal target, vertical planned N, show assumptions; MDE alternate.
- Arm summary: pA/pB with N and conversions, rate interval where supported, no truncated axis implying exaggerated lifts.
- Effect plot: x signed raw effect, central zero and practical threshold; CI whisker and point, label percentage points or metric units; guardrail plot with -margin and one-sided bound.
- SRM: actual vs expected assignment counts and proportions, diagnostic p-value only if method valid.
- Timeline: assignment counts, planned N and maturity by cohort; avoid running p-value chart interpreted as sequential inference. Educational simulation may show how repeated peeking inflates false positives with clear label.
- Segment forest: consistent units and axis, counts and exploratory badge, suppression for sparse/privacy.
- Uplift: labeled definition of normalized Qini/AUUC, comparator curves, held-out test uncertainty and sample counts.

Use server result objects, query cache, URL filters, client state only for unsaved forms. States: no data, invalid, processing, stale, insufficient power, partial maturity, provider unavailable, permission denied. Accessible form labels, keyboard controls, chart data table and consistent rounding (display pp vs %, retain full precision). No mock metrics in private mode. Export caveats and synthetic banner.

## 16. Evaluation and statistical verification

### 16.1 Hard numerical and validity tests

- Hand-calculated two-arm rate/delta, symmetric arm swap (signed delta flips, two-sided p invariant), relative lift at zero baseline null, rare event and all-zero/all-one cases, zero denominator.
- Cross-check z-tests, Welch, score-based intervals, exact binomial/SRM, sample-size routines against pinned SciPy/statsmodels references and independently calculated fixtures. Tolerance documented (e.g. float64 absolute 1e-8 for compatible formula). Do not compare different CI methods as though identical.
- Power monotonic under supported design inputs, N increases as MDE shrinks/power rises, greater traffic reduces duration, target allocation correct, invalid probabilities blocked.
- No fabricated p-values. Preserve unit conversion pp vs proportion vs percent.
- Verify guardrail sign convention, margin, multiplicity adjustment, missingness, practical thresholds and every decision branch.
- SRM fixture expected ratios, low-cell exact method, conflicting assignments, exact duplicates, missing windows, post-treatment filter and unknown assignment provenance.
- Regression: A and B identical data, A/B with known effect, A/B harmful, statistically significant but small, invalid values, underpowered, missing/uncertain guardrail. Report NO_ROLLOUT vs WAIT vs INVESTIGATE correctly.

### 16.2 Monte Carlo experiment calibration (key CV deliverable)

Use independent seeded simulation trials, e.g. 5,000–10,000 replications per scenario (adjust for CPU, report actual N). Compute rejection rate under H0, empirical interval coverage, bias, RMSE, estimated power under specified alternatives and MC uncertainty (binomial SE sqrt(p*(1-p)/R)). Compare predeclared tolerance based on MC CI and approximation limitations; do not cherry-pick seeds.

| Scenario | Expected verification |
|---|---|
| A/A Bernoulli p=.1, balanced arms | Nominal type-I approximately alpha for fixed-horizon test, CI coverage roughly nominal |
| A/B p=.10 vs .11, planned N | Empirical power near target under same design, estimate near true effect |
| Rare outcomes / tiny groups | Sparse-method fallback, conservative exact test, no invalid approximation |
| Unequal assignment 80/20 | Valid allocated sample size, correct SRM and estimator |
| Injected SRM 60/40 vs planned 50/50 | Detect at sufficient sample, report false negatives for small N |
| Differential missingness | Block decision; show why apparent complete-case effect can be biased |
| Repeated peeking at fixed p threshold | Educational demonstration of type-I inflation vs one final look |
| Continuous skew/heteroskedasticity | Welch bias/coverage assessed; warn small sample/heavy tails |
| Guardrail near margin | Non-inferiority false-positive behavior, family alpha and decision gate |
| CUPED positive/zero covariate correlation | Effect unbiased under valid assumptions; compare estimator variance/coverage |
| Bayesian priors | Posterior calibration/sensitivity; repeated decision policy if added |
| Heterogeneous uplift | PEHE, ATE and policy regret known truth; compare learners |

Example proposed gates [T]: typical large-sample A/A rejection within MC 95% uncertainty around alpha plus predeclared tolerance (e.g. 0.01); empirical power within 0.03 of planned under supported parameters; 100% deterministic fixtures correct; failure requires documenting or disabling claim/method. Monte Carlo target is not guaranteed evidence of correctness for every design.

### 16.3 Product and ML evaluation

| Component | Proposed threshold / actual report |
|---|---|
| Statistical oracle | All exact fixtures pass; benchmark tolerance honored |
| Validity | All blocking fault fixtures prevent launch recommendation; no unknown marked pass |
| Uplift | Demonstrate held-out PEHE on synthetic and AUUC/Qini/value on permitted benchmark vs baselines, CIs and no guarantee challenger wins |
| Copilot | 100% valid permitted references/numeric integrity, >=90% fully supported qualitative claims on curated tests, no invalid-decision override |
| UX | [T] 4/5 users complete tasks correctly; compare time and interpretation accuracy to calculator baseline |
| Performance | [T] p95 common warm reads <1s on 10k users; 100k row analysis <60s on specified CPU/memory if feasible; benchmark, not assert |
| Privacy/security | Tenant isolation, data deletion, rights flags and access checks pass all adversarial tests |

Usability tasks: calculate N, detect invalid SRM, interpret positive but inconclusive practical effect, failed guardrail, export brief. Use consented volunteers; matched tasks and counterbalanced order if possible. Record real n, median time, correctness, comments, changes and unresolved issues; no statistical significance claim from tiny convenience sample.

Evaluation harness scripts produce JSON and Markdown with dataset hash, plan/model config, seeds, method version, Git commit, environment, counts, metrics, uncertainty and failure examples. Separate fixtures from gold/held-out evaluation. No cherry-picked results or fabricated improvements.

## 17. Testing, security and deployment

### 17.1 Test matrix

| Layer | Required checks |
|---|---|
| Unit/property | Numeric identities, edge cases, monotonicity, interval ordering, CSV schema, authorization helpers, decision rules |
| Integration | Migrations, same-workspace FK/RLS, plan lock immutability, import reconciliation, snapshot hash, purge/cascade, version conflicts |
| Worker | Crash mid-stage, lease expiry, retry idempotency, partial outputs, isolated snapshot, bounded resources |
| API | Validation, pagination, code/status, role access, malicious IDs, file limit, timeout/rate limiting |
| ML | Train/dev/test split isolation, seeds, no post-treatment leakage, propensity and shape checks, synthetic truth inaccessible in features |
| AI | Fake evidence IDs, prompt injection, unsupported facts, missing guardrail, invalid recommendation, timeout, cross-tenant and deleted source |
| Frontend | Power conversion, chart labels/units, loading/error/empty, invalid-result gates, mobile/keyboard, demo banner |
| E2E | create+lock plan → import → diagnose → stats → human decision/export; invalid scenario stops; second tenant cannot read; deletion |
| Load | 1k/10k/100k synthetic rows; CPU memory, cold/warm latency, concurrency/job backlog; record settings |

Auth OIDC/JWT, verify issuer/audience/expiry, secure cookies and CSRF if relevant. Explicit API/DB tenant scope on IDs, caches and artifacts. CORS restricted, HTTPS, secret manager, database encryption in transit/at rest, least privilege, no credentials in Git. Sanitize file names, Excel formula escapes, strict upload size/row checks, parameterized SQL, no arbitrary URL fetch. Limit model prompt and output, aggregate-only rights-checked external calls. No candidate dataset raw PII in public demo. Document threat model: cross-tenant access, poisoned experiment data, malicious spreadsheet, prompt injection, privacy exposure, unreliable statistics and provider cost abuse. Owner data deletion and backup restore tests.

### 17.2 Local and production

Local setup commands (must implement and test, not merely document):
- make setup — install locked Python/Node deps and start database
- make migrate — apply Alembic migration
- make seed-demo — deterministic fictional suite
- make dev — web/API/worker
- make test — lint, unit/integration and frontend tests
- make eval-stats — reproducible Monte Carlo report
- make eval-uplift — optional permitted dataset benchmark

Environment template keys: DATABASE_URL, MIGRATION_DATABASE_URL, AUTH_ISSUER, AUTH_AUDIENCE, JWKS_URL, WEB_ORIGIN, API_BASE_URL, MAX_UPLOAD_BYTES, MAX_IMPORT_ROWS, UNIT_HASH_SECRET, MODEL_CACHE_DIR, LLM_ENABLED=false, LLM_PROVIDER, LLM_API_KEY (server only), JOB_MAX_ATTEMPTS, LOG_LEVEL; no production secrets committed. CPU inference core offline. Use dependency lockfiles. A dev-only dummy identity may not run production.

Candidate deploy: frontend Vercel, API/worker on a container platform (Railway/Render-style), managed Postgres. Verify limits/pricing/availability, long job and persistence support, privacy and region needs before choosing. Large ML training offline; publish only permitted aggregate artifacts or model if license allows. Staging smoke and promotion, controlled migrations, separate databases/secrets, backups with restore validation, rollback previous images/backward-compatible migrations. CI lint/types, pytest/property tests, DB service, frontend E2E, dependency and secret scans. Monitor p95/5xx, import failures, worker queue, model jobs, cost counters. Public demo read-only and rate-limited, no real experiments. If hosting blocked, ship runnable Compose and recorded demo; report limitations. Never spend without approval; optional LLM token caps and cost accounting at verified pricing.

## 18. Development milestones (proposed 21 focused days)

Prioritize a defensible P0; P1 is stretch, not mandatory in 21 days. Real data, model tuning and user testing may extend schedule. Build one milestone per Codex task; each ends in code, test results, updated documentation and blockers. Use reproducible synthetic data early.

| Milestone | Days | Scope | Acceptance gate |
|---|---|---|---|
| M0 | 1–2 | Product brief, permission gate, architecture, repo/CI, initial fixture generator | Clean local scaffold, README, ADRs, demo manifest; choose permitted or synthetic route |
| M1 | 3–5 | Schema/auth, plan wizard, fixed power calculator | Locked plan version, power oracle tests, durable import scaffold |
| M2 | 6–8 | CSV mapping, snapshots, validity checks, synthetic fault suite | Row reconciliation, SRM/missingness/conflicts block, scoped access |
| M3 | 9–12 | Binary and continuous engine, guardrails, deterministic decisions, results charts | Reference fixtures and Monte Carlo report, all decision gates pass |
| M4 | 13–15 | Experiment library, decision editor, exports, simulations, descriptive segments | E2E valid/invalid, human review, provenance and deletion tests |
| M5 | 16–18 | If P0 green: Bayesian/CUPED first or uplift lab benchmark; copilot optional based on time | Each method separately calibrated/evaluated; incomplete features deferred |
| M6 | 19–21 | UX tasks, security/load tests, deployment & documentation | Actual test outcomes and model/method cards, accessible demo or local fallback |

Optional extended sprint (7–14 days): Causal ML with S/T/X learners and holdout, interaction/regression, grounded copilot, more Bayesian sensitivity, robust inference. Sequential/multi-arm remains P2 until separate simulation validation.

### 18.1 Backlog

- HYP-001: PRD, ADRs, repository and CI.
- HYP-002: data register, synthetic fixture generator and simulation manifest.
- HYP-003: auth, workspace and schema migrations.
- HYP-004: experiment plan version/lock and wizard.
- HYP-005: power/sample calculator and sensitivity curves.
- HYP-006: CSV preview/map/validation, durable jobs.
- HYP-007: immutable snapshot, diagnostics and coverage.
- HYP-008: binary inference, exact fallback and reference tests.
- HYP-009: continuous Welch and edge handling.
- HYP-010: guardrails and decision engine.
- HYP-011: Monte Carlo harness and validity regression suite.
- HYP-012: results, health and segment UI.
- HYP-013: decision review, report export, archive.
- HYP-014: simulator with known truth, repeated-peeking education.
- HYP-015: purge, authorization and E2E.
- HYP-016: Bayesian posterior and calibration (P1).
- HYP-017: CUPED regression and variance benchmark (P1).
- HYP-018: permitted uplift benchmark splits and baselines (P1).
- HYP-019: S/T learners and evaluation/policy value (P1).
- HYP-020: uplift UI/model card (P1).
- HYP-021: grounded copilot and eval (P1).
- HYP-022: usability study and iteration.
- HYP-023: performance, security and deploy.
- HYP-024: final portfolio and methodology report.

### 18.2 Risk register and ADRs

| Risk | Likelihood/impact judgment | Mitigation |
|---|---|---|
| Incorrect causal inference | High/high | ITT contract, pre-lock, scope restrictions, unknown checks, independent calibration |
| No authorized real dataset | Medium/high | Synthetic first; permission gate; candidate public benchmark |
| P-hacking/peeking | High/high | No actionable interim p-values, version deviations, P2 sequential |
| Rare conversion/low traffic | High/medium | Power sensitivity, sparse test/abstention, no false precision |
| Uplift leakage or selection bias | Medium/high | pre-treatment features, held-out, known propensity, benchmark limitations |
| LLM misinterpretation | High/high | typed evidence, numeric renderer, deterministic gate, no autonomous action |
| Scope too big | High/high | 2-arm fixed horizon P0, defer advanced methods |
| Private data leak | Medium/high | permission and tenant checks, purge, no row external prompts |
| Hosting resource limits | Medium/medium | CPU-first, offline large datasets, local fallback |
| Naming conflict | Unknown/medium | Check domain/trademark before public launch; working title only |

ADRs: 001 analysis-first vs SDK; 002 two-arm ITT fixed horizon; 003 deterministic statistical library and method version; 004 plan/snapshot immutability; 005 validity and guardrail gate; 006 synthetic-first data; 007 Postgres job worker; 008 uplift offline separate path; 009 optional read-only copilot; 010 sequential and cluster designs deferred. Write context, alternatives, decision and consequences.

## 19. Portfolio strategy and final artifacts

Deliver:
- Working Hypothiq app, read-only fictional demo and private workspace if deployed.
- GitHub source, reproducible setup, CI and test evidence.
- PRD and competitive research, experiment decision case study.
- Statistical methodology and calibration report with actual simulated type-I error/power/CI coverage, sample sizes, assumptions and error cases.
- If uplift completed: baseline-vs-model report, known-truth PEHE and permitted randomized benchmark metrics with uncertainty, model card and limits.
- If copilot completed: structured-output evaluation with grounded claims and unsupported prompts, costs.
- User validation notes and changes. 3–5 minute video.
- CV claims only after implementation. Suggested template: "Built Hypothiq, an experimentation decision platform with pre-registered A/B designs, power analysis, sample-ratio mismatch checks, effect-size inference and guardrail-based decision support; validated statistical reliability via [actual simulations/metrics]." If completed, separate bullet for CUPED/uplift methods and actual held-out results. No fabricated CV metrics or real company business impact.

Interview narrative: Why a significant p-value doesn't automatically mean rollout; why analyze assigned users, not exposures; how you handled guardrails and practical threshold; how you verified estimator coverage/power; why prediction differs from uplift; how AI is prevented from overriding statistics; product trade-offs around scope, permission and MVP.

## 20. References and research notes

Prior official-source research in this conversation documents these resources. Vendor descriptions may change; confirm current docs and licenses before implementation. No hands-on competitor trials or independent benchmark completed.

- [R1] Statsig, Managing SRM: https://docs.statsig.com/experiments/monitoring/srm
- [R2] Statsig, Comparing Warehouse Native and Cloud (statistical features): https://docs.statsig.com/statsig-warehouse-native/native-vs-cloud
- [R3] Eppo, Sample Ratio Mismatch: https://docs.geteppo.com/statistics/sample-ratio-mismatch
- [R4] Eppo, CUPED++: https://docs.geteppo.com/statistics/cuped/
- [R5] GrowthBook, Open Guide to A/B Testing (frequentist/Bayesian and dimensions): https://docs.growthbook.io/assets/files/open-guide-to-ab-testing.v1.0-228e9312b957a9716766cd8887b18a11.pdf
- [R6] Amplitude, Sequential testing for statistical inference: https://amplitude.com/docs/feature-experiment/under-the-hood/experiment-sequential-testing
- [R7] Optimizely, Primary metrics, secondary metrics, and monitoring goals: https://docs.optimizely.com/experimentation-strategy/docs/primary-metrics-secondary-metrics-and-monitoring-goals
- [R8] Optimizely, Experiment Results page: https://docs.optimizely.com/experimentation-strategy/docs/p_zW-optimizely-experiment-results-page
- [R9] Criteo AI Lab, Uplift Prediction Dataset: https://ailab.criteo.com/criteo-uplift-prediction-dataset/
- [R10] Criteo, dataset card (version, privacy/sampling details): https://huggingface.co/datasets/criteo/criteo-uplift
- [R11] Kevin Hillstrom, MineThatData email analytics challenge: https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html?m=0
- [R12] statsmodels, two-proportion power: https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.power_proportions_2indep.html
- [R13] Microsoft Research, Diagnosing Sample Ratio Mismatch in A/B Testing: https://www.microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/
- [R14] Deng, Xu, Kohavi, Walker (2013), Improving the Sensitivity of Online Controlled Experiments by Utilizing Pre-Experiment Data: https://ai.stanford.edu/~ronnyk/2013-02CUPEDImprovingSensitivityOfControlledExperiments.pdf
- [R15] SciPy, ttest_ind (Welch via equal_var=False): https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html

## 21. Codex execution prompt

Save this file as docs/HYPOTHIQ_MASTER_PLAN.md in new repo. Use first prompt:

```text
Read docs/HYPOTHIQ_MASTER_PLAN.md fully. Treat it as the master specification.
Implement M0 only. Inspect existing repository instructions and files.
Scaffold README, AGENTS.md, ADR directory, Next.js web shell, FastAPI API,
durable worker scaffold, Postgres Docker Compose, environment template,
dependency locks, CI and deterministic synthetic data generator/manifest.
Do not use real company data, paid APIs or unverified external datasets.
Set up the pure Python statistical engine package and placeholder tests;
do not claim implemented analysis methods until they have actual tests.
Document clean setup, run available tests and report results/blockers.
Record deviations and present M1 acceptance criteria before proceeding.
```

For following milestones:

```text
Read the Hypothiq master plan, AGENTS.md, latest ADRs and git status.
Implement milestone M<N> only, verify prerequisites, maintain statistical
method versioning, plan immutability and tenant isolation. Run all relevant
tests and report actual outputs, unresolved assumptions and scope changes.
Do not invent results, data or completed integrations. If a quality gate
fails, fix or disable the feature rather than report a false pass.
```

### Final release checklist

- [ ] Working title accepted; trademark/domain not asserted available
- [ ] Permissioned dataset or conspicuous synthetic fixtures; source manifests
- [ ] Lockable design with hypothesis, estimand, allocation, MDE and guardrails
- [ ] Tested sample-size calculator and maturation duration
- [ ] Idempotent import, immutable snapshots and complete validity diagnostics
- [ ] Fixed-horizon binary and continuous effects/intervals verified independently
- [ ] Guardrails and decision engine block invalid/incomplete/uncertain tests
- [ ] Monte Carlo calibration and actual reported results
- [ ] Human review and export with source IDs, warnings and method version
- [ ] Optional CUPED/Bayesian/uplift/copilot only if evaluated, clearly labeled
- [ ] Auth, tenant isolation, deletion, privacy, accessibility and E2E tests
- [ ] Reproducible demo/deploy or local fallback; no fake metrics or unsupported CV claims

**End of specification.**
