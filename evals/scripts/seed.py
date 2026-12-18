"""Generate only fictional DemoCart users. All dates are simulated."""

import csv
import hashlib
import io
import json
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

SCENARIOS = ("aa", "ab", "srm", "missing")
HEADER = "unit_id,variant,assigned_at,outcome_observed_through,converted,outcome_value,guardrail_error,pre_value,device_at_assignment"


def stamp(t: datetime) -> str:
    return t.isoformat().replace("+00:00", "Z")


def generate(case: str, seed: int = 42, n: int = 1000):
    if case not in SCENARIOS or not 10 <= n <= 100000:
        raise ValueError("Expected a registered scenario and 10 to 100000 units")
    rng = random.Random(seed)
    start = datetime(2026, 10, 1, tzinfo=UTC)
    arms = ["B"] * (n * (4 if case == "srm" else 5) // 10)
    arms += ["A"] * (n - len(arms))
    rng.shuffle(arms)
    b_rate = 10 if case == "aa" else 11
    missing = 0
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(HEADER.split(","))
    for i, arm in enumerate(arms):
        assigned = start + timedelta(minutes=i)
        pre = rng.randrange(100)
        device = rng.choice(("mobile", "desktop"))
        purchase = int(rng.randrange(100) < (10 if arm == "A" else b_rate))
        error = int(rng.random() < 0.02)
        lost = case == "missing" and arm == "B" and missing < n // 20
        missing += int(lost)
        writer.writerow(
            [
                f"synthetic_{case}_{i:06}",
                arm,
                stamp(assigned),
                stamp(assigned + timedelta(days=3 if lost else 7)),
                *([None] * 3 if lost else [purchase, 150 * purchase, error]),
                pre,
                device,
            ]
        )
    raw = output.getvalue().encode()
    manifest = {
        "dataset_name": f"synthetic_checkout_{case}_v1",
        "kind": "synthetic",
        "origin": "seeded_fixture",
        "provider": "Hypothiq",
        "license_or_permission": "fictional data",
        "allowed_uses": {"analyze": True, "train": True, "export": True, "external_llm": False},
        "randomization_unit": "user",
        "assignment_source": "generator",
        "sampling": "shuffled fixed arm counts",
        "expected_allocation": {"A": 0.5, "B": 0.5},
        "outcome_window_days": 7,
        "coverage_verified": not missing,
        "collected_at": stamp(start + timedelta(minutes=n - 1, days=7)),
        "generator_version": "v1",
        "seed": seed,
        "row_count": n,
        "checksum_sha256": hashlib.sha256(raw).hexdigest(),
        "evaluation_only": {
            "scenario": case,
            "p_a": 0.1,
            "p_b": b_rate / 100,
            "delta": (b_rate - 10) / 100,
            "missing_b": missing,
            "assigned_b": arms.count("B"),
        },
    }
    return raw, manifest


def seed_suite(root: Path):
    for folder in ("synthetic", "manifests"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    for case in SCENARIOS:
        raw, meta = generate(case)
        name = meta["dataset_name"]
        (root / "synthetic" / f"{name}.csv").write_bytes(raw)
        (root / "manifests" / f"{name}.json").write_bytes(
            (json.dumps(meta, indent=2, sort_keys=True) + "\n").encode()
        )
        print(name, meta["checksum_sha256"])


if __name__ == "__main__":
    seed_suite(Path("data"))
