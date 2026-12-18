"""Independent educational simulations. Never show interim test results in the app."""

import json
from pathlib import Path

import numpy as np
from scipy.stats import norm, ttest_ind
from stat_engine.frequentist import interval


def evaluate():
    rng = np.random.default_rng(7019)
    n = 5000
    risks: dict = {}

    def record(name, events):
        value = float(np.mean(events))
        risks[name] = {"fraction": value, "mc_se": (value * (1 - value) / n) ** 0.5}

    a, b = [rng.binomial(500, 0.1, (n, 20)).cumsum(axis=1) for _ in range(2)]
    sizes = 500 * np.arange(1, 21)
    pooled = (a + b) / (2 * sizes)
    rejection = np.abs(b - a) > norm.isf(0.025) * np.sqrt(2 * pooled * (1 - pooled) * sizes)
    record("one_final_look", rejection[:, -1])
    record("any_of_twenty_looks", rejection.any(axis=1))
    for size in (100, 1000):
        count = rng.binomial(size, 0.4, n)
        record(
            "srm_detection_" + str(size),
            np.abs(count - size * 0.5) > norm.isf(0.0005) * np.sqrt(size * 0.25),
        )
    x, y = rng.binomial(5000, 0.02, n), rng.binomial(5000, 0.03, n)
    _, hi = interval(x, 5000, y, 5000, 0.1)
    record("error_guardrail_pass_at_harm_margin", hi < 0.01)
    left = rng.exponential(1, (n, 300)) - 1
    right = rng.exponential(2, (n, 300)) - 2
    ref = ttest_ind(right, left, axis=1, equal_var=False)
    record("skewed_unequal_variance_welch_null", ref.pvalue < 0.05)
    risks["welch_bias"] = float(right.mean() - left.mean())
    return {"seed": 7019, "replications": n, "metrics": risks}


if __name__ == "__main__":
    data = evaluate()
    print(data)
    Path("evals/results/stress.json").write_text(json.dumps(data, indent=2) + "\n")
    for key in (
        "one_final_look",
        "skewed_unequal_variance_welch_null",
        "error_guardrail_pass_at_harm_margin",
    ):
        if abs(data["metrics"][key]["fraction"] - 0.05) > 0.02:
            raise SystemExit(1)
