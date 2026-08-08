import os

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_netsentry.db")

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_list_devices():
    resp = client.get("/devices")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 3
    assert data[0]["name"] == "edge-router-01"


def test_scan_sync_and_results():
    scan_resp = client.post("/compliance/scan-sync")
    assert scan_resp.status_code == 200

    results_resp = client.get("/compliance/results")
    assert results_resp.status_code == 200
    results = results_resp.json()
    assert len(results) >= 3
