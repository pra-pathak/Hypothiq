import csv
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from evals.scripts.seed import SCENARIOS, generate, seed_suite


@pytest.mark.parametrize("case", SCENARIOS)
def test_fixture(case):
    raw, m = generate(case)
    rows = list(csv.DictReader(raw.decode().splitlines()))
    assert len(rows) == len({r["unit_id"] for r in rows}) == 1000
    assert sum(r["variant"] == "B" for r in rows) == (400 if case == "srm" else 500)
    assert hashlib.sha256(raw).hexdigest() == m["checksum_sha256"]
    assert m["evaluation_only"]["delta"] == (0 if case == "aa" else 0.01)
    assert m["coverage_verified"] == (case != "missing")
    assert sum(not r["converted"] for r in rows) == (50 if case == "missing" else 0)
    for r in rows:
        lost = not r["converted"]
        assert datetime.fromisoformat(r["outcome_observed_through"]) - datetime.fromisoformat(
            r["assigned_at"]
        ) == timedelta(days=3 if lost else 7)
        if lost:
            assert r["variant"] == "B" and not r["outcome_value"] and not r["guardrail_error"]
        else:
            assert r["converted"] in ("0", "1") and r["guardrail_error"] in ("0", "1")
            assert int(r["outcome_value"]) == 150 * int(r["converted"])
        assert "delta" not in r


def test_register(tmp_path):
    seed_suite(tmp_path)
    for path in (tmp_path / "manifests").glob("*.json"):
        assert path.read_bytes() == (Path("data/manifests") / path.name).read_bytes()
        assert json.loads(path.read_bytes())["allowed_uses"]["external_llm"] is False


@given(st.integers(0, 2**32), st.sampled_from(SCENARIOS))
@settings(max_examples=20)
def test_repeatability(seed, case):
    assert generate(case, seed, 40) == generate(case, seed, 40)
    assert generate(case, seed, 40)[0] != generate(case, seed + 1, 40)[0]


def test_unknown_input():
    with pytest.raises(ValueError):
        generate("real")
