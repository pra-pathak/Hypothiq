"""Synthetic-only, UTF-8 unit exports. Raw identifiers never leave this module."""

import csv
import hashlib
import hmac
import io
import math
import os
from collections import Counter
from datetime import datetime, timedelta

from scipy.stats import binomtest, chisquare

from .workspace import digest

COLS = [
    "unit_id",
    "variant",
    "assigned_at",
    "outcome_observed_through",
    "converted",
    "outcome_value",
    "guardrail_error",
    "pre_value",
    "device_at_assignment",
]


def utc(value):
    date = datetime.fromisoformat(value)
    if date.utcoffset() != timedelta(0):
        raise ValueError("UTC timestamp required")
    return date


def parse(raw, spec, wid, mapping, attested):
    if len(raw) > int(os.getenv("MAX_UPLOAD_BYTES", "50000000")):
        raise ValueError("File size limit exceeded")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), strict=True)
    fields = reader.fieldnames or []
    required = COLS[:4] + [spec["primary"]]
    names = {k: mapping.get(k, k) for k in COLS}
    if (
        len(set(fields)) != len(fields)
        or not set(mapping) <= set(COLS)
        or len(set(names.values())) != len(COLS)
        or any(names[k] not in fields for k in required)
    ):
        raise ValueError("Missing or ambiguous columns")
    rows: dict[str, list] = {}
    counts: Counter[str] = Counter()
    issues: Counter[str] = Counter()
    times = []
    key = os.environ["UNIT_HASH_SECRET"].encode()
    if len(key) < 32:
        raise ValueError("Missing local hash secret")
    for record in reader:
        counts["seen"] += 1
        if counts["seen"] > int(os.getenv("MAX_IMPORT_ROWS", "100000")):
            raise ValueError("Row limit exceeded")

        def cell(k, record=record):
            return (record.get(names[k]) or "").strip()

        try:
            if None in record or not cell("unit_id") or cell("variant") not in ("A", "B"):
                raise ValueError
            uid = hmac.new(key, (wid + ":" + cell("unit_id")).encode(), "sha256").hexdigest()
            t = utc(cell("assigned_at"))
            end = utc(cell("outcome_observed_through"))
            if end < t:
                raise ValueError
            data = []
            for col in (spec["primary"], "guardrail_error", "pre_value"):
                val = float(cell(col)) if cell(col) else None
                if val is not None and (
                    not math.isfinite(val)
                    or abs(val) > 1e12
                    or (col in ("converted", "guardrail_error") and val not in (0, 1))
                ):
                    raise ValueError
                data.append(val)
            device = cell("device_at_assignment")
            row: list = [
                uid,
                cell("variant"),
                *data,
                device if device in ("mobile", "desktop") else None,
                t.isoformat(),
                end.isoformat(),
            ]
            if uid in rows:
                if rows[uid] == row:
                    counts["duplicates"] += 1
                else:
                    counts["rejected"] += 1
                    issues["conflict"] += 1
                continue
            mature = t + timedelta(days=spec["outcome_window_days"])
            rows[uid] = row
            times.append(t)
            if end < mature:
                issues["immature"] += 1
            if data[0] is None:
                issues["missing_" + row[1]] += 1
            if data[1] is None:
                issues["guardrail_missing"] += 1
        except (ValueError, OverflowError):
            counts["rejected"] += 1
            issues["invalid_row"] += 1
    if not rows:
        raise ValueError("No usable assignments")
    n = len(rows)
    counts["accepted"] = n
    arms = Counter(r[1] for r in rows.values())
    expected = spec["allocation_b"]
    small = n * min(expected, 1 - expected) < 5
    p = (
        binomtest(arms["B"], n, expected).pvalue
        if small
        else chisquare([arms["A"], arms["B"]], [n * (1 - expected), n * expected]).pvalue
    )
    days = (max(times).date() - min(times).date()).days + 1
    checks = []

    def add(name, status, count, reason):
        checks.append({"name": name, "status": status, "count": count, "reason": reason})

    add(
        "Assignment",
        "FAIL" if counts["rejected"] or len(arms) < 2 else "PASS",
        counts["rejected"],
        "Correct invalid rows or conflicting assignments. Both arms required.",
    )
    add(
        "SRM",
        "FAIL" if p < 0.001 else "PASS",
        n,
        ("Exact binomial" if small else "Pearson chi-square")
        + f" p={p:.5g}, threshold 0.001. Verify allocation logs.",
    )
    missing = issues["missing_A"] + issues["missing_B"]
    add(
        "Primary coverage",
        "FAIL" if missing else "PASS",
        missing,
        "Recover missing outcomes. Never impute zero.",
    )
    add(
        "Maturation",
        "WARN" if issues["immature"] else "PASS",
        issues["immature"],
        "Wait for complete observation windows.",
    )
    add(
        "Assignment source and eligibility",
        "PASS" if attested else "UNKNOWN",
        n,
        "Requires attestation of random assignment, pre-treatment inclusion and outcome derivation.",
    )
    add(
        "Guardrail",
        "UNKNOWN" if issues["guardrail_missing"] else "PASS",
        issues["guardrail_missing"],
        "Error incidence required per assigned user.",
    )
    short = sum(max(0, spec["target"]["n_" + arm.lower()] - arms[arm]) for arm in "AB")
    add(
        "Fixed horizon",
        "WARN" if short or days < spec["minimum_enrollment_days"] else "PASS",
        short,
        f"{days} calendar days observed. Meet both per-arm targets and minimum enrollment.",
    )
    add(
        "Plan timing",
        "WARN" if spec["retrospective"] else "PASS",
        0,
        "Revisions and prior outcome access are exploratory.",
    )
    import statistics

    pre = [[r[4] for r in rows.values() if r[1] == arm and r[4] is not None] for arm in "AB"]
    if min(map(len, pre)) > 1 and sum(map(len, pre)) == n:
        scale = ((statistics.variance(pre[0]) + statistics.variance(pre[1])) / 2) ** 0.5
        gap = abs(statistics.mean(pre[0]) - statistics.mean(pre[1]))
        smd = gap / scale if scale else (0 if not gap else None)
        add(
            "Pre-value balance",
            "WARN" if smd is None or smd > 0.1 else "PASS",
            n,
            f"Absolute standardized difference {smd:.3f}. Balance cannot prove randomization."
            if smd is not None
            else "Different constant values by arm.",
        )
    else:
        add("Pre-value balance", "NOT_APPLICABLE", 0, "Insufficient pre-assignment values.")
    state = "READY"
    if any(x["status"] in ("FAIL", "UNKNOWN") and x["name"] != "Guardrail" for x in checks):
        state = "INVESTIGATE"
    elif issues["immature"] or short or days < spec["minimum_enrollment_days"]:
        state = "WAIT"
    elif spec["retrospective"] or spec["target"]["warnings"]:
        state = "EXPLORATORY"
    elif issues["guardrail_missing"]:
        state = "HOLD_FOR_GUARDRAILS"
    units = list(rows.values())
    return {
        "rows": units,
        "summary": {
            "kind": "synthetic",
            "allowed_uses": {
                "analyze": True,
                "train": False,
                "export": True,
                "external_llm": False,
            },
            "expected_allocation_b": expected,
            "cohort_start": min(times).isoformat(),
            "cohort_end": max(times).isoformat(),
            "checksum_sha256": hashlib.sha256(raw).hexdigest(),
            "membership_hash": digest(units),
            "counts": {k: counts[k] for k in ("seen", "accepted", "rejected", "duplicates")},
            "arms": dict(arms),
            "issues": dict(issues),
            "checks": checks,
            "gate": state,
            "srm_p": float(p),
            "attested": attested,
        },
    }
