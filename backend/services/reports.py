from backend.k8s_client import get_custom_objects

POLICY_REPORT_GROUP = "wgpolicyk8s.io"
POLICY_REPORT_VERSION = "v1alpha2"

def list_reports() -> list[dict]:
    api = get_custom_objects()
    reports = []
    cluster_reports = api.list_cluster_custom_object(
        group=POLICY_REPORT_GROUP, version=POLICY_REPORT_VERSION, plural="clusterpolicyreports"
    )
    for report in cluster_reports.get("items", []):
        reports.extend(_extract_failures(report))
    ns_reports = api.list_cluster_custom_object(
        group=POLICY_REPORT_GROUP, version=POLICY_REPORT_VERSION, plural="policyreports"
    )
    for report in ns_reports.get("items", []):
        reports.extend(_extract_failures(report))
    return reports

def _extract_failures(report: dict) -> list[dict]:
    failures = []
    for r in report.get("results", []):
        if r.get("result") not in ("fail", "warn"):
            continue
        resources = r.get("resources", [{}])
        resource = resources[0] if resources else {}
        failures.append({
            "policy": r.get("policy", ""),
            "result": r["result"],
            "message": r.get("message", ""),
            "severity": r.get("severity", ""),
            "resource": {
                "name": resource.get("name", ""),
                "namespace": resource.get("namespace", ""),
                "kind": resource.get("kind", ""),
            },
        })
    return failures
