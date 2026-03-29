from unittest.mock import MagicMock, patch

@patch("backend.services.policy_list.get_custom_objects")
def test_list_all_policies(mock_get):
    from backend.services.policy_list import list_all_policies
    mock_api = MagicMock()
    mock_get.return_value = mock_api
    mock_api.list_cluster_custom_object.return_value = {
        "items": [
            {
                "metadata": {"name": "kyverno-mgmt-memory-frontend", "labels": {"managed-by": "kyverno-mgmt"}},
                "spec": {"validationFailureAction": "Enforce"},
            },
            {
                "metadata": {"name": "some-other-policy", "labels": {}},
                "spec": {"validationFailureAction": "Audit"},
            },
        ]
    }
    result = list_all_policies()
    assert len(result) == 2
    assert result[0]["name"] == "kyverno-mgmt-memory-frontend"
    assert result[0]["type"] == "Cluster"
    assert result[0]["action"] == "Enforce"
    assert result[0]["managedByUs"] is True
    assert result[1]["name"] == "some-other-policy"
    assert result[1]["managedByUs"] is False
