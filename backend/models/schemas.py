"""
Pydantic schemas for Agentic BSS API
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


# ---------------------------------------------------------------------------
# Common
# ---------------------------------------------------------------------------
class ApiResponse(BaseModel):
    success: bool = True
    message: str = ""
    data: Optional[Any] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# ---------------------------------------------------------------------------
# Chat / Conversation
# ---------------------------------------------------------------------------
class ChatMessage(BaseModel):
    role: str = "user"          # user | agent | system
    content: str
    agent_name: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    thinking_steps: List[Dict[str, str]] = []
    agent_name: str = ""
    session_id: str = ""
    workspace_data: Optional[Dict[str, Any]] = None


# ---------------------------------------------------------------------------
# Offer
# ---------------------------------------------------------------------------
class OfferCreate(BaseModel):
    name: str
    price: float = Field(gt=0)
    data_gb: int = Field(gt=0)
    contract_months: int = Field(ge=0)
    segment: str = "Premium"


class OfferOut(BaseModel):
    id: str
    name: str
    price: float
    data_gb: int
    contract_months: int
    segment: str
    status: str
    arpu_projected: Optional[float] = None
    satisfaction_projected: Optional[float] = None
    churn_risk_projected: Optional[float] = None
    validation_status: Optional[str] = None
    created_at: str


# ---------------------------------------------------------------------------
# Anomaly
# ---------------------------------------------------------------------------
class AnomalyOut(BaseModel):
    id: str
    severity: str
    type: str
    root_cause: str
    affected_users: int
    financial_impact: float
    status: str
    fix_script: Optional[str] = None
    approved_by: Optional[str] = None
    cycle: str
    created_at: str


class AnomalyApproval(BaseModel):
    approve: bool
    actor: str = "GuardianAgent"
    reason: Optional[str] = None


# ---------------------------------------------------------------------------
# Strategy
# ---------------------------------------------------------------------------
class StrategyOption(BaseModel):
    title: str
    description: str
    projected_revenue_impact: float
    recommended: bool = False


class StrategyOut(BaseModel):
    id: str
    competitor_name: str
    competitor_price: float
    competitor_data_gb: int
    recommended_strategy: str
    projected_revenue_impact: float
    strategies: List[StrategyOption]
    created_at: str


# ---------------------------------------------------------------------------
# Workflow / BPM
# ---------------------------------------------------------------------------
class WorkflowStart(BaseModel):
    workflow_name: str
    context: Optional[Dict[str, Any]] = {}


class WorkflowAction(BaseModel):
    action: str
    actor: str = "system"


class WorkflowApproval(BaseModel):
    approve: bool
    actor: str = "GuardianAgent"
    reason: Optional[str] = None


class WorkflowOut(BaseModel):
    id: str
    name: str
    current_state: str
    status: str
    available_actions: List[str]
    context: Dict[str, Any]
    history: List[Dict[str, Any]]


# ---------------------------------------------------------------------------
# Agent Status
# ---------------------------------------------------------------------------
class AgentStatus(BaseModel):
    agent_id: str
    name: str
    role: str
    status: str          # ready | busy | offline
    last_activity: Optional[str] = None
    capabilities: List[str] = []
