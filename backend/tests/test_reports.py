from unittest.mock import MagicMock, patch

@patch("backend.services.reports.get_custom_objects")
def test_list_reports_returns_failures(mock_get):
    from backend.services.reports import list_reports
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    mock_api.list_cluster_custom_object.side_effect = [
        {
            "items": [
                {
                    "metadata": {"name": "report-1", "namespace": "default"},
                    "results": [
                        {
                            "policy": "kyverno-mgmt-memory-frontend",
                            "result": "fail",
                            "message": "memory limit exceeded",
                            "severity": "high",
                            "timestamp": {"nanos": 0, "seconds": 1711700000},
                            "resources": [{"name": "my-pod", "namespace": "default", "kind": "Pod"}],
                        },
                        {
                            "policy": "some-policy",
                            "result": "pass",
                            "message": "ok",
                        },
                    ],
                }
            ]
        },
        {"items": []},
    ]
    result = list_reports()
    assert len(result) == 1
    assert result[0]["policy"] == "kyverno-mgmt-memory-frontend"
    assert result[0]["result"] == "fail"
    assert result[0]["resource"]["name"] == "my-pod"
