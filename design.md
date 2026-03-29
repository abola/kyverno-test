# Kyverno Policy Management — 設計規格

## 概述

一個部署在 Kubernetes 上的 Web 應用程式，用於透過瀏覽器管理 Kyverno 的 **Memory Limit Policy**。使用者可以查看 Kyverno 狀態、依 label 分類建立/編輯/刪除 memory limit 規則，無需接觸 YAML。

## 技術架構

- **前端**：React
- **後端**：Python FastAPI
- **部署方式**：Kubernetes in-cluster，單一 Container
- **K8s 溝通方式**：in-cluster ServiceAccount
- **狀態管理**：無資料庫，ClusterPolicy 為 source of truth
- **認證**：單一管理者，無需登入機制

```
┌─────────────────────────────────────────────────┐
│                Kubernetes Cluster                │
│                                                  │
│  ┌──────────┐  HTTP  ┌───────────────────────┐  │
│  │  React   │◄──────►│  FastAPI Server        │  │
│  │ (靜態檔) │        │                        │  │
│  └──────────┘        │  /api/status/*         │  │
│       ▲              │  /api/policies/*        │  │
│       │              │  /api/reports/*         │  │
│   同一 Pod           └───────────┬────────────┘  │
│   同一 Container                 │ K8s API       │
│                                  ▼               │
│                        ┌──────────────────┐      │
│                        │  Kubernetes API  │      │
│                        │  Server          │      │
│                        └────────┬─────────┘      │
│                                 │                │
│                        ┌────────┴─────────┐      │
│                        │  Kyverno         │      │
│                        │  Controller      │      │
│                        └──────────────────┘      │
└─────────────────────────────────────────────────┘
```

## 使用者

- 平台管理員
- 開發者

兩者共用同一介面，無角色區分。

---

## 功能模組 1：Kyverno 狀態總覽

### API 端點

| 端點 | 方法 | 說明 |
|------|------|------|
| `/api/status/controller` | GET | Kyverno controller 運行狀態 |
| `/api/status/policies` | GET | 叢集中所有 Kyverno policy 列表 |
| `/api/reports` | GET | 違規報告列表 |

### Controller 狀態

回傳 Kyverno namespace 下各 Deployment 的：
- 名稱、ready replica / desired replica、Pod 狀態
- 整體健康判定（全部 ready = healthy）

### Policy 列表

回傳所有 ClusterPolicy + Policy（不限本系統管理的）：
- 名稱、類型（Cluster/Namespaced）、validationFailureAction（Enforce/Audit）
- 是否由本系統管理（依 `managed-by: kyverno-mgmt` label 判斷）

### 違規報告

讀取 PolicyReport / ClusterPolicyReport 中 status 為 `fail` 或 `warn` 的結果：
- policy 名稱、違規資源（namespace/name/kind）、訊息、嚴重程度、時間

### 前端呈現

- Dashboard 首頁，上方顯示 controller 健康狀態（綠/紅燈）
- 中間 policy 列表表格，可分辨本系統管理 vs 其他 policy
- 下方違規報告表格，支援依 policy 或 namespace 篩選

---

## 功能模組 2：Memory Limit Policy 管理

### API 端點

| 端點 | 方法 | 說明 |
|------|------|------|
| `/api/policies/memory` | GET | 取得所有 memory limit 規則（含預設值） |
| `/api/policies/memory` | POST | 新增一條規則 |
| `/api/policies/memory/{name}` | PUT | 修改規則 |
| `/api/policies/memory/{name}` | DELETE | 刪除規則 |
| `/api/policies/memory/default` | GET | 取得預設值設定 |
| `/api/policies/memory/default` | PUT | 修改預設值 |

### 規則資料結構

新增/修改規則的 request body：

```json
{
  "name": "frontend",
  "labelValue": "frontend",
  "memoryLimit": "256Mi",
  "namespaces": ["app-web-*"]
}
```

- `name`：規則辨識名稱，用於產生 ClusterPolicy 名稱（`kyverno-mgmt-memory-{name}`）
- `labelValue`：對應 `kyverno-mgmt/memory-profile: {labelValue}`
- `memoryLimit`：memory limit 值
- `namespaces`：namespace wildcard 陣列，允許多個

預設值的 request body：

```json
{
  "memoryLimit": "128Mi"
}
```

### 驗證規則

- `name`：不可重複、僅允許小寫英數與 `-`
- `labelValue`：不可與其他規則重複
- `memoryLimit`：必須符合 K8s 資源格式（`\d+(Mi|Gi)`）
- `namespaces`：至少一個

### Label 設計

使用自訂 label 避免與常見 label 衝突：

```
kyverno-mgmt/memory-profile: <值>
```

使用者在部署 Pod 時需加上此 label 以匹配對應規則。

### 預設值規則

- 當 Pod 沒有匹配到任何 `kyverno-mgmt/memory-profile` label 規則時，套用可調整的預設 memory limit
- 實作方式：獨立 ClusterPolicy，match 所有 Pod 但 exclude 已有 `kyverno-mgmt/memory-profile` label 的 Pod
- 預設值可在 UI 上調整

