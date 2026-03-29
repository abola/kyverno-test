from fastapi import APIRouter
from backend.services.reports import list_reports

router = APIRouter(prefix="/api", tags=["reports"])

@router.get("/reports")
def get_reports():
    return list_reports()
