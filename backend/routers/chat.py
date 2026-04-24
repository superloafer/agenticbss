"""
Chat Router -- Natural language gateway to Agentic BSS v0.3
Routes to eTOM-aligned specialist agents based on intent classification.
"""

from fastapi import APIRouter
from backend.models.schemas import ChatRequest, ChatResponse, ApiResponse
from backend.agents.offer_agent import OfferAgent
from backend.agents.assurance_agent import AssuranceAgent
from backend.agents.strategy_agent import StrategyAgent
from backend.agents.greeter_agent import GreeterAgent
from backend.agents.order_orchestrator_agent import OrderOrchestratorAgent
from backend.agents.billing_support_agent import BillingSupportAgent
from backend.database import insert

router = APIRouter(prefix="/api/chat", tags=["Chat"])

AGENTS = {
    "offer": OfferAgent(),
    "assurance": AssuranceAgent(),
    "strategy": StrategyAgent(),
    "greeter": GreeterAgent(),
    "order": OrderOrchestratorAgent(),
    "billing": BillingSupportAgent(),
}


def _classify_intent(query: str) -> str:
    q = query.lower()
    if any(k in q for k in ["order", "activate", "provision", "fulfillment"]):
        return "order"
    if any(k in q for k in ["bill", "charge", "payment", "invoice", "refund", "credit", "overcharge", "duplicate"]):
        return "billing"
    if any(k in q for k in ["plan", "offer", "package", "create", "price", "data", "contract"]):
        return "offer"
    if any(k in q for k in ["error", "anomaly", "complaint", "issue", "trouble", "outage", "degradation"]):
        return "assurance"
    if any(k in q for k in ["competitor", "compete", "response", "market", "strategy"]):
        return "strategy"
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
