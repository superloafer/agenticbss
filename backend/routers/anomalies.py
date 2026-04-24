"""
Anomaly Router -- Detection results & approval gates
"""

from fastapi import APIRouter
from typing import List
from backend.models.schemas import IncidentOut, IncidentApproval, ApiResponse
from backend.database import fetch_all, fetch_one, update
from backend.agents.guardian_agent import GuardianAgent

router = APIRouter(prefix="/api/anomalies", tags=["Anomalies"])

guardian = GuardianAgent()


@router.get("", response_model=ApiResponse)
async def list_anomalies():
    rows = fetch_all("incidents")
    return ApiResponse(data=[IncidentOut(**r) for r in rows])


@router.get("/{anomaly_id}", response_model=ApiResponse)
async def get_anomaly(anomaly_id: str):
    row = fetch_one("incidents", anomaly_id)
    if not row:
        return ApiResponse(success=False, message="Anomaly not found")
    return ApiResponse(data=IncidentOut(**row))


@router.post("/{anomaly_id}/approve", response_model=ApiResponse)
async def approve_fix(anomaly_id: str, req: IncidentApproval):
    if req.approve:
        update("incidents", anomaly_id, {"status": "resolved", "approved_by": req.actor, "resolved_at": __import__("datetime").datetime.utcnow().isoformat()})
        result = {"ok": True, "message": f"Anomaly {anomaly_id} fix approved and executed."}
    else:
        update("incidents", anomaly_id, {"status": "escalated", "approved_by": req.actor})
        result = {"ok": True, "message": f"Anomaly {anomaly_id} escalated to human operator."}
    return ApiResponse(data=result)
