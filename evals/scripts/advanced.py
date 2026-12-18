import json
from pathlib import Path

import numpy as np
from stat_engine.advanced import cuped, posterior


def evaluate(reps=500):
    rng = np.random.default_rng(239)
    results = []
    for rho in (0, 0.7):
        for delta in (0, 0.1):
            estimates = []
            for _ in range(reps):
                t = np.repeat([0, 1], 250)
                x = rng.normal(size=500)
                y = rho * x + (1 - rho**2) ** 0.5 * rng.normal(size=500) + delta * t
                fit = cuped(t, y, x)
                lo, hi = fit["ci_95"]
                estimates.append([fit["adjusted"], fit["unadjusted"], lo <= delta <= hi])
            adjusted, raw, hits = np.array(estimates).T
            results.append(
                {
                    "method": "HC3",
                    "rho": rho,
                    "delta": delta,
                    "bias": adjusted.mean() - delta,
                    "coverage": hits.mean(),
                    "variance_reduction": 1 - adjusted.var() / raw.var(),
                }
            )
    for prior in (0.5, 1):
        for delta in (0, 0.04):
            intervals = [
                posterior(
                    rng.binomial(500, 0.1),
                    500,
                    rng.binomial(500, 0.1 + delta),
                    500,
                    prior,
                    draws=5000,
                    seed=i,
                )["credible_95"]
                for i in range(reps)
            ]
            results.append(
                {
                    "method": "Beta",
                    "prior": prior,
                    "delta": delta,
                    "coverage": np.mean([lo <= delta <= hi for lo, hi in intervals]),
                }
            )
    return {
        "seed": 239,
        "replications": reps,
        "nominal": 0.95,
        "mc_se": (0.95 * 0.05 / reps) ** 0.5,
        "results": results,
    }


if __name__ == "__main__":
    report = evaluate()
    print(report)
    Path("evals/results/advanced.json").write_text(json.dumps(report, indent=2) + "\n")
    if not all(
        0.90 <= r["coverage"] <= 0.99 and abs(r.get("bias", 0)) < 0.02 for r in report["results"]
    ):
        raise SystemExit(1)
