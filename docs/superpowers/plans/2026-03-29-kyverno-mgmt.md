# Kyverno Policy Management 實作計畫

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 建立一個部署在 K8s 上的 Web 應用，透過瀏覽器管理 Kyverno memory limit policy。

**Architecture:** React 前端 + Python FastAPI 後端，打包為單一 container。後端透過 in-cluster ServiceAccount 與 K8s API 溝通，直接操作 ClusterPolicy 作為 source of truth，無資料庫。

**Tech Stack:** React, Python 3.12, FastAPI, kubernetes Python client, Docker multi-stage build

---

## 檔案結構

```
kyverno/
├── backend/
│   ├── requirements.txt          # Python 依賴
│   ├── main.py                   # FastAPI 入口，掛載路由 + 靜態檔
│   ├── k8s_client.py             # K8s API client 封裝（載入 in-cluster config）
│   ├── routers/
│   │   ├── status.py             # /api/status/* 路由
│   │   ├── policies.py           # /api/policies/memory/* 路由
│   │   └── reports.py            # /api/reports/* 路由
│   ├── services/
│   │   ├── kyverno_status.py     # 讀取 Kyverno controller 狀態
│   │   ├── policy_list.py        # 讀取所有 Kyverno policy
│   │   ├── memory_policy.py      # Memory policy CRUD（產生/讀取/更新/刪除 ClusterPolicy）
│   │   └── reports.py            # 讀取 PolicyReport 違規紀錄
│   └── tests/
│       ├── conftest.py           # 共用 fixture（mock K8s client）
│       ├── test_memory_policy.py # memory_policy service 測試
│       ├── test_kyverno_status.py# kyverno_status service 測試
│       ├── test_policy_list.py   # policy_list service 測試
│       ├── test_reports.py       # reports service 測試
│       ├── test_router_status.py # status 路由整合測試
│       ├── test_router_policies.py # policies 路由整合測試
│       └── test_router_reports.py  # reports 路由整合測試
├── frontend/
│   ├── package.json
│   ├── src/
│   │   ├── App.jsx               # 主應用，路由設定 + 側邊欄
│   │   ├── api.js                # API client（封裝 fetch 呼叫）
│   │   ├── pages/
│   │   │   ├── StatusPage.jsx    # 狀態總覽頁面
│   │   │   ├── RulesPage.jsx     # 規則管理頁面
│   │   │   └── ReportsPage.jsx   # 違規報告頁面
│   │   └── components/
│   │       ├── HealthBadge.jsx   # Controller 健康狀態燈號
│   │       ├── PolicyTable.jsx   # Policy 列表表格
│   │       ├── RuleForm.jsx      # 新增/編輯規則表單
│   │       ├── RuleTable.jsx     # 規則列表表格
│   │       ├── DefaultSetting.jsx# 預設值設定區塊
│   │       └── ReportTable.jsx   # 違規報告表格
│   └── public/
│       └── index.html
├── deploy/
│   ├── namespace.yaml
│   ├── serviceaccount.yaml
│   ├── clusterrole.yaml
│   ├── clusterrolebinding.yaml
│   ├── deployment.yaml
│   └── service.yaml
├── Dockerfile
├── design.md
├── CLAUDE.md
└── README.md
```

---

## Task 1: 專案初始化 — 後端骨架

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/main.py`
- Create: `backend/k8s_client.py`
- Create: `backend/routers/__init__.py`
- Create: `backend/services/__init__.py`
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/conftest.py`

- [ ] **Step 1: 建立 requirements.txt**

```
fastapi==0.115.0
uvicorn==0.30.0
kubernetes==31.0.0
pytest==8.3.0
httpx==0.27.0
```

- [ ] **Step 2: 建立 K8s client 封裝**

```python
# backend/k8s_client.py
from kubernetes import client, config

_api_client = None

def get_api_client() -> client.ApiClient:
    """取得 K8s API client（in-cluster 或 kubeconfig）"""
    global _api_client
    if _api_client is None:
        try:
            config.load_incluster_config()
        except config.ConfigException:
            config.load_kube_config()
        _api_client = client.ApiClient()
    return _api_client

def get_apps_v1() -> client.AppsV1Api:
    return client.AppsV1Api(get_api_client())

def get_core_v1() -> client.CoreV1Api:
    return client.CoreV1Api(get_api_client())

def get_custom_objects() -> client.CustomObjectsApi:
    return client.CustomObjectsApi(get_api_client())
```

- [ ] **Step 3: 建立 FastAPI 入口**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="Kyverno Policy Management")

# 路由會在後續 task 掛載

# 靜態檔（React build 產物）
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
```

- [ ] **Step 4: 建立測試 conftest**

```python
# backend/tests/conftest.py
from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def mock_custom_objects():
    """Mock K8s CustomObjectsApi"""
    with patch("backend.services.memory_policy.get_custom_objects") as mock:
        yield mock.return_value

@pytest.fixture
def mock_apps_v1():
    """Mock K8s AppsV1Api"""
    with patch("backend.services.kyverno_status.get_apps_v1") as mock:
        yield mock.return_value

@pytest.fixture
def mock_core_v1():
    """Mock K8s CoreV1Api"""
    with patch("backend.services.kyverno_status.get_core_v1") as mock:
        yield mock.return_value
