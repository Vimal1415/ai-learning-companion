from fastapi import APIRouter
from backend.services.report_service import generate_user_report

router = APIRouter()

@router.get("/weakness/{user_id}")
def weakness_report(user_id: str):
    return generate_user_report(user_id)

