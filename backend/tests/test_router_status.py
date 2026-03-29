from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

@patch("backend.routers.status.get_controller_status")
def test_get_controller_status(mock_fn):
    mock_fn.return_value = {"healthy": True, "deployments": []}
    resp = client.get("/api/status/controller")
    assert resp.status_code == 200
    assert resp.json()["healthy"] is True

@patch("backend.routers.status.list_all_policies")
def test_get_policies(mock_fn):
    mock_fn.return_value = [{"name": "test", "type": "Cluster", "action": "Enforce", "managedByUs": False}]
    resp = client.get("/api/status/policies")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
