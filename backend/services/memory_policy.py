from backend.k8s_client import get_custom_objects

KYVERNO_GROUP = "kyverno.io"
KYVERNO_VERSION = "v1"
KYVERNO_PLURAL = "clusterpolicies"
LABEL_KEY = "kyverno-mgmt/memory-profile"
MANAGED_BY_LABELS = {
    "managed-by": "kyverno-mgmt",
    "kyverno-mgmt/type": "memory",
}


def build_policy(name: str, label_value: str, memory_limit: str, namespaces: list[str]) -> dict:
    return {
        "apiVersion": "kyverno.io/v1",
        "kind": "ClusterPolicy",
        "metadata": {
            "name": f"kyverno-mgmt-memory-{name}",
            "labels": {**MANAGED_BY_LABELS},
        },
        "spec": {
            "validationFailureAction": "Enforce",
            "rules": [{
                "name": "memory-limit",
                "match": {
                    "resources": {
                        "kinds": ["Pod"],
                        "namespaces": namespaces,
                        "selector": {"matchLabels": {LABEL_KEY: label_value}},
                    }
                },
                "mutate": {
                    "patchStrategicMerge": {
                        "spec": {
                            "containers": [{"(name)": "*", "resources": {"limits": {"memory": memory_limit}}}]
                        }
                    }
                },
            }],
        },
    }


def build_default_policy(memory_limit: str) -> dict:
    return {
        "apiVersion": "kyverno.io/v1",
        "kind": "ClusterPolicy",
        "metadata": {
            "name": "kyverno-mgmt-memory-default",
            "labels": {**MANAGED_BY_LABELS},
        },
        "spec": {
            "validationFailureAction": "Enforce",
            "rules": [{
                "name": "memory-limit-default",
                "match": {"resources": {"kinds": ["Pod"]}},
                "exclude": {
                    "resources": {
                        "selector": {
                            "matchExpressions": [{"key": LABEL_KEY, "operator": "Exists"}]
                        }
                    }
                },
                "mutate": {
                    "patchStrategicMerge": {
                        "spec": {
                            "containers": [{"(name)": "*", "resources": {"limits": {"memory": memory_limit}}}]
                        }
                    }
                },
            }],
        },
    }


def _parse_policy(item: dict) -> dict:
    full_name = item["metadata"]["name"]
    name = full_name.replace("kyverno-mgmt-memory-", "")
    rule = item["spec"]["rules"][0]
    match_res = rule["match"]["resources"]
    namespaces = match_res.get("namespaces", [])
    label_value = match_res.get("selector", {}).get("matchLabels", {}).get(LABEL_KEY, "")
    containers = rule["mutate"]["patchStrategicMerge"]["spec"]["containers"]
    memory_limit = containers[0]["resources"]["limits"]["memory"]
    return {"name": name, "labelValue": label_value, "memoryLimit": memory_limit, "namespaces": namespaces}


def list_policies() -> list[dict]:
    api = get_custom_objects()
    result = api.list_cluster_custom_object(
        group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL,
        label_selector="managed-by=kyverno-mgmt,kyverno-mgmt/type=memory"
    )
    policies = []
    for item in result.get("items", []):
        if item["metadata"]["name"] == "kyverno-mgmt-memory-default":
            continue
        policies.append(_parse_policy(item))
    return policies


def create_policy(name: str, label_value: str, memory_limit: str, namespaces: list[str]) -> dict:
    api = get_custom_objects()
    body = build_policy(name, label_value, memory_limit, namespaces)
    api.create_cluster_custom_object(group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL, body=body)
    return body


def update_policy(name: str, label_value: str, memory_limit: str, namespaces: list[str]) -> dict:
    api = get_custom_objects()
    body = build_policy(name, label_value, memory_limit, namespaces)
    api.replace_cluster_custom_object(group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL, name=f"kyverno-mgmt-memory-{name}", body=body)
    return body


def delete_policy(name: str) -> None:
    api = get_custom_objects()
    api.delete_cluster_custom_object(group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL, name=f"kyverno-mgmt-memory-{name}")


def get_default() -> dict:
    api = get_custom_objects()
    result = api.get_cluster_custom_object(group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL, name="kyverno-mgmt-memory-default")
    containers = result["spec"]["rules"][0]["mutate"]["patchStrategicMerge"]["spec"]["containers"]
    memory_limit = containers[0]["resources"]["limits"]["memory"]
    return {"memoryLimit": memory_limit}


def update_default(memory_limit: str) -> dict:
    api = get_custom_objects()
    body = build_default_policy(memory_limit)
    api.replace_cluster_custom_object(group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL, name="kyverno-mgmt-memory-default", body=body)
    return body
