"""
Anomaly Router -- Detection results & approval gates
"""

from fastapi import APIRouter
from typing import List
from backend.models.schemas import AnomalyOut, AnomalyApproval, ApiResponse
from backend.database import fetch_all, fetch_one, update
from backend.agents.guardian_agent import GuardianAgent

router = APIRouter(prefix="/api/anomalies", tags=["Anomalies"])

guardian = GuardianAgent()


@router.get("", response_model=ApiResponse)
async def list_anomalies():
    rows = fetch_all("anomalies")
    return ApiResponse(data=[AnomalyOut(**r) for r in rows])


@router.get("/{anomaly_id}", response_model=ApiResponse)
async def get_anomaly(anomaly_id: str):
    row = fetch_one("anomalies", anomaly_id)
    if not row:
        return ApiResponse(success=False, message="Anomaly not found")
    return ApiResponse(data=AnomalyOut(**row))


@router.post("/{anomaly_id}/approve", response_model=ApiResponse)
async def approve_fix(anomaly_id: str, req: AnomalyApproval):
    if req.approve:
        result = guardian.approve_anomaly_fix(anomaly_id, req.actor)
    else:
        result = guardian.reject_anomaly_fix(anomaly_id, req.actor, req.reason or "")
    return ApiResponse(data=result)