```

- [ ] **Step 5: 建立空的 __init__.py 檔案**

```bash
touch backend/routers/__init__.py backend/services/__init__.py backend/tests/__init__.py
```

- [ ] **Step 6: 驗證 FastAPI 可啟動**

```bash
cd backend && pip install -r requirements.txt && python -c "from main import app; print('OK')"
```
Expected: `OK`

- [ ] **Step 7: Commit**

```bash
git add backend/
git commit -m "feat: 初始化後端專案骨架 — FastAPI + K8s client"
```

---

## Task 2: Memory Policy Service — 產生 ClusterPolicy

**Files:**
- Create: `backend/services/memory_policy.py`
- Create: `backend/tests/test_memory_policy.py`

- [ ] **Step 1: 寫失敗測試 — build_policy 產生正確的 ClusterPolicy 結構**

```python
# backend/tests/test_memory_policy.py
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
```

- [ ] **Step 2: 執行測試確認失敗**

```bash
cd backend && python -m pytest tests/test_memory_policy.py::test_build_policy_generates_correct_structure -v
```
Expected: FAIL — `ImportError: cannot import name 'build_policy'`

- [ ] **Step 3: 實作 build_policy**

```python
# backend/services/memory_policy.py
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
    """組裝一條 memory limit ClusterPolicy"""
    return {
        "apiVersion": "kyverno.io/v1",
        "kind": "ClusterPolicy",
        "metadata": {
            "name": f"kyverno-mgmt-memory-{name}",
            "labels": {**MANAGED_BY_LABELS},
        },
        "spec": {
            "validationFailureAction": "Enforce",
            "rules": [
                {
                    "name": "memory-limit",
                    "match": {
                        "resources": {
                            "kinds": ["Pod"],
                            "namespaces": namespaces,
                            "selector": {
                                "matchLabels": {
                                    LABEL_KEY: label_value,
                                }
                            },
                        }
                    },
                    "mutate": {
                        "patchStrategicMerge": {
                            "spec": {
                                "containers": [
                                    {
                                        "(name)": "*",
                                        "resources": {
                                            "limits": {
                                                "memory": memory_limit,
                                            }
                                        },
                                    }
                                ]
                            }
                        }
                    },
                }
            ],
        },
    }
```

- [ ] **Step 4: 執行測試確認通過**

```bash
cd backend && python -m pytest tests/test_memory_policy.py::test_build_policy_generates_correct_structure -v
```
Expected: PASS

- [ ] **Step 5: 寫失敗測試 — build_default_policy 產生預設值 ClusterPolicy**

```python
# backend/tests/test_memory_policy.py（追加）
from backend.services.memory_policy import build_default_policy

def test_build_default_policy_excludes_labeled_pods():
    result = build_default_policy(memory_limit="128Mi")
    assert result["metadata"]["name"] == "kyverno-mgmt-memory-default"

    rule = result["spec"]["rules"][0]
    # 確認 match 所有 Pod
    assert rule["match"]["resources"]["kinds"] == ["Pod"]
    # 確認 exclude 有 label 的 Pod
    exclude_expr = rule["exclude"]["resources"]["selector"]["matchExpressions"]
    assert exclude_expr[0]["key"] == "kyverno-mgmt/memory-profile"
    assert exclude_expr[0]["operator"] == "Exists"
    # 確認 mutate memory
    containers = rule["mutate"]["patchStrategicMerge"]["spec"]["containers"]
    assert containers[0]["resources"]["limits"]["memory"] == "128Mi"
```

- [ ] **Step 6: 執行測試確認失敗**

```bash
cd backend && python -m pytest tests/test_memory_policy.py::test_build_default_policy_excludes_labeled_pods -v
```
Expected: FAIL — `ImportError: cannot import name 'build_default_policy'`

- [ ] **Step 7: 實作 build_default_policy**

```python
# backend/services/memory_policy.py（追加）

def build_default_policy(memory_limit: str) -> dict:
    """組裝預設值 ClusterPolicy — 匹配所有未標記的 Pod"""
    return {
        "apiVersion": "kyverno.io/v1",
        "kind": "ClusterPolicy",
        "metadata": {
            "name": "kyverno-mgmt-memory-default",
            "labels": {**MANAGED_BY_LABELS},
        },
        "spec": {
            "validationFailureAction": "Enforce",
            "rules": [
                {
                    "name": "memory-limit-default",
                    "match": {
                        "resources": {
                            "kinds": ["Pod"],
                        }
                    },
                    "exclude": {
                        "resources": {
                            "selector": {
                                "matchExpressions": [
                                    {
                                        "key": LABEL_KEY,
                                        "operator": "Exists",
                                    }
                                ]
                            }
                        }
                    },
                    "mutate": {
                        "patchStrategicMerge": {
                            "spec": {
                                "containers": [
                                    {
                                        "(name)": "*",
                                        "resources": {
                                            "limits": {
                                                "memory": memory_limit,
                                            }
                                        },
                                    }
                                ]
                            }
                        }
                    },
                }
            ],
        },
    }
```

- [ ] **Step 8: 執行測試確認通過**

```bash
cd backend && python -m pytest tests/test_memory_policy.py -v
```
Expected: 2 tests PASS

- [ ] **Step 9: 寫失敗測試 — CRUD 操作（list / create / update / delete）**

```python
# backend/tests/test_memory_policy.py（追加）
from unittest.mock import MagicMock, patch

