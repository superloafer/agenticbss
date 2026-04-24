"""
Pydantic schemas for Agentic BSS v0.3 -- Multi-View / eTOM-Aligned
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


# ---------------------------------------------------------------------------
# RBAC & Users
# ---------------------------------------------------------------------------
class UserRole(str, Enum):
    CARE_AGENT = "care_agent"
    AI_ENGINEER = "ai_engineer"
    OPS_MANAGER = "ops_manager"
    PRODUCT_MANAGER = "product_manager"
    COMPLIANCE_OFFICER = "compliance_officer"
    SYSTEM_ADMIN = "system_admin"


class UserOut(BaseModel):
    id: str
    username: str
    role: UserRole
    display_name: str
    views: List[str] = []
    last_login: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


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
    role: str = "user"
    content: str
    agent_name: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    customer_id: Optional[str] = None
    case_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    thinking_steps: List[Dict[str, str]] = []
    agent_name: str = ""
    session_id: str = ""
    case_id: Optional[str] = None
    workspace_data: Optional[Dict[str, Any]] = None


# ---------------------------------------------------------------------------
# Customer 360
# ---------------------------------------------------------------------------
class CustomerOut(BaseModel):
    id: str
    name: str
    segment: str
    lifetime_value: float
    churn_risk: float
    satisfaction: float
    active_services: int
    open_cases: int
    last_interaction: Optional[str] = None
    created_at: str


# ---------------------------------------------------------------------------
# Case Management (Care Console)
# ---------------------------------------------------------------------------
class CasePriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class CaseStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PENDING_APPROVAL = "pending_approval"
    RESOLVED = "resolved"
    CLOSED = "closed"
    ESCALATED = "escalated"


class CaseType(str, Enum):
    BILLING_INQUIRY = "billing_inquiry"
    TECHNICAL_ISSUE = "technical_issue"
    SALES_INQUIRY = "sales_inquiry"
    SERVICE_REQUEST = "service_request"
    COMPLAINT = "complaint"


class CaseCreate(BaseModel):
    customer_id: str
    case_type: CaseType
    priority: CasePriority = CasePriority.MEDIUM
    subject: str
    description: str


class CaseOut(BaseModel):
    id: str
    customer_id: str
    case_type: str
    priority: str
    status: str
    subject: str
    description: str
    sla_deadline: Optional[str] = None
    assigned_agent: Optional[str] = None
    ai_suggestions: Optional[List[Dict[str, Any]]] = None
    created_at: str
    resolved_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Offer / Product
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
# Order (E2E: Order-to-Payment)
# ---------------------------------------------------------------------------
class OrderStatus(str, Enum):
    RECEIVED = "received"
    VALIDATING = "validating"
    FEASIBILITY_CHECK = "feasibility_check"
    CREDIT_CHECK = "credit_check"
    PENDING_APPROVAL = "pending_approval"
    PROVISIONING = "provisioning"
    ACTIVATED = "activated"
    BILLED = "billed"
    COMPLETED = "completed"
    REJECTED = "rejected"


class OrderOut(BaseModel):
    id: str
    customer_id: str
    offer_id: str
    status: str
    feasibility_status: Optional[str] = None
    credit_status: Optional[str] = None
    provisioning_status: Optional[str] = None
    billing_status: Optional[str] = None
    created_at: str
    updated_at: str


# ---------------------------------------------------------------------------
# Incident / Anomaly (E2E: Problem-to-Solution)
# ---------------------------------------------------------------------------
class IncidentSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentOut(BaseModel):
    id: str
    severity: str
    incident_type: str
    root_cause: str
    affected_service: Optional[str] = None
    affected_customers: int
    status: str
    fix_script: Optional[str] = None
    approved_by: Optional[str] = None
    assigned_agent: Optional[str] = None
    sla_breach_risk: Optional[float] = None
    created_at: str
    resolved_at: Optional[str] = None


class IncidentApproval(BaseModel):
    approve: bool
    actor: str = "GuardianAgent"
    reason: Optional[str] = None


# ---------------------------------------------------------------------------
# Usage Event (E2E: Usage-to-Payment)
# ---------------------------------------------------------------------------
class UsageEventOut(BaseModel):
    id: str
    customer_id: str
    service_id: str
    usage_mb: int
    rated_amount: float
    event_time: str
    rated_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Strategy / Competitive Intel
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
    etom_mapping: str = ""
    status: str
    last_activity: Optional[str] = None
    capabilities: List[str] = []
    health_score: Optional[float] = None


# ---------------------------------------------------------------------------
# Guardian / Policy
# ---------------------------------------------------------------------------
class PolicyRule(BaseModel):
    rule_id: str
    agent_id: str
    action_type: str
    tier: int = 1
    auto_approve: bool = False
    requires_dual_approval: bool = False
    max_amount: Optional[float] = None
    description: str = ""


class ApprovalQueueItem(BaseModel):
    id: str
    request_type: str
    agent_name: str
    target_id: str
    risk_score: float
    tier: int
    details: Dict[str, Any]
    requested_at: str
    status: str = "pending"
