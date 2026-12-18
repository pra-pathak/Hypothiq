import pytest

from services.api.app.workspace import db
from services.api.tests.test_design import PLAN
from services.worker.worker.queue import tick
from services.worker.worker.stages import process


@pytest.mark.parametrize(
    "case,expected",
    [
        ("ab", "CONSIDER_PHASED_ROLLOUT"),
        ("srm", "INVESTIGATE"),
        ("missing", "INVESTIGATE"),
        ("conflict", "INVESTIGATE"),
        ("error", "STOP"),
        ("immature", "WAIT"),
        ("filtered", "INVESTIGATE"),
        ("harm", "DO_NOT_ROLLOUT"),
    ],
)
def test_flow(session, case, expected):
    client, url = session
    p = client.post(
        url + "/plans",
        json=dict(**PLAN, mde_absolute=0.04, minimum_enrollment_days=1, error_margin=0.04),
    ).json()
    d = {"plan_id": p["id"], "scenario": case, "n": 4000}
    jid = client.post(url + "/simulations", json=d).json()["id"]
    assert tick(db, process)
    run = client.get(url + "/jobs/" + jid).json()
    assert run["state"] == "done"
    assert run["result"]["recommendation"] == expected
    if expected in ("INVESTIGATE", "WAIT"):
        assert "primary" not in run["result"]
    link = url + "/analyses/" + jid
    assert (
        client.post(
            link + "/decisions", json={"action": "defer", "rationale": "Inspect before release"}
        ).status_code
        == 200
    )
    for fmt in ("csv", "md"):
        body = client.get(link + "/report?format=" + fmt).text
        assert (
            "Synthetic" in body and "Inspect before release" in body and "synthetic_000" not in body
        )
    assert client.delete(url + "/workspace?confirm=" + url.split("/")[-1]).status_code == 200
    assert client.get(url + "/jobs/" + jid).status_code == 404
