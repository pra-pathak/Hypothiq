from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import ProgrammingError

from services.api.app.main import app
from services.api.app.workspace import db
from services.api.tests.test_design import PLAN
from services.worker.worker.queue import tick
from services.worker.worker.stages import process


def test_production_no_local(session, monkeypatch):
    client, url = session
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("AUTH_ISSUER", "")
    assert client.get(url + "/experiments").status_code == 401


def test_rls_and_immutable(session):
    client, url = session
    pid = client.post(url + "/plans", json=PLAN).json()["id"]
    with db.begin() as c:
        c.execute(text("SET LOCAL ROLE hypothiq_app"))
        c.execute(text("SELECT set_config('app.subject','another',true)"))
        assert not c.execute(text("SELECT id FROM plans WHERE id=:id"), {"id": pid}).first()
    with pytest.raises(ProgrammingError), db.begin() as c:
        c.execute(text("SET LOCAL ROLE hypothiq_app"))
        c.execute(text("UPDATE plans SET version=3 WHERE id=:id"), {"id": pid})


def test_limits(session, monkeypatch):
    client, url = session
    assert client.post(url + "/plans", content=b"x" * 65537).status_code == 413
    assert client.post(url + "/plans", json={"title": "PRIVATE"}).status_code == 422
    assert "PRIVATE" not in client.post(url + "/plans", json={"title": "PRIVATE"}).text
    monkeypatch.setenv("MAX_UPLOAD_BYTES", "5")
    r = client.post(
        url + "/datasets/preview",
        files={"file": ("a.csv", b"123456")},
        data={"plan_id": str(uuid4()), "synthetic_permission": True},
    )
    assert r.status_code == 413


def test_retry_and_tenant(session):
    client, url = session
    pid = client.post(url + "/plans", json=PLAN).json()["id"]
    jid = client.post(url + "/simulations", json={"plan_id": pid, "scenario": "short"}).json()["id"]

    def fail(*args):
        raise RuntimeError("private")

    assert tick(db, fail)
    with db.begin() as c:
        c.execute(
            text(
                "UPDATE jobs SET state='running',lease_until=now()-interval '1 minute' WHERE id=:id"
            ),
            {"id": jid},
        )
    assert tick(db, process)
    assert client.get(url + "/jobs/" + jid).json()["attempt"] == 2
    other = TestClient(app, headers={"Authorization": "Bearer " + uuid4().hex + uuid4().hex})
    for path in ("/jobs/" + jid, "/analyses/" + jid + "/report", "/plans/" + pid + "/runs"):
        assert other.get(url + path).status_code == 404
    assert (
        other.post(
            url + "/copilot/query", json={"run_id": jid, "question": "What is the recommendation?"}
        ).status_code
        == 404
    )
    assert (
        client.post(
            url + "/analyses/" + jid + "/decisions",
            json={"action": "ship", "rationale": "override"},
        ).status_code
        == 422
    )


def test_retry_exhaustion(session):
    client, url = session
    pid = client.post(url + "/plans", json=PLAN).json()["id"]
    jid = client.post(url + "/simulations", json={"plan_id": pid, "scenario": "short"}).json()["id"]

    def fail(*args):
        raise ValueError("sensitive")

    for _ in range(3):
        assert tick(db, fail)
    assert not tick(db, process)
    r = client.get(url + "/jobs/" + jid)
    assert r.json()["state"] == "failed" and "sensitive" not in r.text
