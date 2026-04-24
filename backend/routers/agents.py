"""
Agent Router -- Agent status & health
"""

from fastapi import APIRouter
from backend.models.schemas import AgentStatus, ApiResponse
from backend.agents.offer_agent import OfferAgent
from backend.agents.assurance_agent import AssuranceAgent
from backend.agents.strategy_agent import StrategyAgent
from backend.agents.guardian_agent import GuardianAgent
from backend.database import get_conn

router = APIRouter(prefix="/api/agents", tags=["Agents"])

_ALL_AGENTS = [
    OfferAgent(),
    AssuranceAgent(),
    StrategyAgent(),
    GuardianAgent(),
]


@router.get("", response_model=ApiResponse)
async def list_agents():
    return ApiResponse(data=[AgentStatus(**a.status_dict()) for a in _ALL_AGENTS])


@router.get("/logs", response_model=ApiResponse)
async def audit_logs(limit: int = 50):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return ApiResponse(data=[dict(r) for r in rows])
