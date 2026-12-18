from evals.scripts.seed import generate
from services.api.app.ingest import parse
from services.api.app.workspace import Plan, power
from services.api.tests.test_design import PLAN


def inspect(raw, attested=True):
    p = Plan.model_validate(PLAN)
    return parse(
        raw, dict(**p.model_dump(), primary="converted", target=power(p)), "test", {}, attested
    )["summary"]


def test_faults():
    raw = generate("ab")[0]
    assert inspect(raw)["gate"] == "WAIT"
    assert inspect(raw, False)["gate"] == "INVESTIGATE"
    for case in ("srm", "missing"):
        assert inspect(generate(case)[0])["gate"] == "INVESTIGATE"
    line = raw.splitlines()[1]
    assert inspect(raw + line)["counts"]["duplicates"] == 1
    conflict = line.split(b",")
    conflict[1] = b"A" if conflict[1] == b"B" else b"B"
    assert inspect(raw + b",".join(conflict))["issues"]["conflict"] == 1
    assert inspect(raw.replace(b",2026-", b",wrong-", 1))["counts"]["rejected"] == 1


def test_preview(session):
    client, url = session
    p = client.post(url + "/plans", json=PLAN).json()
    data = {
        "plan_id": p["id"],
        "attested": True,
        "synthetic_permission": True,
        "mapping": '{"unit_id":"id"}',
    }
    files = {"file": ("demo.csv", generate("ab")[0].replace(b"unit_id", b"id"))}
    preview = client.post(url + "/datasets/preview", files=files, data=data)
    assert "synthetic_ab_000" not in preview.text
    data["confirmation"] = preview.json()["confirmation"]

    def confirm():
        return client.post(url + "/datasets", files=files, data=data)

    assert confirm().json()["id"] == confirm().json()["id"]
    data["attested"] = False
    assert confirm().status_code == 409
