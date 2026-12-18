"""Independent synthetic benchmark with exact, shuffled arm totals."""

import csv
import io
import random
from datetime import UTC, datetime, timedelta

from services.api.app.ingest import COLS, parse


def simulate(spec, cfg, wid):
    rng = random.Random(cfg["seed"])
    case = cfg["scenario"]
    n = cfg["n"] if case != "short" else 100
    share = spec["allocation_b"]
    if case == "srm":
        share = 0.4 if share >= 0.5 else 0.6
    nb = round(n * share)
    arms = ["B"] * nb + ["A"] * (n - nb)
    rng.shuffle(arms)
    binary = spec["metric_type"] == "binary"
    base = spec["baseline"]
    delta = (
        {"aa": 0, "small": 0.005, "harm": -0.04}.get(case, 0.04)
        if binary
        else {"aa": 0, "harm": -2}.get(case, 2) * spec["mde_absolute"]
    )
    if spec["direction"] == "lower":
        delta = -delta
    if binary:
        delta = min(1, max(0, base + delta)) - base
    start = datetime(2026, 1, 1, tzinfo=UTC)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLS)
    for i, arm in enumerate(arms):
        t = start + timedelta(minutes=i)
        end = t + timedelta(days=spec["outcome_window_days"] - int(case == "immature" and i == 0))
        pre = rng.gauss(0, 1)
        device = rng.choice(("mobile", "desktop"))
        mean = base + delta * (arm == "B")
        y = (
            int(rng.random() < mean)
            if binary
            else mean + spec["sd"] * (0.6 * pre + 0.8 * rng.gauss(0, 1))
        )
        err = int(rng.random() < (0.10 if arm == "B" and case == "error" else 0.02))
        if arm == "B" and case == "missing" and rng.random() < 0.1:
            y = None
        row = [
            f"synthetic_{i}",
            arm,
            t.isoformat(),
            end.isoformat(),
            y if binary else None,
            None if binary else y,
            err,
            pre,
            device,
        ]
        writer.writerow(row)
        if case == "conflict" and i == 0:
            row[1] = "A" if arm == "B" else "B"
            writer.writerow(row)
    payload = parse(out.getvalue().encode(), spec, wid, {}, case != "filtered")
    payload["summary"].update(
        source="DemoCart synthetic v2", evaluation_only=dict(**cfg, true_delta=delta, assigned=n)
    )
    return payload
