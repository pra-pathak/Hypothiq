"""Fixed horizon independent-unit methods. Arguments are A then B."""

import numpy as np
from scipy.stats import fisher_exact, norm, t

VERSION = "itt-1.0"


def score(x, n, z):
    p = x / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return center - half, center + half


def interval(x, a, y, b, alpha):
    z = norm.isf(alpha / 2)
    al, au = score(x, a, z)
    bl, bu = score(y, b, z)
    pa, pb = x / a, y / b
    return pb - pa - np.hypot(pb - bl, au - pa), pb - pa + np.hypot(bu - pb, pa - al)


def binary(x, a, y, b, alpha=0.05):
    if not (a > 0 and b > 0 and 0 <= x <= a and 0 <= y <= b):
        raise ValueError("Invalid counts")
    pool = (x + y) / (a + b)
    d = y / b - x / a
    lo, hi = interval(x, a, y, b, alpha)
    sparse = min(a, b) * min(pool, 1 - pool) < 10
    if pool in (0, 1):
        p = None
        method = "Degenerate outcomes"
    elif sparse:
        p = fisher_exact([[x, a - x], [y, b - y]]).pvalue
        method = "Fisher exact"
    else:
        p = 2 * norm.sf(abs(d) / np.sqrt(pool * (1 - pool) * (1 / a + 1 / b)))
        method = "Pooled two-proportion z"
    return {
        "method": method + " / Newcombe",
        "n_a": a,
        "n_b": b,
        "x_a": x,
        "x_b": y,
        "a": x / a,
        "b": y / b,
        "delta": d,
        "relative": d / (x / a) if x else None,
        "lower": float(lo),
        "upper": float(hi),
        "p": None if p is None else float(p),
        "confidence": 1 - alpha,
    }


def welch(a, b, alpha=0.05):
    if min(len(a), len(b)) < 2 or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Unsupported sample")
    ma, mb = float(np.mean(a)), float(np.mean(b))
    va, vb = float(np.var(a, ddof=1)), float(np.var(b, ddof=1))
    u, v = va / len(a), vb / len(b)
    if u + v <= 0:
        raise ValueError("Zero standard error")
    df = (u + v) ** 2 / (u * u / (len(a) - 1) + v * v / (len(b) - 1))
    se = (u + v) ** 0.5
    half = float(t.isf(alpha / 2, df)) * se
    d = mb - ma
    return {
        "method": "Welch t",
        "a": ma,
        "b": mb,
        "n_a": len(a),
        "n_b": len(b),
        "sd_a": va**0.5,
        "sd_b": vb**0.5,
        "median_a": float(np.median(a)),
        "median_b": float(np.median(b)),
        "df": df,
        "se": se,
        "delta": d,
        "relative": d / ma if ma > 0 else None,
        "lower": d - half,
        "upper": d + half,
        "p": float(2 * t.sf(abs(d / se), df)),
        "confidence": 1 - alpha,
    }


def decision(r, guard, threshold, higher):
    lo, hi = (r["lower"], r["upper"]) if higher else (-r["upper"], -r["lower"])
    if guard == "HARM":
        return "STOP"
    if guard != "PASS":
        return "HOLD_FOR_GUARDRAILS"
    if hi < 0:
        return "DO_NOT_ROLLOUT"
    if r["p"] is None:
        return "INCONCLUSIVE"
    if lo > threshold:
        return "CONSIDER_PHASED_ROLLOUT"
    return "SMALL_EFFECT" if lo > 0 else "INCONCLUSIVE"


def analyze(spec, snapshot):
    summary = snapshot["summary"]
    gate = summary["gate"]
    result = {"version": VERSION, "recommendation": gate}
    if gate not in ("READY", "EXPLORATORY"):
        return result
    rows = snapshot["rows"]
    a, b = ([r for r in rows if r[1] == arm] for arm in "AB")

    def estimate(left, right):
        x, y = [r[2] for r in left], [r[2] for r in right]
        if spec["primary"] == "converted":
            return binary(int(sum(x)), len(x), int(sum(y)), len(y), spec["alpha"])
        return welch(x, y, spec["alpha"])

    try:
        primary = estimate(a, b)
    except ValueError:
        return dict(
            result, recommendation="INCONCLUSIVE", reason="Unsupported variance or sample size"
        )
    if any(r[3] is None for r in rows):
        return dict(result, recommendation="HOLD_FOR_GUARDRAILS")
    lo, hi = interval(sum(r[3] for r in a), len(a), sum(r[3] for r in b), len(b), 2 * spec["alpha"])
    margin = spec["error_margin"]
    guard = "PASS" if hi < margin else ("HARM" if lo > margin else "UNCERTAIN")
    result.update(
        primary=primary,
        guardrail={
            "status": guard,
            "oriented_lower": float(-hi),
            "margin": margin,
            "alpha": spec["alpha"],
        },
        segments={},
    )
    if gate == "READY":
        result["recommendation"] = decision(
            primary, guard, spec["practical"], spec["direction"] == "higher"
        )
    for device in ("mobile", "desktop"):
        left, right = ([r for r in arm if r[5] == device] for arm in (a, b))
        if min(len(left), len(right)) >= 30:
            try:
                item = estimate(left, right)
                item.pop("p")
                result["segments"][device] = item
            except ValueError:
                continue
    return result
