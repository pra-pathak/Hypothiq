"""Offline, synthetic-only randomized comparison. Evaluation truth never enters fit()."""

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression


def trial(n, seed, scenario="heterogeneous"):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, 4))
    t = rng.binomial(1, 0.5, n)
    p0 = expit(-1 + x[:, 0] - 0.3 * x[:, 1])
    tau = {
        "null": 0,
        "constant": 0.04,
        "heterogeneous": 0.035 + 0.16 * np.tanh(x[:, 1]) - 0.06 * np.tanh(x[:, 0]),
    }[scenario]
    p1 = np.clip(p0 + tau, 0, 1)
    return x, t, rng.binomial(1, np.where(t, p1, p0)), p1 - p0


def fit(x, t, y):
    control, treatment = [LogisticRegression().fit(x[t == a], y[t == a]) for a in (0, 1)]
    pooled = LogisticRegression().fit(np.column_stack((x, t)), y)

    def predict(z):
        low = control.predict_proba(z)[:, 1]
        high = treatment.predict_proba(z)[:, 1]

        def response(arm):
            return pooled.predict_proba(np.column_stack((z, np.full(len(z), arm))))[:, 1]

        return {
            "constant": np.full(len(z), y[t == 1].mean() - y[t == 0].mean()),
            "response": high,
            "S-learner": response(1) - response(0),
            "T-learner": high - low,
        }

    return predict


def metrics(scores, t, y, cost=0.03):
    order = np.argsort(-scores, kind="stable")
    gain = np.r_[0, np.cumsum((2 * y * (2 * t - 1))[order]) / len(t)]
    area = np.trapezoid(gain, dx=1 / len(t))
    policy = scores > cost
    value = (2 * y * (policy == t) - cost * policy).mean()
    return np.array([area, area - gain[-1] / 2, value])


def benchmark(seed=509, n=20000, boots=200, case="heterogeneous"):
    rng = np.random.default_rng(seed)
    x, t, y, truth = trial(n, seed + 1, case)
    ids = rng.permutation(n)
    train, dev, test = np.split(ids, [3 * n // 5, 4 * n // 5])
    predict = fit(x[train], t[train], y[train])
    development = predict(x[dev])
    selected = max(
        ("S-learner", "T-learner"), key=lambda k: metrics(development[k], t[dev], y[dev])[2]
    )
    scores = predict(x[test])
    tx, obs, effect = t[test], y[test], truth[test]
    groups = [np.flatnonzero(tx == arm) for arm in (0, 1)]
    samples = [
        rng.permutation(np.concatenate([rng.choice(g, len(g)) for g in groups]))
        for _ in range(boots)
    ]
    results = {}
    for name, s in scores.items():
        # Rank the response comparator at the capacity of the dev-selected policy.
        if name == "response":
            fraction = (development[selected] > 0.03).mean()
            s = s - np.quantile(development[name], 1 - fraction) + 0.03
        estimates = metrics(s, tx, obs)
        ci = np.quantile([metrics(s[i], tx[i], obs[i]) for i in samples], [0.025, 0.975], axis=0)
        order = np.argsort(-s, kind="stable")
        bins = [
            {
                "n_a": int(sum(tx[g] == 0)),
                "n_b": int(sum(tx[g] == 1)),
                "increment": float((2 * obs[g] * (2 * tx[g] - 1)).mean()),
            }
            for g in np.array_split(order, 10)
        ]
        results[name] = {
            "auuc": estimates[0],
            "qini": estimates[1],
            "net_value": estimates[2],
            "ci95": ci.T.tolist(),
            "deciles": bins,
            "pehe": float(np.mean((s - effect) ** 2) ** 0.5) if name != "response" else None,
            "ate_error": float(s.mean() - effect.mean()) if name != "response" else None,
            "regret": float((np.maximum(effect - 0.03, 0) - (effect - 0.03) * (s > 0.03)).mean()),
        }
    return {
        "kind": "synthetic",
        "case": case,
        "seed": seed,
        "split_sha256": hashlib.sha256(ids.tobytes()).hexdigest(),
        "train": len(train),
        "dev": len(dev),
        "test": len(test),
        "bootstrap": boots,
        "selected_on_dev": selected,
        "cost": 0.03,
        "propensity": 0.5,
        "treat_none": metrics(np.zeros(len(tx)), tx, obs)[2],
        "treat_all": metrics(np.ones(len(tx)), tx, obs)[2],
        "results": results,
    }


if __name__ == "__main__":
    report = benchmark()
    Path("evals/results/uplift.json").write_text(json.dumps(report, indent=2) + "\n")
    for name, r in report["results"].items():
        print(name, r["pehe"], r["net_value"], r["ci95"][2])
