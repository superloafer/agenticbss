"""
Chat Router -- Natural language gateway to Agentic BSS
"""

from fastapi import APIRouter
from backend.models.schemas import ChatRequest, ChatResponse, ApiResponse
from backend.agents.offer_agent import OfferAgent
from backend.agents.assurance_agent import AssuranceAgent
from backend.agents.strategy_agent import StrategyAgent
from backend.database import insert

router = APIRouter(prefix="/api/chat", tags=["Chat"])

# Agent registry
AGENTS = {
    "offer": OfferAgent(),
    "assurance": AssuranceAgent(),
    "strategy": StrategyAgent(),
}


def _classify_intent(query: str) -> str:
    q = query.lower()
    if any(k in q for k in ["plan", "offer", "package", "create", "price", "data", "contract"]):
        return "offer"
    if any(k in q for k in ["error", "anomaly", "complaint", "issue", "trouble", "billing", "charge"]):
        return "assurance"
    if any(k in q for k in ["competitor", "compete", "response", "launched", "market", "strategy"]):
        return "strategy"
    return "offer"


@router.post("/send", response_model=ApiResponse)
async def chat_send(req: ChatRequest):
    intent = _classify_intent(req.message)
    agent = AGENTS[intent]
    result = agent.run(req.message, req.session_id or "")

    # Persist conversation
    insert("conversations", {
        "session_id": result["session_id"],
        "role": "user",
        "content": req.message,
        "created_at": __import__("datetime").datetime.utcnow().isoformat(),
    })
    insert("conversations", {
        "session_id": result["session_id"],
        "role": "agent",
        "content": result.get("reply", ""),
        "agent_name": result.get("agent_name", ""),
        "metadata": str(result.get("workspace_data", {})),
        "created_at": __import__("datetime").datetime.utcnow().isoformat(),
    })

    return ApiResponse(
        data=ChatResponse(
            reply=result.get("reply", ""),
            thinking_steps=result.get("thinking_steps", []),
            agent_name=result.get("agent_name", ""),
            session_id=result.get("session_id", ""),
            workspace_data=result.get("workspace_data"),
        )
    )
