"""Predeclared tolerance 0.01 plus 1.96 Monte Carlo SE for null and coverage, 0.03 for power."""

import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import norm
from stat_engine.frequentist import VERSION, interval
from stat_engine.power import calculate


def run():
    seed = 4217
    rng = np.random.default_rng(seed)
    reps = 10000
    report = {
        "seed": seed,
        "replications": reps,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "method": VERSION,
        "scenarios": [],
    }
    for share in (0.5, 0.2):
        plan = calculate(allocation_b=share)
        a, b = plan["n_a"], plan["n_b"]
        for rate in (0.1, 0.11):
            x = rng.binomial(a, 0.1, reps)
            y = rng.binomial(b, rate, reps)
            truth = rate - 0.1
            d = y / b - x / a
            pool = (x + y) / (a + b)
            reject = np.mean(
                abs(d) > norm.isf(0.025) * np.sqrt(pool * (1 - pool) * (1 / a + 1 / b))
            )
            lo, hi = interval(x, a, y, b, 0.05)
            cover = np.mean((lo <= truth) & (truth <= hi))

            def se(p):
                return float(np.sqrt(p * (1 - p) / reps))

            passed = abs(cover - 0.95) < 0.01 + 1.96 * se(0.95) and (
                abs(reject - 0.05) < 0.01 + 1.96 * se(0.05)
                if not truth
                else abs(reject - 0.8) < 0.03
            )
            report["scenarios"].append(
                {
                    "share_b": share,
                    "n_a": a,
                    "n_b": b,
                    "delta": truth,
                    "rejection": reject,
                    "rejection_se": se(reject),
                    "coverage": cover,
                    "coverage_se": se(cover),
                    "bias": np.mean(d - truth),
                    "rmse": np.mean((d - truth) ** 2) ** 0.5,
                    "counts_sha256": hashlib.sha256(x.tobytes() + y.tobytes()).hexdigest(),
                    "passed": bool(passed),
                }
            )
    return report


if __name__ == "__main__":
    data = run()
    out = Path("evals/results")
    out.mkdir(exist_ok=True)
    (out / "calibration.json").write_text(json.dumps(data, indent=2) + "\n")
    lines = [
        "# Synthetic fixed-horizon calibration",
        "",
        f"Seed {data['seed']}, {data['replications']} trials per scenario. See calibration.json for uncertainty and hashes.",
        "",
        "|B share|True delta|Rejection|Coverage|Passed|",
        "|---|---|---|---|---|",
    ]
    for r in data["scenarios"]:
        lines.append("|{share_b}|{delta:.2f}|{rejection:.4f}|{coverage:.4f}|{passed}|".format(**r))
    (out / "calibration.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if not all(r["passed"] for r in data["scenarios"]):
        raise SystemExit(1)