@patch("backend.services.memory_policy.get_custom_objects")
def test_list_policies_returns_managed_policies(mock_get):
    from backend.services.memory_policy import list_policies

    mock_api = MagicMock()
    mock_get.return_value = mock_api
    mock_api.list_cluster_custom_object.return_value = {
        "items": [
            {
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
            }
        ]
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
```

- [ ] **Step 10: 執行測試確認失敗**

```bash
cd backend && python -m pytest tests/test_memory_policy.py -v
```
Expected: 4 new tests FAIL

- [ ] **Step 11: 實作 list_policies / create_policy / update_policy / delete_policy**

```python
# backend/services/memory_policy.py（追加）

def _parse_policy(item: dict) -> dict:
    """從 ClusterPolicy 物件解析出使用者可讀的規則資訊"""
    full_name = item["metadata"]["name"]
    name = full_name.replace("kyverno-mgmt-memory-", "")
    rule = item["spec"]["rules"][0]
    match_res = rule["match"]["resources"]
    namespaces = match_res.get("namespaces", [])
    label_value = match_res.get("selector", {}).get("matchLabels", {}).get(LABEL_KEY, "")
    containers = rule["mutate"]["patchStrategicMerge"]["spec"]["containers"]
    memory_limit = containers[0]["resources"]["limits"]["memory"]
    return {
        "name": name,
        "labelValue": label_value,
        "memoryLimit": memory_limit,
        "namespaces": namespaces,
    }


def list_policies() -> list[dict]:
    """列出所有由本系統管理的 memory policy"""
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
    """建立一條新的 memory limit ClusterPolicy"""
    api = get_custom_objects()
    body = build_policy(name, label_value, memory_limit, namespaces)
    api.create_cluster_custom_object(
        group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL, body=body
    )
    return body


def update_policy(name: str, label_value: str, memory_limit: str, namespaces: list[str]) -> dict:
    """更新一條 memory limit ClusterPolicy"""
    api = get_custom_objects()
    body = build_policy(name, label_value, memory_limit, namespaces)
    api.replace_cluster_custom_object(
        group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL,
        name=f"kyverno-mgmt-memory-{name}", body=body
    )
    return body


def delete_policy(name: str) -> None:
    """刪除一條 memory limit ClusterPolicy"""
    api = get_custom_objects()
    api.delete_cluster_custom_object(
        group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL,
        name=f"kyverno-mgmt-memory-{name}"
    )
```

- [ ] **Step 12: 執行所有測試確認通過**

```bash
cd backend && python -m pytest tests/test_memory_policy.py -v
```
Expected: 6 tests PASS

- [ ] **Step 13: 寫失敗測試 — 預設值 CRUD（get_default / update_default）**

```python
# backend/tests/test_memory_policy.py（追加）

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
```

- [ ] **Step 14: 執行測試確認失敗**

```bash
cd backend && python -m pytest tests/test_memory_policy.py::test_get_default_returns_memory_limit tests/test_memory_policy.py::test_update_default_calls_replace -v
```
Expected: FAIL

- [ ] **Step 15: 實作 get_default / update_default**

```python
# backend/services/memory_policy.py（追加）

def get_default() -> dict:
    """取得預設值 memory limit"""
    api = get_custom_objects()
    result = api.get_cluster_custom_object(
        group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL,
        name="kyverno-mgmt-memory-default"
    )
    containers = result["spec"]["rules"][0]["mutate"]["patchStrategicMerge"]["spec"]["containers"]
    memory_limit = containers[0]["resources"]["limits"]["memory"]
    return {"memoryLimit": memory_limit}


def update_default(memory_limit: str) -> dict:
    """更新預設值 memory limit"""
    api = get_custom_objects()
    body = build_default_policy(memory_limit)
    api.replace_cluster_custom_object(
        group=KYVERNO_GROUP, version=KYVERNO_VERSION, plural=KYVERNO_PLURAL,
        name="kyverno-mgmt-memory-default", body=body
    )
    return body
```

- [ ] **Step 16: 執行所有測試確認通過**

```bash
cd backend && python -m pytest tests/test_memory_policy.py -v
```
Expected: 8 tests PASS

- [ ] **Step 17: Commit**

```bash
git add backend/services/memory_policy.py backend/tests/test_memory_policy.py
git commit -m "feat: Memory policy service — 產生 ClusterPolicy + CRUD 操作"
```

---

## Task 3: Kyverno Status Service

**Files:**
- Create: `backend/services/kyverno_status.py`
- Create: `backend/tests/test_kyverno_status.py`

- [ ] **Step 1: 寫失敗測試 — 取得 controller 狀態**

```python
# backend/tests/test_kyverno_status.py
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
```

- [ ] **Step 2: 執行測試確認失敗**

```bash
cd backend && python -m pytest tests/test_kyverno_status.py -v
```
Expected: FAIL

- [ ] **Step 3: 實作 get_controller_status**

```python
# backend/services/kyverno_status.py
from backend.k8s_client import get_apps_v1

KYVERNO_NAMESPACE = "kyverno"

def get_controller_status() -> dict:
    """取得 Kyverno controller 的運行狀態"""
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

    return {
        "healthy": all_healthy,
        "deployments": deployments,
    }
```

- [ ] **Step 4: 執行測試確認通過**

```bash
cd backend && python -m pytest tests/test_kyverno_status.py -v
```
Expected: 2 tests PASS

- [ ] **Step 5: Commit**

```bash
git add backend/services/kyverno_status.py backend/tests/test_kyverno_status.py
git commit -m "feat: Kyverno controller 狀態查詢 service"
```

---

## Task 4: Policy List Service

**Files:**
- Create: `backend/services/policy_list.py`
- Create: `backend/tests/test_policy_list.py`

- [ ] **Step 1: 寫失敗測試 — 列出所有 policy**

```python
# backend/tests/test_policy_list.py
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
```

- [ ] **Step 2: 執行測試確認失敗**

```bash
cd backend && python -m pytest tests/test_policy_list.py -v
```
Expected: FAIL

- [ ] **Step 3: 實作 list_all_policies**

```python
# backend/services/policy_list.py
from backend.k8s_client import get_custom_objects

KYVERNO_GROUP = "kyverno.io"
KYVERNO_VERSION = "v1"

def list_all_policies() -> list[dict]:
    """列出叢集中所有 Kyverno ClusterPolicy"""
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
```

- [ ] **Step 4: 執行測試確認通過**

```bash
cd backend && python -m pytest tests/test_policy_list.py -v
```
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/services/policy_list.py backend/tests/test_policy_list.py
git commit -m "feat: 列出所有 Kyverno policy service"
```

---

## Task 5: Reports Service

**Files:**
- Create: `backend/services/reports.py`
- Create: `backend/tests/test_reports.py`

- [ ] **Step 1: 寫失敗測試 — 列出違規報告**

```python
# backend/tests/test_reports.py
from unittest.mock import MagicMock, patch

@patch("backend.services.reports.get_custom_objects")
def test_list_reports_returns_failures(mock_get):
    from backend.services.reports import list_reports

    mock_api = MagicMock()
    mock_get.return_value = mock_api

    mock_api.list_cluster_custom_object.return_value = {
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
    }

    result = list_reports()
    # 只回傳 fail/warn，不回傳 pass
    assert len(result) == 1
    assert result[0]["policy"] == "kyverno-mgmt-memory-frontend"
    assert result[0]["result"] == "fail"
    assert result[0]["resource"]["name"] == "my-pod"
```

- [ ] **Step 2: 執行測試確認失敗**

```bash
cd backend && python -m pytest tests/test_reports.py -v
```
Expected: FAIL

- [ ] **Step 3: 實作 list_reports**

```python
# backend/services/reports.py
from backend.k8s_client import get_custom_objects

POLICY_REPORT_GROUP = "wgpolicyk8s.io"
POLICY_REPORT_VERSION = "v1alpha2"

def list_reports() -> list[dict]:
    """列出所有違規（fail/warn）的 PolicyReport 結果"""
    api = get_custom_objects()
    reports = []

    # ClusterPolicyReport
    cluster_reports = api.list_cluster_custom_object(
        group=POLICY_REPORT_GROUP, version=POLICY_REPORT_VERSION, plural="clusterpolicyreports"
    )
    for report in cluster_reports.get("items", []):
        reports.extend(_extract_failures(report))

    # PolicyReport（各 namespace）
    ns_reports = api.list_cluster_custom_object(
        group=POLICY_REPORT_GROUP, version=POLICY_REPORT_VERSION, plural="policyreports"
    )
    for report in ns_reports.get("items", []):
        reports.extend(_extract_failures(report))

    return reports


def _extract_failures(report: dict) -> list[dict]:
    """從單一 report 中擷取 fail/warn 的結果"""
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
```

- [ ] **Step 4: 執行測試確認通過**

```bash
cd backend && python -m pytest tests/test_reports.py -v
```
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/services/reports.py backend/tests/test_reports.py
git commit -m "feat: 違規報告查詢 service"
```

---

## Task 6: API 路由層

**Files:**
- Create: `backend/routers/status.py`
- Create: `backend/routers/policies.py`
- Create: `backend/routers/reports.py`
- Modify: `backend/main.py`
- Create: `backend/tests/test_router_status.py`
- Create: `backend/tests/test_router_policies.py`
- Create: `backend/tests/test_router_reports.py`

- [ ] **Step 1: 寫失敗測試 — status 路由**

```python
# backend/tests/test_router_status.py
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

@patch("backend.routers.status.get_controller_status")
def test_get_controller_status(mock_fn):
    mock_fn.return_value = {"healthy": True, "deployments": []}
    resp = client.get("/api/status/controller")
    assert resp.status_code == 200
    assert resp.json()["healthy"] is True

@patch("backend.routers.status.list_all_policies")
def test_get_policies(mock_fn):
    mock_fn.return_value = [{"name": "test", "type": "Cluster", "action": "Enforce", "managedByUs": False}]
    resp = client.get("/api/status/policies")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
```

- [ ] **Step 2: 執行測試確認失敗**

```bash
cd backend && python -m pytest tests/test_router_status.py -v
```
Expected: FAIL — router 尚未建立

- [ ] **Step 3: 實作 status 路由**

```python
# backend/routers/status.py
from fastapi import APIRouter
from backend.services.kyverno_status import get_controller_status
from backend.services.policy_list import list_all_policies

router = APIRouter(prefix="/api/status", tags=["status"])

@router.get("/controller")
def controller_status():
    return get_controller_status()

@router.get("/policies")
def policies():
    return list_all_policies()
```

- [ ] **Step 4: 寫失敗測試 — policies 路由**

```python
# backend/tests/test_router_policies.py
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
```

- [ ] **Step 5: 實作 policies 路由**

```python
# backend/routers/policies.py
import re
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator

from backend.services.memory_policy import (
    list_policies, create_policy, update_policy, delete_policy,
    get_default, update_default,
)

router = APIRouter(prefix="/api/policies", tags=["policies"])

class PolicyRequest(BaseModel):
    name: str
    labelValue: str
    memoryLimit: str
    namespaces: list[str]

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if not re.match(r"^[a-z0-9\-]+$", v):
            raise ValueError("名稱僅允許小寫英數與 -")
        return v

    @field_validator("memoryLimit")
    @classmethod
    def validate_memory(cls, v: str) -> str:
        if not re.match(r"^\d+(Mi|Gi)$", v):
            raise ValueError("格式需為數字加 Mi 或 Gi，例如 256Mi")
        return v

    @field_validator("namespaces")
    @classmethod
    def validate_namespaces(cls, v: list[str]) -> list[str]:
        if len(v) == 0:
            raise ValueError("至少需要一個 namespace")
        return v

class DefaultRequest(BaseModel):
    memoryLimit: str

    @field_validator("memoryLimit")
    @classmethod
    def validate_memory(cls, v: str) -> str:
        if not re.match(r"^\d+(Mi|Gi)$", v):
            raise ValueError("格式需為數字加 Mi 或 Gi，例如 256Mi")
        return v

@router.get("/memory")
def get_policies():
    return list_policies()

@router.post("/memory", status_code=201)
def post_policy(req: PolicyRequest):
    return create_policy(req.name, req.labelValue, req.memoryLimit, req.namespaces)

@router.put("/memory/{name}")
def put_policy(name: str, req: PolicyRequest):
    return update_policy(name, req.labelValue, req.memoryLimit, req.namespaces)

@router.delete("/memory/{name}", status_code=204)
def remove_policy(name: str):
    delete_policy(name)

@router.get("/memory/default")
def get_default_policy():
    return get_default()

@router.put("/memory/default")
def put_default_policy(req: DefaultRequest):
    return update_default(req.memoryLimit)
```

- [ ] **Step 6: 寫失敗測試 — reports 路由**

```python
# backend/tests/test_router_reports.py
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
```

- [ ] **Step 7: 實作 reports 路由**

```python
# backend/routers/reports.py
from fastapi import APIRouter
from backend.services.reports import list_reports

router = APIRouter(prefix="/api", tags=["reports"])

@router.get("/reports")
def get_reports():
    return list_reports()
```

- [ ] **Step 8: 更新 main.py 掛載所有路由**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os

from backend.routers import status, policies, reports

app = FastAPI(title="Kyverno Policy Management")

app.include_router(status.router)
app.include_router(policies.router)
app.include_router(reports.router)

# 靜態檔（React build 產物）
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
```

- [ ] **Step 9: 執行所有路由測試**

```bash
cd backend && python -m pytest tests/test_router_status.py tests/test_router_policies.py tests/test_router_reports.py -v
```
Expected: 全部 PASS

- [ ] **Step 10: 執行全部後端測試**

```bash
cd backend && python -m pytest tests/ -v
```
Expected: 全部 PASS

- [ ] **Step 11: Commit**

```bash
git add backend/routers/ backend/main.py backend/tests/test_router_*.py
git commit -m "feat: API 路由層 — status / policies / reports"
```

---

## Task 7: 前端初始化 + API Client

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/public/index.html`
- Create: `frontend/src/index.jsx`
- Create: `frontend/src/App.jsx`
- Create: `frontend/src/api.js`

- [ ] **Step 1: 初始化 React 專案**

```bash
cd frontend && npx create-react-app . --template minimal 2>/dev/null || true
```

如果 create-react-app 不可用，手動建立：

```json
// frontend/package.json
{
  "name": "kyverno-mgmt-frontend",
  "version": "0.1.0",
  "private": true,
  "dependencies": {
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "react-router-dom": "^6.26.0",
    "react-scripts": "5.0.1"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test"
  },
  "proxy": "http://localhost:8000",
  "browserslist": {
    "production": [">0.2%", "not dead", "not op_mini all"],
    "development": ["last 1 chrome version"]
  }
}
```

- [ ] **Step 2: 建立 index.html**

```html
<!-- frontend/public/index.html -->
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Kyverno Policy Management</title>
</head>
<body>
  <div id="root"></div>
</body>
</html>
```

- [ ] **Step 3: 建立 API client**

```javascript
// frontend/src/api.js
const BASE = "/api";

async function request(path, options = {}) {
  const resp = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!resp.ok) {
    const err = await resp.text();
    throw new Error(err || resp.statusText);
  }
  if (resp.status === 204) return null;
  return resp.json();
}

