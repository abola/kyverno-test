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