### Namespace 範圍

- 每條規則可各自設定 namespace 範圍，使用 wildcard 匹配（Kyverno 原生支援）
- 例如：`frontend` 規則只套用在 `app-web-*`，`database` 規則只套用在 `app-data-*`

### 刪除行為

- 刪除規則後，原本匹配該規則的 Pod 會自動 fallback 到預設值規則

### 後端處理流程

1. 接收 request → 驗證參數格式
2. 組裝 ClusterPolicy 結構（Python dict）
3. 透過 K8s API 建立/更新/刪除 ClusterPolicy
4. 回傳操作結果

### 前端呈現

- 規則管理頁面，表格列出所有規則
- 每列顯示：名稱、label 值、memory limit、namespace 範圍、操作按鈕（編輯/刪除）
- 表格上方有「新增規則」按鈕，開啟表單
- 頁面頂端或底端獨立區塊顯示預設值，可直接編輯

---

## ClusterPolicy 產生規則

### 命名與標記慣例

- 規則 policy 名稱：`kyverno-mgmt-memory-{name}`
- 預設值 policy 名稱：`kyverno-mgmt-memory-default`
- 所有由本系統管理的 policy 加上 label：
  ```
  managed-by: kyverno-mgmt
  kyverno-mgmt/type: memory
  ```

### 策略類型

使用 **mutate** 策略：Pod 部署時自動注入/覆蓋 memory limit。

### 規則 ClusterPolicy 範例

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: kyverno-mgmt-memory-frontend
  labels:
    managed-by: kyverno-mgmt
    kyverno-mgmt/type: memory
spec:
  validationFailureAction: Enforce
  rules:
    - name: memory-limit
      match:
        resources:
          kinds:
            - Pod
          namespaces:
            - "app-web-*"
          selector:
            matchLabels:
              kyverno-mgmt/memory-profile: frontend
      mutate:
        patchStrategicMerge:
          spec:
            containers:
              - (name): "*"
                resources:
                  limits:
                    memory: "256Mi"
```

### 預設值 ClusterPolicy 範例

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: kyverno-mgmt-memory-default
  labels:
    managed-by: kyverno-mgmt
    kyverno-mgmt/type: memory
spec:
  validationFailureAction: Enforce
  rules:
    - name: memory-limit-default
      match:
        resources:
          kinds:
            - Pod
      exclude:
        resources:
          selector:
            matchExpressions:
              - key: kyverno-mgmt/memory-profile
                operator: Exists
      mutate:
        patchStrategicMerge:
          spec:
            containers:
              - (name): "*"
                resources:
                  limits:
                    memory: "128Mi"
```

---

## ServiceAccount RBAC 權限

| 資源 | 動作 | 用途 |
|------|------|------|
| `clusterpolicies.kyverno.io` | get, list, create, update, delete | 管理 memory policy |
| `policyreports.wgpolicyk8s.io` | get, list | 讀取違規報告 |
| `clusterpolicyreports.wgpolicyk8s.io` | get, list | 讀取叢集級違規報告 |
| `deployments.apps`（kyverno namespace） | get, list | 確認 controller 狀態 |
| `pods`（kyverno namespace） | get, list | 確認 controller Pod 狀態 |

使用 ClusterRole + ClusterRoleBinding 綁定到應用程式的 ServiceAccount。

---

## 部署架構

### K8s 資源

| 資源 | 名稱 | 說明 |
|------|------|------|
| Namespace | `kyverno-mgmt` | 應用程式專屬 namespace |
| Deployment | `kyverno-mgmt` | 單一 replica，跑 FastAPI + React |
| Service | `kyverno-mgmt` | ClusterIP，port 80 → container 8080 |
| ServiceAccount | `kyverno-mgmt` | 綁定 RBAC 權限 |
| ClusterRole | `kyverno-mgmt` | 上述定義的權限 |
| ClusterRoleBinding | `kyverno-mgmt` | 綁定 SA 與 ClusterRole |

- 對外存取方式由使用者自行決定（Ingress / port-forward / LoadBalancer），不在本系統範圍內
- Container image 用多階段建置：第一階段 build React，第二階段打包 Python + 靜態檔

---

## 前端頁面結構

```
┌─────────────────────────────────┐
│  側邊欄導覽                       │
│  ┌───────────┐  ┌─────────────┐ │
│  │ 狀態總覽   │  │   主內容區    │ │
│  │ 規則管理   │  │             │ │
│  │ 違規報告   │  │             │ │
│  └───────────┘  └─────────────┘ │
└─────────────────────────────────┘
```

| 頁面 | 路由 | 說明 |
|------|------|------|
| 狀態總覽 | `/` | Controller 健康狀態 + Policy 列表 |
| 規則管理 | `/rules` | Memory limit 規則 CRUD + 預設值設定 |
| 違規報告 | `/reports` | 違規紀錄表格，支援篩選 |

---

## 不包含的範圍

- 使用者認證與權限管理
- 操作歷史紀錄
- Memory 以外的資源限制（由各自獨立的 policy 管理）
- YAML 編輯介面
- 對外存取方式（Ingress 等）
