"""Local synthetic queue throughput and scoped read latency, never a public SLA."""

import json
import os
import platform
import time
from pathlib import Path
from uuid import uuid4

import numpy as np
from fastapi.testclient import TestClient

from services.api.app.main import app
from services.api.app.workspace import db
from services.worker.worker.queue import tick
from services.worker.worker.stages import process


def run():
    if os.getenv("APP_ENV") != "local":
        raise ValueError("Local development only")
    client = TestClient(app, headers={"Authorization": "Bearer " + uuid4().hex + uuid4().hex})
    w = client.post("/api/v1/workspaces").json()["id"]
    root = "/api/v1/workspaces/" + w
    data = []
    try:
        pid = client.post(
            root + "/plans",
            json={
                "title": "Load benchmark",
                "hypothesis": "Simulated benefit",
                "eligibility": "Fictional users",
                "assignment_source": "seeded",
                "approved": True,
            },
        ).json()["id"]
        for n in (1000, 10000, 100000):
            start = time.perf_counter()
            jid = client.post(
                root + "/simulations", json={"plan_id": pid, "scenario": "ab", "seed": 42, "n": n}
            ).json()["id"]
            tick(db, process)
            elapsed = time.perf_counter() - start
            reads = []
            for _ in range(25):
                start = time.perf_counter()
                r = client.get(root + "/jobs/" + jid).json()
                reads.append(time.perf_counter() - start)
                if r["state"] != "done":
                    raise ValueError("Benchmark job not complete")
            data.append(
                {
                    "n": n,
                    "seed": 42,
                    "enqueue_through_commit_seconds": elapsed,
                    "p95_seconds": float(np.quantile(reads, 0.95)),
                    "reads": len(reads),
                    "gate": r["summary"]["gate"],
                    "hash": r["summary"]["checksum_sha256"],
                }
            )
            print(data[-1], flush=True)
        return {
            "cpu": platform.processor(),
            "logical_cpus": os.cpu_count(),
            "python": platform.python_version(),
            "concurrency": 1,
            "transport": "FastAPI TestClient + Docker PostgreSQL",
            "runs": data,
        }
    finally:
        client.delete(root + "/workspace?confirm=" + w).raise_for_status()


if __name__ == "__main__":
    Path("evals/results/load.json").write_text(json.dumps(run(), indent=2) + "\n")
