from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

@patch("backend.routers.reports.list_reports")
def test_get_reports(mock_fn):
    mock_fn.return_value = [{"policy": "test", "result": "fail", "message": "err", "severity": "high", "resource": {"name": "pod-1", "namespace": "default", "kind": "Pod"}}]
    resp = client.get("/api/reports")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
