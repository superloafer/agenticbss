"""
Agent Router -- Agent status, health, approval queue, ontology twin
"""

from fastapi import APIRouter
from backend.models.schemas import AgentStatus, ApiResponse
from backend.agents.greeter_agent import GreeterAgent
from backend.agents.plan_design_agent import PlanDesignAgent
from backend.agents.quote_repair_agent import QuoteRepairAgent
from backend.agents.migration_agent import MigrationAgent
from backend.agents.cpq_agent import EnterpriseCPQAgent
from backend.agents.churn_prevention_agent import ChurnPreventionAgent
from backend.agents.billing_support_agent import BillingSupportAgent
from backend.agents.order_orchestrator_agent import OrderOrchestratorAgent
from backend.agents.trouble_resolution_agent import TroubleResolutionAgent
from backend.agents.guardian_agent import GuardianAgent
from backend.ontology.model import registry
from backend.database import get_conn

router = APIRouter(prefix="/api/agents", tags=["Agents"])

_ALL_AGENTS = [
    GreeterAgent(),
    PlanDesignAgent(),
    QuoteRepairAgent(),
    MigrationAgent(),
    EnterpriseCPQAgent(),
    ChurnPreventionAgent(),
    BillingSupportAgent(),
    OrderOrchestratorAgent(),
    TroubleResolutionAgent(),
    GuardianAgent(),
]

_ETOM_MAP = {
    "GreeterAgent": "Customer Interface Management",
    "PlanDesignAgent": "Product Catalog / Plan Lifecycle",
    "QuoteRepairAgent": "Revenue Management / CPQ",
    "MigrationAgent": "Infrastructure / BSS Modernization",
    "EnterpriseCPQAgent": "Enterprise Sales / CPQ",
    "ChurnPreventionAgent": "Customer Value Management / Retention",
    "BillingSupportAgent": "Bill Inquiry Handling",
    "OrderOrchestratorAgent": "Order Handling / Fulfillment",
    "TroubleResolutionAgent": "Service Assurance / Problem Handling",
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


@router.get("/ontology", response_model=ApiResponse)
async def ontology_summary():
    summary = registry.generate_digital_twin_summary()
    return ApiResponse(data=summary)
