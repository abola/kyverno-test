from unittest.mock import MagicMock, patch

@patch("backend.services.kyverno_status.get_apps_v1")
def test_get_controller_status_healthy(mock_get):
    from backend.services.kyverno_status import get_controller_status
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    mock_deploy = MagicMock()
    mock_deploy.metadata.name = "kyverno-admission-controller"
    mock_deploy.spec.replicas = 1
    mock_deploy.status.ready_replicas = 1
    mock_api.list_namespaced_deployment.return_value.items = [mock_deploy]
    result = get_controller_status()
    assert result["healthy"] is True
    assert len(result["deployments"]) == 1
    assert result["deployments"][0]["name"] == "kyverno-admission-controller"
    assert result["deployments"][0]["readyReplicas"] == 1
    assert result["deployments"][0]["desiredReplicas"] == 1

@patch("backend.services.kyverno_status.get_apps_v1")
def test_get_controller_status_unhealthy(mock_get):
    from backend.services.kyverno_status import get_controller_status
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    mock_deploy = MagicMock()
    mock_deploy.metadata.name = "kyverno-admission-controller"
    mock_deploy.spec.replicas = 1
    mock_deploy.status.ready_replicas = 0
    mock_api.list_namespaced_deployment.return_value.items = [mock_deploy]
    result = get_controller_status()
    assert result["healthy"] is False
