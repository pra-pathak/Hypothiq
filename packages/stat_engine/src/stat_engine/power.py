"""Fixed horizon planning v1. Allocation ratio is B/A."""

import math

from scipy.stats import norm
from statsmodels.stats.power import TTestIndPower
from statsmodels.stats.proportion import power_proportions_2indep


def calculate(
    metric_type="binary",
    baseline=0.10,
    mde_absolute=0.01,
    direction="higher",
    alpha=0.05,
    power=0.8,
    allocation_b=0.5,
    daily_eligible_randomized_units=None,
    outcome_window_days=7,
    minimum_enrollment_days=14,
    sd=None,
):
    delta = mde_absolute * (1 if direction == "higher" else -1)
    b = baseline + delta
    r = allocation_b / (1 - allocation_b)
    binary = metric_type == "binary"
    if not (0 < alpha < 1 and 0.5 < power < 1 and 0 < allocation_b < 1 and mde_absolute > 0):
        raise ValueError("Invalid planning inputs")
    if binary:
        if not 0 < min(baseline, b) <= max(baseline, b) < 1:
            raise ValueError("Both probabilities must be strictly between zero and one")
        pooled = (baseline + r * b) / (1 + r)
        guess = (
            (
                norm.isf(alpha / 2) * math.sqrt(pooled * (1 - pooled) * (1 + 1 / r))
                + norm.ppf(power) * math.sqrt(baseline * (1 - baseline) + b * (1 - b) / r)
            )
            / delta
        ) ** 2
    else:
        if not sd or sd <= 0:
            raise ValueError("Continuous outcomes require positive SD")
        guess = TTestIndPower().solve_power(
            effect_size=abs(delta) / sd, ratio=r, alpha=alpha, power=power
        )
    if not math.isfinite(float(guess)) or guess * (1 + r) > 1e9:
        raise ValueError("Unsupported sample size")

    def achieved(a, c):
        if binary:
            return float(power_proportions_2indep(-delta, b, a, c / a, alpha, return_results=False))
        return float(TTestIndPower().power(abs(delta) / sd, a, alpha, c / a))

    a, c = max(2, math.ceil(guess)), max(2, math.ceil(guess * r))
    for _ in range(10):
        value = achieved(a, c)
        if math.isfinite(value) and value >= power - 1e-10:
            break
        a += 1
        c = math.ceil(a * r)
    else:
        raise ValueError("Power calculation failed")
    days = None
    traffic = daily_eligible_randomized_units
    if traffic:
        days = max(
            minimum_enrollment_days,
            math.ceil(a / (traffic * (1 - allocation_b))),
            math.ceil(c / (traffic * allocation_b)),
        )
    warnings = []
    if binary and min(a * baseline, a * (1 - baseline), c * b, c * (1 - b)) < 10:
        warnings.append("Sparse events. Planning approximation unreliable. Validate by simulation.")
    if min(allocation_b, 1 - allocation_b) < 0.1:
        warnings.append("Extreme allocation")
    return {
        "n_a": a,
        "n_b": c,
        "total": a + c,
        "ratio": r,
        "achieved_power": value,
        "enrollment_days": days,
        "final_days": days + outcome_window_days if days else None,
        "warnings": warnings,
        "method": "pooled-normal-v1" if binary else "equal-sd-t-v1",
        "curve": [
            (x + y, achieved(x, y))
            for j in range(2, 17)
            for x, y in [(max(2, round(a * j / 10)), max(2, round(c * j / 10)))]
        ],
    }
