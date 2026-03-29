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

# /memory/default must be registered BEFORE /memory/{name} to avoid
# FastAPI matching "default" as the {name} path parameter.
@router.get("/memory/default")
def get_default_policy():
    return get_default()

@router.put("/memory/default")
def put_default_policy(req: DefaultRequest):
    return update_default(req.memoryLimit)

@router.put("/memory/{name}")
def put_policy(name: str, req: PolicyRequest):
    return update_policy(name, req.labelValue, req.memoryLimit, req.namespaces)

@router.delete("/memory/{name}", status_code=204)
def remove_policy(name: str):
    delete_policy(name)
