"""
Chat Router -- Natural language gateway to Agentic BSS v0.4
Routes to Totogi-inspired specialist agents based on intent classification.
"""

from fastapi import APIRouter
from backend.models.schemas import ChatRequest, ChatResponse, ApiResponse
from backend.agents.greeter_agent import GreeterAgent
from backend.agents.plan_design_agent import PlanDesignAgent
from backend.agents.quote_repair_agent import QuoteRepairAgent
from backend.agents.migration_agent import MigrationAgent
from backend.agents.cpq_agent import EnterpriseCPQAgent
from backend.agents.churn_prevention_agent import ChurnPreventionAgent
from backend.agents.billing_support_agent import BillingSupportAgent
from backend.agents.order_orchestrator_agent import OrderOrchestratorAgent
from backend.agents.trouble_resolution_agent import TroubleResolutionAgent
from backend.database import insert

router = APIRouter(prefix="/api/chat", tags=["Chat"])

AGENTS = {
    "greeter": GreeterAgent(),
    "plan_design": PlanDesignAgent(),
    "quote_repair": QuoteRepairAgent(),
    "migration": MigrationAgent(),
    "cpq": EnterpriseCPQAgent(),
    "churn": ChurnPreventionAgent(),
    "billing": BillingSupportAgent(),
    "order": OrderOrchestratorAgent(),
    "trouble": TroubleResolutionAgent(),
}


def _classify_intent(query: str) -> str:
    q = query.lower()
    # Plan Design
    if any(k in q for k in ["design plan", "create plan", "new plan", "plan sidekick", "product design", "marketing collateral", "margin calculation", "compliance check"]):
        return "plan_design"
    # Quote Repair
    if any(k in q for k in ["quote repair", "broken quote", "pricing mismatch", "revenue restoration", "fix quote", "quote backlog"]):
        return "quote_repair"
    # Migration
    if any(k in q for k in ["migrate", "migration", "legacy", "etl", "adapter", "modernize", "billing migration", "interface mapping"]):
        return "migration"
    # CPQ
    if any(k in q for k in ["enterprise quote", "cpq", "b2b sales", "500 lines", "business quote", "corporate plan", "site", "sla"]):
        return "cpq"
    # Churn
    if any(k in q for k in ["churn", "retention", "cvm", "campaign", "at risk", "customer value", "segmentation", "personalized offer"]):
        return "churn"
    # Billing
    if any(k in q for k in ["bill", "charge", "payment", "invoice", "refund", "credit", "overcharge", "duplicate"]):
        return "billing"
    # Order
    if any(k in q for k in ["order", "activate", "provision", "fulfillment"]):
        return "order"
    # Trouble
    if any(k in q for k in ["error", "anomaly", "complaint", "issue", "trouble", "outage", "degradation", "technical"]):
        return "trouble"
    return "greeter"


@router.post("/send", response_model=ApiResponse)
async def chat_send(req: ChatRequest):
    intent = _classify_intent(req.message)
    agent = AGENTS[intent]
    result = agent.run(req.message, req.session_id or "")

    # Persist conversation
    now = __import__("datetime").datetime.utcnow().isoformat()
    insert("conversations", {
        "session_id": result["session_id"],
        "role": "user",
        "content": req.message,
        "created_at": now,
    })
    insert("conversations", {
        "session_id": result["session_id"],
        "role": "agent",
        "content": result.get("reply", ""),
        "agent_name": result.get("agent_name", ""),
        "metadata": str(result.get("workspace_data", {})),
        "created_at": now,
    })

    return ApiResponse(
        data=ChatResponse(
            reply=result.get("reply", ""),
            thinking_steps=result.get("thinking_steps", []),
            agent_name=result.get("agent_name", ""),
            session_id=result.get("session_id", ""),
            case_id=result.get("workspace_data", {}).get("case_id"),
            workspace_data=result.get("workspace_data"),
        )
    )
