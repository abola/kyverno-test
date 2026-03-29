from backend.k8s_client import get_apps_v1

KYVERNO_NAMESPACE = "kyverno"

def get_controller_status() -> dict:
    api = get_apps_v1()
    deploys = api.list_namespaced_deployment(namespace=KYVERNO_NAMESPACE).items
    deployments = []
    all_healthy = True
    for d in deploys:
        ready = d.status.ready_replicas or 0
        desired = d.spec.replicas or 0
        if ready < desired:
            all_healthy = False
        deployments.append({
            "name": d.metadata.name,
            "readyReplicas": ready,
            "desiredReplicas": desired,
        })
    return {"healthy": all_healthy, "deployments": deployments}
