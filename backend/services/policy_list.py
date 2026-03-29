from backend.k8s_client import get_custom_objects

KYVERNO_GROUP = "kyverno.io"
KYVERNO_VERSION = "v1"

def list_all_policies() -> list[dict]:
    api = get_custom_objects()
    result = api.list_cluster_custom_object(
        group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural="clusterpolicies"
    )
    policies = []
    for item in result.get("items", []):
        labels = item.get("metadata", {}).get("labels", {}) or {}
        policies.append({
            "name": item["metadata"]["name"],
            "type": "Cluster",
            "action": item.get("spec", {}).get("validationFailureAction", "N/A"),
            "managedByUs": labels.get("managed-by") == "kyverno-mgmt",
        })
    return policies
