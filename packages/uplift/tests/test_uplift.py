import numpy as np

from packages.uplift.benchmark import benchmark, fit, metrics, trial


def test_isolation():
    x, t, y, truth = trial(1000, 14)
    predict = fit(x[:600], t[:600], y[:600])
    scores = predict(x[800:])["T-learner"]
    truth[:] = 100
    y[800:] = 0
    assert np.array_equal(scores, predict(x[800:])["T-learner"])
    assert metrics(np.zeros(2), np.array([0, 1]), np.array([1, 1]))[2] == 1


def test_benchmark():
    r = benchmark(n=1000, boots=4)
    assert (r["train"], r["dev"], r["test"]) == (600, 200, 200)
    assert r == benchmark(n=1000, boots=4)
    assert trial(1000, 4, "null")[3].sum() == 0
