from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os
from backend.routers import status, policies, reports

app = FastAPI(title="Kyverno Policy Management")
app.include_router(status.router)
app.include_router(policies.router)
app.include_router(reports.router)

static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
