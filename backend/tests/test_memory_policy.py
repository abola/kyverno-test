from unittest.mock import MagicMock, patch

from backend.services.memory_policy import build_policy


def test_build_policy_generates_correct_structure():
    result = build_policy(
        name="frontend",
        label_value="frontend",
        memory_limit="256Mi",
        namespaces=["app-web-*"]
    )
    assert result["apiVersion"] == "kyverno.io/v1"
    assert result["kind"] == "ClusterPolicy"
    assert result["metadata"]["name"] == "kyverno-mgmt-memory-frontend"
    assert result["metadata"]["labels"]["managed-by"] == "kyverno-mgmt"
    assert result["metadata"]["labels"]["kyverno-mgmt/type"] == "memory"
    rule = result["spec"]["rules"][0]
    assert rule["match"]["resources"]["namespaces"] == ["app-web-*"]
    assert rule["match"]["resources"]["selector"]["matchLabels"]["kyverno-mgmt/memory-profile"] == "frontend"
    containers = rule["mutate"]["patchStrategicMerge"]["spec"]["containers"]
    assert containers[0]["resources"]["limits"]["memory"] == "256Mi"


from backend.services.memory_policy import build_default_policy


def test_build_default_policy_excludes_labeled_pods():
    result = build_default_policy(memory_limit="128Mi")
    assert result["metadata"]["name"] == "kyverno-mgmt-memory-default"
    rule = result["spec"]["rules"][0]
    assert rule["match"]["resources"]["kinds"] == ["Pod"]
    exclude_expr = rule["exclude"]["resources"]["selector"]["matchExpressions"]
    assert exclude_expr[0]["key"] == "kyverno-mgmt/memory-profile"
    assert exclude_expr[0]["operator"] == "Exists"
    containers = rule["mutate"]["patchStrategicMerge"]["spec"]["containers"]
    assert containers[0]["resources"]["limits"]["memory"] == "128Mi"


@patch("backend.services.memory_policy.get_custom_objects")
def test_list_policies_returns_managed_policies(mock_get):
    from backend.services.memory_policy import list_policies
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    mock_api.list_cluster_custom_object.return_value = {
        "items": [{
            "metadata": {
                "name": "kyverno-mgmt-memory-frontend",
                "labels": {"managed-by": "kyverno-mgmt", "kyverno-mgmt/type": "memory"},
            },
            "spec": {
                "rules": [{
                    "match": {
                        "resources": {
                            "namespaces": ["app-web-*"],
                            "selector": {"matchLabels": {"kyverno-mgmt/memory-profile": "frontend"}},
                        }
                    },
                    "mutate": {
                        "patchStrategicMerge": {
                            "spec": {"containers": [{"(name)": "*", "resources": {"limits": {"memory": "256Mi"}}}]}
                        }
                    },
                }],
            },
        }]
    }
    result = list_policies()
    assert len(result) == 1
    assert result[0]["name"] == "frontend"
    assert result[0]["labelValue"] == "frontend"
    assert result[0]["memoryLimit"] == "256Mi"
    assert result[0]["namespaces"] == ["app-web-*"]


@patch("backend.services.memory_policy.get_custom_objects")
def test_create_policy_calls_k8s_api(mock_get):
    from backend.services.memory_policy import create_policy
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    create_policy(name="db", label_value="database", memory_limit="1Gi", namespaces=["app-data-*"])
    mock_api.create_cluster_custom_object.assert_called_once()
    body = mock_api.create_cluster_custom_object.call_args[1]["body"]
    assert body["metadata"]["name"] == "kyverno-mgmt-memory-db"


@patch("backend.services.memory_policy.get_custom_objects")
def test_update_policy_calls_k8s_api(mock_get):
    from backend.services.memory_policy import update_policy
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    update_policy(name="db", label_value="database", memory_limit="2Gi", namespaces=["app-data-*"])
    mock_api.replace_cluster_custom_object.assert_called_once()
    body = mock_api.replace_cluster_custom_object.call_args[1]["body"]
    assert body["spec"]["rules"][0]["mutate"]["patchStrategicMerge"]["spec"]["containers"][0]["resources"]["limits"]["memory"] == "2Gi"


@patch("backend.services.memory_policy.get_custom_objects")
def test_delete_policy_calls_k8s_api(mock_get):
    from backend.services.memory_policy import delete_policy
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    delete_policy(name="db")
    mock_api.delete_cluster_custom_object.assert_called_once_with(
        group="kyverno.io", version="v1", plural="clusterpolicies", name="kyverno-mgmt-memory-db"
    )


@patch("backend.services.memory_policy.get_custom_objects")
def test_get_default_returns_memory_limit(mock_get):
    from backend.services.memory_policy import get_default
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    mock_api.get_cluster_custom_object.return_value = {
        "spec": {
            "rules": [{
                "mutate": {
                    "patchStrategicMerge": {
                        "spec": {"containers": [{"(name)": "*", "resources": {"limits": {"memory": "128Mi"}}}]}
                    }
                }
            }]
        }
    }
    result = get_default()
    assert result == {"memoryLimit": "128Mi"}


@patch("backend.services.memory_policy.get_custom_objects")
def test_update_default_calls_replace(mock_get):
    from backend.services.memory_policy import update_default
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    update_default(memory_limit="256Mi")
    mock_api.replace_cluster_custom_object.assert_called_once()
    body = mock_api.replace_cluster_custom_object.call_args[1]["body"]
    assert body["metadata"]["name"] == "kyverno-mgmt-memory-default"
