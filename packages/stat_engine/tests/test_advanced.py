import numpy as np
from stat_engine.advanced import cuped, posterior


def test_priors():
    r = posterior(50, 100, 50, 100, 1)
    assert 0.49 < r["probability_positive"] < 0.51
    assert r == posterior(50, 100, 50, 100, 1)
    assert posterior(0, 100, 1, 100, 0.5)["relative_median"] is None


def test_covariates():
    rng = np.random.default_rng(7)
    t = np.repeat([0, 1], 500)
    x = rng.normal(size=1000)
    y = x + 0.2 * t + rng.normal(size=1000) * 0.1
    assert cuped(t, y, t) is None
    assert cuped(t, y, [None] * 1000) is None
    assert cuped(t, y, [0] * 1000) is None
    fit = cuped(t, y, x)
    assert abs(fit["adjusted"] - 0.2) < 0.03 and fit["estimated_variance_reduction"] > 0.9
