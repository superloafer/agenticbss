"""
GreeterAgent -- eTOM Customer Interface Management
Intent classification and routing for Request-to-Answer (R2A) flow.
"""

import random
from typing import Dict, Any
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import insert, log_audit


class GreeterAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-GRE", "GreeterAgent", "Customer Interface Management")
        self.capabilities = [
            "Intent classification & routing",
            "Customer self-service triage",
            "Channel orchestration",
            "Case creation & assignment",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        q = ctx.query.lower()
        ctx.think("understand", "UNDERSTAND", f"Customer inquiry: {ctx.query}")

        # Intent classification
        intent = self._classify_intent(q)
        ctx.think("plan", "PLAN", f"Intent classified as: {intent}. Routing to specialist.")

        # Create case
        case_id = insert("cases", {
            "customer_id": ctx.memory.get("customer_id", "CUST002"),
            "case_type": intent,
            "priority": self._priority(intent, q),
            "subject": ctx.query[:80],
            "description": ctx.query,
            "sla_deadline": __import__("datetime").datetime.utcnow().isoformat(),
            "assigned_agent": self._route_agent(intent),
        })
        log_audit(self.name, "CASE_CREATED", f"Case {case_id} | Intent: {intent}")
        ctx.think("execute", "EXECUTE", f"Case {case_id} created and assigned to {self._route_agent(intent)}")

        # Route to specialist (simulated)
        specialist_reply = self._specialist_preview(intent, q)

        return {
            "reply": (
                f"**Case {case_id}** created.\n"
                f"Intent detected: **{intent.replace('_', ' ').title()}**\n"
                f"Assigned to: {self._route_agent(intent)}\n\n"
                f"{specialist_reply}"
            ),
            "workspace_data": {
                "case_id": case_id,
                "intent": intent,
                "assigned_agent": self._route_agent(intent),
                "priority": self._priority(intent, q),
                "can_auto_resolve": intent in ("sales_inquiry", "service_request"),
            },
        }

    def _classify_intent(self, q: str) -> str:
        if any(k in q for k in ["bill", "charge", "payment", "invoice", "refund", "credit", "overcharge", "duplicate"]):
            return "billing_inquiry"
        if any(k in q for k in ["slow", "speed", "outage", "down", "connection", "signal", "degradation", "technical"]):
            return "technical_issue"
        if any(k in q for k in ["plan", "offer", "upgrade", "price", "new service", "bundle", "discount"]):
            return "sales_inquiry"
        if any(k in q for k in ["complaint", "unhappy", "cancel", "dissatisfied", "terrible", "worst"]):
            return "complaint"
        return "service_request"

    def _priority(self, intent: str, q: str) -> str:
        if "complaint" in intent or "cancel" in q:
            return "high"
        if "outage" in q or "down" in q:
            return "critical"
        if "billing" in intent and ("duplicate" in q or "overcharge" in q):
            return "high"
        return "medium"

    def _route_agent(self, intent: str) -> str:
        routes = {
            "billing_inquiry": "BillingSupportAgent",
            "technical_issue": "TroubleResolutionAgent",
            "sales_inquiry": "SalesAssistAgent",
            "complaint": "ChurnPreventionAgent",
            "service_request": "OrderOrchestratorAgent",
        }
        return routes.get(intent, "HumanAgent")

    def _specialist_preview(self, intent: str, q: str) -> str:
        previews = {
            "billing_inquiry": "A billing specialist will review your account. If a credit is warranted, it will be processed automatically for amounts under $500.",
            "technical_issue": "A network technician will diagnose your service. Common fixes include tower optimization or SIM reprovisioning.",
            "sales_inquiry": "Our sales AI is analyzing available plans for your segment. A personalized recommendation will be ready in seconds.",
            "complaint": "A retention specialist has been notified. We will review your account history and prepare a resolution within 2 hours.",
            "service_request": "Your service request has been queued. Estimated completion: 24-48 hours depending on resource availability.",
        }
        return previews.get(intent, "A specialist will contact you shortly.")
