"""
Agent Router -- Agent status, health, and approval queue
"""

from fastapi import APIRouter
from backend.models.schemas import AgentStatus, ApiResponse, ApprovalQueueItem
from backend.agents.offer_agent import OfferAgent
from backend.agents.assurance_agent import AssuranceAgent
from backend.agents.strategy_agent import StrategyAgent
from backend.agents.greeter_agent import GreeterAgent
from backend.agents.order_orchestrator_agent import OrderOrchestratorAgent
from backend.agents.billing_support_agent import BillingSupportAgent
from backend.agents.guardian_agent import GuardianAgent
from backend.database import get_conn

router = APIRouter(prefix="/api/agents", tags=["Agents"])

_ALL_AGENTS = [
    OfferAgent(),
    AssuranceAgent(),
    StrategyAgent(),
    GreeterAgent(),
    OrderOrchestratorAgent(),
    BillingSupportAgent(),
    GuardianAgent(),
]

# Add eTOM mapping
_ETOM_MAP = {
    "OfferAgent": "Product Catalog / Selling",
    "AssuranceAgent": "Service Assurance / Problem Handling",
    "StrategyAgent": "Market Intelligence / Product Strategy",
    "GreeterAgent": "Customer Interface Management",
    "OrderOrchestratorAgent": "Order Handling / Fulfillment",
    "BillingSupportAgent": "Bill Inquiry Handling",
    "GuardianAgent": "Policy & Compliance",
}


@router.get("", response_model=ApiResponse)
async def list_agents():
    data = []
    for a in _ALL_AGENTS:
        d = a.status_dict()
        d["etom_mapping"] = _ETOM_MAP.get(a.name, "")
        data.append(AgentStatus(**d))
    return ApiResponse(data=data)


@router.get("/logs", response_model=ApiResponse)
async def audit_logs(limit: int = 50):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return ApiResponse(data=[dict(r) for r in rows])


@router.get("/approvals", response_model=ApiResponse)
async def pending_approvals(limit: int = 50):
    guardian = GuardianAgent()
    items = guardian.get_pending_approvals(limit)
    return ApiResponse(data=items)


@router.post("/approvals/{req_id}/approve", response_model=ApiResponse)
async def approve_request(req_id: str, actor: str = "GuardianAgent"):
    guardian = GuardianAgent()
    result = guardian.approve(req_id, actor)
    return ApiResponse(data=result)


@router.post("/approvals/{req_id}/reject", response_model=ApiResponse)
async def reject_request(req_id: str, actor: str = "GuardianAgent", reason: str = ""):
    guardian = GuardianAgent()
    result = guardian.reject(req_id, actor, reason)
    return ApiResponse(data=result)
