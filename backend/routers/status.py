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
