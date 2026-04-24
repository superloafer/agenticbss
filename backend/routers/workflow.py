"""
Workflow Router -- BPM engine control surface
"""

from fastapi import APIRouter
from backend.models.schemas import WorkflowStart, WorkflowAction, WorkflowApproval, WorkflowOut, ApiResponse
from backend.bpm_engine import engine
from backend.database import update, get_conn

router = APIRouter(prefix="/api/workflows", tags=["Workflows"])


@router.get("", response_model=ApiResponse)
async def list_workflows():
    return ApiResponse(data=engine.list_instances())


@router.post("/start", response_model=ApiResponse)
async def start_workflow(req: WorkflowStart):
    try:
        inst = engine.start(req.workflow_name, req.context or {})
        return ApiResponse(data=WorkflowOut(**inst.to_dict()))
    except ValueError as e:
        return ApiResponse(success=False, message=str(e))


@router.post("/{wf_id}/action", response_model=ApiResponse)
async def workflow_action(wf_id: str, req: WorkflowAction):
    inst = engine.get(wf_id)
    if not inst:
        return ApiResponse(success=False, message="Workflow not found")
    result = inst.transition(req.action, req.actor)
    if result["ok"]:
        update("workflows", wf_id, {
            "current_state": inst.current_state,
            "status": inst.status.value,
            "context_json": str(inst.context),
            "completed_at": __import__("datetime").datetime.utcnow().isoformat() if inst.status.value == "completed" else None,
        })
    return ApiResponse(data=result)


@router.post("/{wf_id}/approve", response_model=ApiResponse)
async def workflow_approve(wf_id: str, req: WorkflowApproval):
    inst = engine.get(wf_id)
    if not inst:
        return ApiResponse(success=False, message="Workflow not found")
    if req.approve:
        result = inst.approve(req.actor)
    else:
        result = inst.reject(req.actor, req.reason or "")
    if result["ok"]:
        update("workflows", wf_id, {
            "current_state": inst.current_state,
            "status": inst.status.value,
        })
    return ApiResponse(data=result)


@router.get("/{wf_id}/history", response_model=ApiResponse)
async def workflow_history(wf_id: str):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM workflow_history WHERE workflow_id = ? ORDER BY timestamp",
        (wf_id,)
    ).fetchall()
    conn.close()
    return ApiResponse(data=[dict(r) for r in rows])
