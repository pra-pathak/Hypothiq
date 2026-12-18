from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from services.api.app import main

client = TestClient(main.app)


def test_live_and_ready():
    for route in ("live", "ready"):
        r = client.get("/api/v1/health/" + route)
        assert r.status_code == 200 and r.json() == {"ok": True}


def test_unavailable(monkeypatch):
    def offline():
        raise OperationalError(None, None, Exception("sensitive"))

    monkeypatch.setattr(main.engine, "connect", offline)
    r = client.get("/api/v1/health/ready")
    assert r.status_code == 503 and r.json() == {"ok": False}
