# Statistical contract

See master sections 5–9 and [calibration](../evals/results/calibration.md). Current methods use independently assigned users in two parallel arms. The estimand is B minus A per eligible assigned user. No filtering on exposure or post-treatment attributes. Binary inputs use proportions, absolute MDE and an independent practical threshold.

## Planning and eligibility

The pooled-normal-v1 planner uses pooled null and unpooled alternative variance, integer ceilings and statsmodels achieved-power verification. Equal-sd-t-v1 uses independent t power with common planning SD. Traffic determines the slower arm enrollment ceiling and minimum duration, followed by maturation. No traffic means unknown duration. Sparse or extreme design warnings suppress confirmatory recommendations.

The importer counts unique assignments, exact duplicates, conflicting rows, rejects, missing primary outcomes, follow-up, error completeness and target shortfalls. Pearson SRM uses assigned counts with exact binomial fallback below five expected. The block threshold is 0.001. A pre-value standardized gap above 0.1 warns. Attestation cannot prove randomization. All incoming CSVs are retrospective and exploratory. Dates must have UTC offsets. Simulations use a fictional clock.

## Primary and safety

For binary data use the pooled two-sided equality z-test with a stable survival function, or two-sided Fisher below ten expected successes or failures. Degenerate cases have no p-value. Newcombe combines Wilson distances for the risk difference. Test and interval methods can disagree. Continuous means use Welch with Satterthwaite degrees of freedom and reject zero standard error. Heavy tails and small samples warrant caution. Relative change requires positive control mean.

Orient the interval toward benefit. A lower bound above the practical threshold and a passing required guardrail can support consideration of phased rollout. The single guardrail uses a one-sided signed Newcombe bound at the plan alpha, family size one. An inconclusive safety check cannot pass. Segment intervals are exploratory and suppressed below 30 per arm. Human decisions stay separate.

## Supplemental analyses

Eligible simulator results include 100,000 independent posterior draws per prior, seed 617. Independent Beta(1,1) and Beta(0.5,0.5) priors show sensitivity. Equal-tailed credible intervals and expected loss depend on these priors. Relative medians are withheld below ten control events. Covariate adjustment regresses outcome on treatment and standardized pre-value with HC3 errors. Missing, constant, collinear and extreme-leverage inputs suppress adjustment. Estimated variance reduction may be negative. Neither method changes the frequentist recommendation. No repeated testing or sequential inference is supported.
