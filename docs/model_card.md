# Offline uplift benchmark

The intended use is teaching on seeded synthetic data. No marketing decisions or targeting exports. Reproduce with make eval-uplift. See [machine-readable metrics](../evals/results/uplift.json).

The generator creates four independent standard-normal pre-assignment features. Bernoulli treatment probability is 0.5. Baseline probability follows a logistic curve. A clipped nonlinear additive effect varies with two features. Each unit appears once. The split uses seed 509 and the trial seed is 510. Truth is available only to evaluation.

The benchmark fits logistic S and T learners, a constant training effect and a treated-response comparator. Train/dev/test sizes are 12,000/4,000/4,000. Development net value selects between S and T. The response comparator uses the chosen learner’s development treatment fraction. Value is one per conversion minus 0.03 per treated unit. The holdout is never fitted or tuned.

On this realization the T-learner was selected. Its test PEHE was 0.04949. Estimated net value was 0.37174 with a 95% stratified bootstrap interval of 0.34607 to 0.39229. Treat-none and treat-all estimates were 0.3100 and 0.3155. These are synthetic utility units. They have no business or commercial interpretation.

AUUC is the trapezoidal integral over ranked population share of cumulative inverse-probability weighted outcome contrast divided by total test size. Qini subtracts half the full-population contrast. Policy value uses the observed reward weighted by the inverse probability of matching the policy, minus the treatment cost. Regret compares expected net gain with the known synthetic oracle. Bootstrap intervals resample within arms 200 times, conditional on fitted models. They exclude training variability. Constant-score rankings depend on tie order. No real-world overlap, shift or fairness validation was performed.
