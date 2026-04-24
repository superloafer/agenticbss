"""
Case Router -- Case management for Care Console
"""

from fastapi import APIRouter
from backend.models.schemas import CaseCreate, CaseOut, ApiResponse
from backend.database import fetch_all, fetch_one, insert, update

router = APIRouter(prefix="/api/cases", tags=["Cases"])


@router.get("", response_model=ApiResponse)
async def list_cases():
    rows = fetch_all("cases")
    return ApiResponse(data=[CaseOut(**r) for r in rows])


@router.get("/{case_id}", response_model=ApiResponse)
async def get_case(case_id: str):
    row = fetch_one("cases", case_id)
    if not row:
        return ApiResponse(success=False, message="Case not found")
    return ApiResponse(data=CaseOut(**row))


@router.post("", response_model=ApiResponse)
async def create_case(payload: CaseCreate):
    case_id = insert("cases", {
        "customer_id": payload.customer_id,
        "case_type": payload.case_type.value,
        "priority": payload.priority.value,
        "subject": payload.subject,
        "description": payload.description,
        "status": "open",
    })
    return ApiResponse(data={"case_id": case_id})


@router.post("/{case_id}/resolve", response_model=ApiResponse)
async def resolve_case(case_id: str):
    update("cases", case_id, {"status": "resolved", "resolved_at": __import__("datetime").datetime.utcnow().isoformat()})
    return ApiResponse(message=f"Case {case_id} resolved.")
