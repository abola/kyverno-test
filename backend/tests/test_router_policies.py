from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

@patch("backend.routers.policies.list_policies")
def test_get_memory_policies(mock_fn):
    mock_fn.return_value = [{"name": "frontend", "labelValue": "frontend", "memoryLimit": "256Mi", "namespaces": ["app-*"]}]
    resp = client.get("/api/policies/memory")
    assert resp.status_code == 200
    assert len(resp.json()) == 1

@patch("backend.routers.policies.create_policy")
def test_create_memory_policy(mock_fn):
    mock_fn.return_value = {}
    resp = client.post("/api/policies/memory", json={
        "name": "frontend", "labelValue": "frontend", "memoryLimit": "256Mi", "namespaces": ["app-*"]
    })
    assert resp.status_code == 201

@patch("backend.routers.policies.update_policy")
def test_update_memory_policy(mock_fn):
    mock_fn.return_value = {}
    resp = client.put("/api/policies/memory/frontend", json={
        "name": "frontend", "labelValue": "frontend", "memoryLimit": "512Mi", "namespaces": ["app-*"]
    })
    assert resp.status_code == 200

@patch("backend.routers.policies.delete_policy")
def test_delete_memory_policy(mock_fn):
    resp = client.delete("/api/policies/memory/frontend")
    assert resp.status_code == 204

@patch("backend.routers.policies.get_default")
def test_get_default(mock_fn):
    mock_fn.return_value = {"memoryLimit": "128Mi"}
    resp = client.get("/api/policies/memory/default")
    assert resp.status_code == 200
    assert resp.json()["memoryLimit"] == "128Mi"

@patch("backend.routers.policies.update_default")
def test_update_default(mock_fn):
    mock_fn.return_value = {}
    resp = client.put("/api/policies/memory/default", json={"memoryLimit": "256Mi"})
    assert resp.status_code == 200