// 狀態
export const getControllerStatus = () => request("/status/controller");
export const getAllPolicies = () => request("/status/policies");

// 規則
export const getMemoryPolicies = () => request("/policies/memory");
export const createMemoryPolicy = (data) =>
  request("/policies/memory", { method: "POST", body: JSON.stringify(data) });
export const updateMemoryPolicy = (name, data) =>
  request(`/policies/memory/${name}`, { method: "PUT", body: JSON.stringify(data) });
export const deleteMemoryPolicy = (name) =>
  request(`/policies/memory/${name}`, { method: "DELETE" });

// 預設值
export const getDefault = () => request("/policies/memory/default");
export const updateDefault = (data) =>
  request("/policies/memory/default", { method: "PUT", body: JSON.stringify(data) });

// 違規報告
export const getReports = () => request("/reports");
```

- [ ] **Step 4: 建立 App.jsx 骨架**

```jsx
// frontend/src/App.jsx
import React from "react";
import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import StatusPage from "./pages/StatusPage";
import RulesPage from "./pages/RulesPage";
import ReportsPage from "./pages/ReportsPage";

function App() {
  return (
    <BrowserRouter>
      <div style={{ display: "flex", minHeight: "100vh" }}>
        <nav style={{ width: 200, padding: 16, borderRight: "1px solid #ddd" }}>
          <h3>Kyverno 管理</h3>
          <ul style={{ listStyle: "none", padding: 0 }}>
            <li><NavLink to="/">狀態總覽</NavLink></li>
            <li><NavLink to="/rules">規則管理</NavLink></li>
            <li><NavLink to="/reports">違規報告</NavLink></li>
          </ul>
        </nav>
        <main style={{ flex: 1, padding: 24 }}>
          <Routes>
            <Route path="/" element={<StatusPage />} />
            <Route path="/rules" element={<RulesPage />} />
            <Route path="/reports" element={<ReportsPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
```

- [ ] **Step 5: 建立 index.jsx**

```jsx
// frontend/src/index.jsx
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<App />);
```

- [ ] **Step 6: 建立空的頁面佔位元件**

```jsx
// frontend/src/pages/StatusPage.jsx
import React from "react";
export default function StatusPage() {
  return <div><h2>狀態總覽</h2><p>載入中...</p></div>;
}
```

```jsx
// frontend/src/pages/RulesPage.jsx
import React from "react";
export default function RulesPage() {
  return <div><h2>規則管理</h2><p>載入中...</p></div>;
}
```

```jsx
// frontend/src/pages/ReportsPage.jsx
import React from "react";
export default function ReportsPage() {
  return <div><h2>違規報告</h2><p>載入中...</p></div>;
}
```

- [ ] **Step 7: 安裝依賴並驗證 build**

```bash
cd frontend && npm install && npm run build
```
Expected: build 成功，產出 `build/` 目錄

- [ ] **Step 8: Commit**

```bash
git add frontend/
git commit -m "feat: 前端初始化 — React + API client + 路由骨架"
```

---

## Task 8: 狀態總覽頁面

**Files:**
- Create: `frontend/src/components/HealthBadge.jsx`
- Create: `frontend/src/components/PolicyTable.jsx`
- Modify: `frontend/src/pages/StatusPage.jsx`

- [ ] **Step 1: 建立 HealthBadge 元件**

```jsx
// frontend/src/components/HealthBadge.jsx
import React from "react";

export default function HealthBadge({ healthy, deployments }) {
  const color = healthy ? "#4caf50" : "#f44336";
  const label = healthy ? "正常運行" : "異常";

  return (
    <div style={{ marginBottom: 24 }}>
      <h3>
        Controller 狀態：
        <span style={{ color, marginLeft: 8 }}>{label}</span>
      </h3>
      <table border="1" cellPadding="8" style={{ borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th>Deployment</th>
            <th>Ready / Desired</th>
          </tr>
        </thead>
        <tbody>
          {deployments.map((d) => (
            <tr key={d.name}>
              <td>{d.name}</td>
              <td>{d.readyReplicas} / {d.desiredReplicas}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
```

- [ ] **Step 2: 建立 PolicyTable 元件**

```jsx
// frontend/src/components/PolicyTable.jsx
import React from "react";

export default function PolicyTable({ policies }) {
  return (
    <div>
      <h3>Policy 列表</h3>
      <table border="1" cellPadding="8" style={{ borderCollapse: "collapse", width: "100%" }}>
        <thead>
          <tr>
            <th>名稱</th>
            <th>類型</th>
            <th>動作</th>
            <th>本系統管理</th>
          </tr>
        </thead>
        <tbody>
          {policies.map((p) => (
            <tr key={p.name}>
              <td>{p.name}</td>
              <td>{p.type}</td>
              <td>{p.action}</td>
              <td>{p.managedByUs ? "是" : "否"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
```

- [ ] **Step 3: 更新 StatusPage 串接 API**

```jsx
// frontend/src/pages/StatusPage.jsx
import React, { useState, useEffect } from "react";
import { getControllerStatus, getAllPolicies } from "../api";
import HealthBadge from "../components/HealthBadge";
import PolicyTable from "../components/PolicyTable";

export default function StatusPage() {
  const [status, setStatus] = useState(null);
  const [policies, setPolicies] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([getControllerStatus(), getAllPolicies()])
      .then(([s, p]) => {
        setStatus(s);
        setPolicies(p);
      })
      .catch((e) => setError(e.message));
  }, []);

  if (error) return <div style={{ color: "red" }}>錯誤：{error}</div>;
  if (!status) return <div>載入中...</div>;

  return (
    <div>
      <h2>狀態總覽</h2>
      <HealthBadge healthy={status.healthy} deployments={status.deployments} />
      <PolicyTable policies={policies} />
    </div>
  );
}
```

- [ ] **Step 4: 驗證 build**

```bash
cd frontend && npm run build
```
Expected: build 成功

- [ ] **Step 5: Commit**

```bash
git add frontend/src/components/HealthBadge.jsx frontend/src/components/PolicyTable.jsx frontend/src/pages/StatusPage.jsx
git commit -m "feat: 狀態總覽頁面 — controller 燈號 + policy 列表"
```

---

## Task 9: 規則管理頁面

**Files:**
- Create: `frontend/src/components/RuleTable.jsx`
- Create: `frontend/src/components/RuleForm.jsx`
- Create: `frontend/src/components/DefaultSetting.jsx`
- Modify: `frontend/src/pages/RulesPage.jsx`

- [ ] **Step 1: 建立 RuleTable 元件**

```jsx
// frontend/src/components/RuleTable.jsx
import React from "react";

export default function RuleTable({ rules, onEdit, onDelete }) {
  return (
    <table border="1" cellPadding="8" style={{ borderCollapse: "collapse", width: "100%" }}>
      <thead>
        <tr>
          <th>名稱</th>
          <th>Label 值</th>
          <th>Memory Limit</th>
          <th>Namespace 範圍</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        {rules.map((r) => (
          <tr key={r.name}>
            <td>{r.name}</td>
            <td>{r.labelValue}</td>
            <td>{r.memoryLimit}</td>
            <td>{r.namespaces.join(", ")}</td>
            <td>
              <button onClick={() => onEdit(r)}>編輯</button>{" "}
              <button onClick={() => onDelete(r.name)}>刪除</button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
```

- [ ] **Step 2: 建立 RuleForm 元件**

```jsx
// frontend/src/components/RuleForm.jsx
import React, { useState, useEffect } from "react";

export default function RuleForm({ initial, onSubmit, onCancel }) {
  const [name, setName] = useState("");
  const [labelValue, setLabelValue] = useState("");
  const [memoryLimit, setMemoryLimit] = useState("");
  const [namespaces, setNamespaces] = useState("");

  useEffect(() => {
    if (initial) {
      setName(initial.name || "");
      setLabelValue(initial.labelValue || "");
      setMemoryLimit(initial.memoryLimit || "");
      setNamespaces((initial.namespaces || []).join(", "));
    }
  }, [initial]);

  const isEditing = initial && initial.name;

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({
      name,
      labelValue,
      memoryLimit,
      namespaces: namespaces.split(",").map((s) => s.trim()).filter(Boolean),
    });
  };

  return (
    <form onSubmit={handleSubmit} style={{ marginBottom: 24, padding: 16, border: "1px solid #ddd" }}>
      <h3>{isEditing ? "編輯規則" : "新增規則"}</h3>
      <div style={{ marginBottom: 8 }}>
        <label>名稱：</label>
        <input value={name} onChange={(e) => setName(e.target.value)} disabled={isEditing} required />
      </div>
      <div style={{ marginBottom: 8 }}>
        <label>Label 值：</label>
        <input value={labelValue} onChange={(e) => setLabelValue(e.target.value)} required />
      </div>
      <div style={{ marginBottom: 8 }}>
        <label>Memory Limit：</label>
        <input value={memoryLimit} onChange={(e) => setMemoryLimit(e.target.value)} placeholder="256Mi" required />
      </div>
      <div style={{ marginBottom: 8 }}>
        <label>Namespace（逗號分隔）：</label>
        <input value={namespaces} onChange={(e) => setNamespaces(e.target.value)} placeholder="app-web-*" required />
      </div>
      <button type="submit">{isEditing ? "更新" : "建立"}</button>
      {onCancel && <button type="button" onClick={onCancel} style={{ marginLeft: 8 }}>取消</button>}
    </form>
  );
}
```

- [ ] **Step 3: 建立 DefaultSetting 元件**

```jsx
// frontend/src/components/DefaultSetting.jsx
import React, { useState } from "react";

export default function DefaultSetting({ current, onUpdate }) {
  const [value, setValue] = useState(current || "");
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    await onUpdate(value);
    setSaving(false);
  };

  return (
    <div style={{ marginTop: 24, padding: 16, border: "1px solid #ddd", background: "#f9f9f9" }}>
      <h3>預設 Memory Limit</h3>
      <p>當 Pod 未匹配任何規則時套用此值。</p>
      <input value={value} onChange={(e) => setValue(e.target.value)} placeholder="128Mi" />
      <button onClick={handleSave} disabled={saving} style={{ marginLeft: 8 }}>
        {saving ? "儲存中..." : "儲存"}
      </button>
    </div>
  );
}
```

- [ ] **Step 4: 更新 RulesPage 串接所有元件**

```jsx
// frontend/src/pages/RulesPage.jsx
import React, { useState, useEffect } from "react";
import {
  getMemoryPolicies, createMemoryPolicy, updateMemoryPolicy,
  deleteMemoryPolicy, getDefault, updateDefault,
} from "../api";
import RuleTable from "../components/RuleTable";
import RuleForm from "../components/RuleForm";
import DefaultSetting from "../components/DefaultSetting";

export default function RulesPage() {
  const [rules, setRules] = useState([]);
  const [defaultLimit, setDefaultLimit] = useState("");
  const [editing, setEditing] = useState(null); // null=不顯示, {}=新增, {name:...}=編輯
  const [error, setError] = useState(null);

  const load = () => {
    Promise.all([getMemoryPolicies(), getDefault()])
      .then(([r, d]) => {
        setRules(r);
        setDefaultLimit(d.memoryLimit);
      })
      .catch((e) => setError(e.message));
  };

  useEffect(() => { load(); }, []);

  const handleSubmit = async (data) => {
    try {
      if (editing && editing.name) {
        await updateMemoryPolicy(data.name, data);
      } else {
        await createMemoryPolicy(data);
      }
      setEditing(null);
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  const handleDelete = async (name) => {
    if (!window.confirm(`確定刪除規則「${name}」？`)) return;
    try {
      await deleteMemoryPolicy(name);
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  const handleUpdateDefault = async (value) => {
    try {
      await updateDefault({ memoryLimit: value });
      setDefaultLimit(value);
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <div>
      <h2>規則管理</h2>
      {error && <div style={{ color: "red", marginBottom: 16 }}>錯誤：{error}</div>}

      <button onClick={() => setEditing({})} style={{ marginBottom: 16 }}>新增規則</button>

      {editing !== null && (
        <RuleForm initial={editing} onSubmit={handleSubmit} onCancel={() => setEditing(null)} />
      )}

      <RuleTable rules={rules} onEdit={setEditing} onDelete={handleDelete} />

      <DefaultSetting current={defaultLimit} onUpdate={handleUpdateDefault} />
    </div>
  );
}
```

- [ ] **Step 5: 驗證 build**

```bash
cd frontend && npm run build
```
Expected: build 成功

- [ ] **Step 6: Commit**

```bash
git add frontend/src/components/ frontend/src/pages/RulesPage.jsx
git commit -m "feat: 規則管理頁面 — CRUD 表格 + 預設值設定"
```

---

## Task 10: 違規報告頁面

**Files:**
- Create: `frontend/src/components/ReportTable.jsx`
- Modify: `frontend/src/pages/ReportsPage.jsx`

- [ ] **Step 1: 建立 ReportTable 元件**

```jsx
// frontend/src/components/ReportTable.jsx
import React from "react";

export default function ReportTable({ reports, filter, onFilterChange }) {
  const filtered = reports.filter((r) => {
    if (filter.policy && !r.policy.includes(filter.policy)) return false;
    if (filter.namespace && !r.resource.namespace.includes(filter.namespace)) return false;
    return true;
  });

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <input
          placeholder="篩選 Policy..."
          value={filter.policy}
          onChange={(e) => onFilterChange({ ...filter, policy: e.target.value })}
          style={{ marginRight: 8 }}
        />
        <input
          placeholder="篩選 Namespace..."
          value={filter.namespace}
          onChange={(e) => onFilterChange({ ...filter, namespace: e.target.value })}
        />
      </div>
      <table border="1" cellPadding="8" style={{ borderCollapse: "collapse", width: "100%" }}>
        <thead>
          <tr>
            <th>Policy</th>
            <th>結果</th>
            <th>嚴重程度</th>
            <th>資源</th>
            <th>Namespace</th>
            <th>訊息</th>
          </tr>
        </thead>
        <tbody>
          {filtered.map((r, i) => (
            <tr key={i}>
              <td>{r.policy}</td>
              <td style={{ color: r.result === "fail" ? "red" : "orange" }}>{r.result}</td>
              <td>{r.severity}</td>
              <td>{r.resource.kind}/{r.resource.name}</td>
              <td>{r.resource.namespace}</td>
              <td>{r.message}</td>
            </tr>
          ))}
          {filtered.length === 0 && (
            <tr><td colSpan="6" style={{ textAlign: "center" }}>無違規紀錄</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
```

- [ ] **Step 2: 更新 ReportsPage**

```jsx
// frontend/src/pages/ReportsPage.jsx
import React, { useState, useEffect } from "react";
import { getReports } from "../api";
import ReportTable from "../components/ReportTable";

export default function ReportsPage() {
  const [reports, setReports] = useState([]);
  const [filter, setFilter] = useState({ policy: "", namespace: "" });
  const [error, setError] = useState(null);

  useEffect(() => {
    getReports()
      .then(setReports)
      .catch((e) => setError(e.message));
  }, []);

  if (error) return <div style={{ color: "red" }}>錯誤：{error}</div>;

  return (
    <div>
      <h2>違規報告</h2>
      <ReportTable reports={reports} filter={filter} onFilterChange={setFilter} />
    </div>
  );
}
```

- [ ] **Step 3: 驗證 build**

```bash
cd frontend && npm run build
```
Expected: build 成功

- [ ] **Step 4: Commit**

```bash
git add frontend/src/components/ReportTable.jsx frontend/src/pages/ReportsPage.jsx
git commit -m "feat: 違規報告頁面 — 表格 + 篩選功能"
```

---

## Task 11: Dockerfile

**Files:**
- Create: `Dockerfile`

- [ ] **Step 1: 建立多階段 Dockerfile**

```dockerfile
# Dockerfile

# --- 階段 1：建置前端 ---
FROM node:20-alpine AS frontend-build
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# --- 階段 2：建置後端 + 打包 ---
FROM python:3.12-slim
WORKDIR /app

COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY --from=frontend-build /app/frontend/build ./backend/static/

EXPOSE 8080
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

- [ ] **Step 2: 驗證 Dockerfile 語法**

```bash
docker build --check . 2>/dev/null || echo "Docker build check 不支援，跳過"
```

- [ ] **Step 3: Commit**

```bash
git add Dockerfile
git commit -m "feat: 多階段 Dockerfile — React build + Python runtime"
```

---

## Task 12: Kubernetes 部署 manifests

**Files:**
- Create: `deploy/namespace.yaml`
- Create: `deploy/serviceaccount.yaml`
- Create: `deploy/clusterrole.yaml`
- Create: `deploy/clusterrolebinding.yaml`
- Create: `deploy/deployment.yaml`
- Create: `deploy/service.yaml`

- [ ] **Step 1: 建立 namespace**

```yaml
# deploy/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: kyverno-mgmt
```

- [ ] **Step 2: 建立 ServiceAccount**

```yaml
# deploy/serviceaccount.yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: kyverno-mgmt
  namespace: kyverno-mgmt
```

- [ ] **Step 3: 建立 ClusterRole**

```yaml
# deploy/clusterrole.yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: kyverno-mgmt
rules:
  # Kyverno ClusterPolicy 管理
  - apiGroups: ["kyverno.io"]
    resources: ["clusterpolicies"]
    verbs: ["get", "list", "create", "update", "delete"]
  # PolicyReport 讀取
  - apiGroups: ["wgpolicyk8s.io"]
    resources: ["policyreports", "clusterpolicyreports"]
    verbs: ["get", "list"]
  # Kyverno controller 狀態
  - apiGroups: ["apps"]
    resources: ["deployments"]
    verbs: ["get", "list"]
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["get", "list"]
```

- [ ] **Step 4: 建立 ClusterRoleBinding**

```yaml
# deploy/clusterrolebinding.yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: kyverno-mgmt
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: kyverno-mgmt
subjects:
  - kind: ServiceAccount
    name: kyverno-mgmt
    namespace: kyverno-mgmt
```

- [ ] **Step 5: 建立 Deployment**

```yaml
# deploy/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: kyverno-mgmt
  namespace: kyverno-mgmt
spec:
  replicas: 1
  selector:
    matchLabels:
      app: kyverno-mgmt
  template:
    metadata:
      labels:
        app: kyverno-mgmt
    spec:
      serviceAccountName: kyverno-mgmt
      containers:
        - name: kyverno-mgmt
          image: kyverno-mgmt:latest
          ports:
            - containerPort: 8080
          readinessProbe:
            httpGet:
              path: /api/status/controller
              port: 8080
            initialDelaySeconds: 5
            periodSeconds: 10
```

- [ ] **Step 6: 建立 Service**

```yaml
# deploy/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: kyverno-mgmt
  namespace: kyverno-mgmt
spec:
  selector:
    app: kyverno-mgmt
  ports:
    - port: 80
      targetPort: 8080
```

- [ ] **Step 7: Commit**

```bash
git add deploy/
git commit -m "feat: K8s 部署 manifests — RBAC + Deployment + Service"
```

---

## Task 13: 更新 README

**Files:**
- Modify: `README.md`

- [ ] **Step 1: 撰寫 README**

```markdown
# Kyverno Policy Management

透過瀏覽器管理 Kubernetes 上的 Kyverno Memory Limit Policy。

## 功能

- 查看 Kyverno controller 運行狀態
- 瀏覽所有 Kyverno policy
- 查看違規報告（PolicyReport）
- 管理 memory limit 規則（依 label 分類）
- 設定預設 memory limit

## 技術架構

- 前端：React
- 後端：Python FastAPI
- 部署：Kubernetes in-cluster（單一 container）

## 本地開發

### 後端

```bash
cd backend
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm start
```

前端透過 proxy 設定自動轉發 `/api` 到 `http://localhost:8000`。

### 測試

```bash
cd backend
python -m pytest tests/ -v
```

## 部署

```bash
# 建置 image
docker build -t kyverno-mgmt:latest .

# 部署到 K8s
kubectl apply -f deploy/
```

## 授權

MIT
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: 更新 README — 功能說明、開發與部署指南"
```

---

## 自我審查結果

1. **Spec 覆蓋率**：
   - Controller 狀態 → Task 3 + Task 6 + Task 8
   - Policy 列表 → Task 4 + Task 6 + Task 8
   - 違規報告 → Task 5 + Task 6 + Task 10
   - Memory policy CRUD → Task 2 + Task 6 + Task 9
   - 預設值 → Task 2 + Task 6 + Task 9
   - Label 設計（`kyverno-mgmt/memory-profile`）→ Task 2
   - 驗證規則 → Task 6（PolicyRequest validator）
   - K8s 部署 → Task 11 + Task 12
   - 所有 spec 需求皆有對應 task。

2. **Placeholder 掃描**：無 TBD/TODO，所有步驟都有完整程式碼。

3. **型別一致性**：
   - `build_policy` / `build_default_policy` 的回傳結構與 `_parse_policy` 的解析邏輯一致
   - API request body 的欄位名稱（`name`, `labelValue`, `memoryLimit`, `namespaces`）在前後端一致
   - ClusterPolicy 命名慣例 `kyverno-mgmt-memory-{name}` 全文統一
