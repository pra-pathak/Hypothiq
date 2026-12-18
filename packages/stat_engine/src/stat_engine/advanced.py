"""Supplemental estimates only. Neither method participates in the rollout rule."""

import numpy as np
from statsmodels.regression.linear_model import OLS


def posterior(x, a, y, b, prior, threshold=0, higher=True, draws=100000, seed=617):
    rng = np.random.default_rng(seed)
    control = rng.beta(x + prior, a - x + prior, draws)
    treatment = rng.beta(y + prior, b - y + prior, draws)
    delta = treatment - control
    signed = delta if higher else -delta
    prob = float(np.mean(signed > threshold))
    return {
        "prior": [prior, prior],
        "seed": seed,
        "draws": draws,
        "median": float(np.median(delta)),
        "credible_95": np.quantile(delta, [0.025, 0.975]).tolist(),
        "probability_positive": float(np.mean(delta > 0)),
        "probability_practical": prob,
        "mc_se": (prob * (1 - prob) / draws) ** 0.5,
        "expected_loss_b": float(np.maximum(-signed, 0).mean()),
        "expected_loss_a": float(np.maximum(signed, 0).mean()),
        "relative_median": float(np.median(delta / control)) if x >= 10 else None,
    }


def cuped(t, y, x):
    if any(v is None for v in x) or len(x) < 60:
        return None
    x = np.asarray(x, dtype=float)
    t = np.asarray(t, dtype=float)
    if not np.isfinite(x).all() or np.std(x) < 1e-10 or min(t.sum(), len(t) - t.sum()) < 30:
        return None
    design = np.column_stack([np.ones(len(t)), t, (x - x.mean()) / x.std()])
    if np.linalg.cond(design) > 1e6:
        return None
    raw = OLS(y, design[:, :2]).fit(cov_type="HC3")
    fit = OLS(y, design).fit(cov_type="HC3")
    if raw.bse[1] < 1e-10 or fit.bse[1] < 1e-10 or fit.get_influence().hat_matrix_diag.max() > 0.99:
        return None
    return {
        "method": "Pre-value adjustment, OLS HC3",
        "adjusted": float(fit.params[1]),
        "unadjusted": float(raw.params[1]),
        "ci_95": fit.conf_int()[1].tolist(),
        "estimated_variance_reduction": float(1 - (fit.bse[1] / raw.bse[1]) ** 2),
    }


def supplemental(spec, rows, r):
    out = {}
    if spec["primary"] == "converted":
        out["bayesian"] = [
            posterior(
                r["x_a"],
                r["n_a"],
                r["x_b"],
                r["n_b"],
                prior,
                spec["practical"],
                spec["direction"] == "higher",
            )
            for prior in (1, 0.5)
        ]
    out["cuped"] = cuped(
        [int(v[1] == "B") for v in rows], [v[2] for v in rows], [v[4] for v in rows]
    )
    return out
