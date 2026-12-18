from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from services.api.app.main import app
from services.api.app.workspace import db

PLAN = {
    "title": "Checkout",
    "hypothesis": "Faster checkout improves purchases",
    "eligibility": "Eligible users",
    "assignment_source": "seeded assignment",
    "approved": True,
}


@pytest.fixture
def session(monkeypatch):
    monkeypatch.setenv("APP_ENV", "local")
    client = TestClient(app, headers={"Authorization": "Bearer " + uuid4().hex + uuid4().hex})
    w = client.post("/api/v1/workspaces").json()["id"]
    yield client, "/api/v1/workspaces/" + w
    with db.begin() as c:
        c.execute(text("DELETE FROM spaces WHERE id=:w"), {"w": w})


def test_scope(session):
    client, url = session
    assert TestClient(app).get(url + "/experiments").status_code == 401
    assert (
        TestClient(app, headers={"Authorization": "Bearer " + "12" * 32})
        .get(url + "/experiments")
        .status_code
        == 404
    )
    r = client.post(url + "/plans", json=PLAN).json()
    revised = dict(**PLAN, experiment=r["experiment"], previous=1)
    assert client.post(url + "/plans", json=revised).json()["spec"]["retrospective"]
    assert client.post(url + "/plans", json=revised).status_code == 409
    assert client.get(url + "/experiments").json()[1]["digest"] == r["digest"]


def test_power(session):
    client, _ = session

    def calc(**p):
        return client.post("/api/v1/power/calculate", json=p)

    assert calc().json()["n_a"] == 14751
    assert calc().json()["final_days"] is None
    assert calc(daily_eligible_randomized_units=1000).json()["final_days"] == 37
    assert calc(baseline=0.999).status_code == 422
    assert calc(mde_absolute=0.005).json()["n_a"] > 14751
    assert calc(metric_type="continuous", sd=1, mde_absolute=0.5).json()["n_a"] == 64
    r = calc(allocation_b=0.2).json()
    assert abs(r["n_a"] - 4 * r["n_b"]) < 4 and r["achieved_power"] >= 0.8
