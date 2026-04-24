"""
GuardianAgent -- Policy Enforcement, Approval Gates & Audit
"""

from datetime import datetime
from typing import Dict, Any
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import update, log_audit, fetch_one


class GuardianAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-GRD", "GuardianAgent", "Policy & Compliance")
        self.capabilities = [
            "Policy validation",
            "Approval gate enforcement",
            "Audit trail generation",
            "Risk scoring",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        # Guardian is typically invoked via explicit API, not chat
        return {
            "reply": "GuardianAgent is active. Use the approval endpoints to gate workflows.",
            "workspace_data": {},
        }

    def approve_anomaly_fix(self, anomaly_id: str, actor: str = "GuardianAgent") -> Dict[str, Any]:
        log_audit(self.name, "APPROVE", f"Anomaly {anomaly_id} fix approved by {actor}")
        update("anomalies", anomaly_id, {
            "status": "resolved",
            "approved_by": actor,
            "approved_at": datetime.utcnow().isoformat(),
        })
        return {"ok": True, "message": f"Anomaly {anomaly_id} fix approved and executed."}

    def reject_anomaly_fix(self, anomaly_id: str, actor: str = "GuardianAgent", reason: str = "") -> Dict[str, Any]:
        log_audit(self.name, "REJECT", f"Anomaly {anomaly_id} fix rejected by {actor}: {reason}")
        update("anomalies", anomaly_id, {
            "status": "escalated",
            "approved_by": actor,
        })
        return {"ok": True, "message": f"Anomaly {anomaly_id} escalated. Ticket created."}

    def check_offer_policy(self, offer_id: str) -> Dict[str, Any]:
        offer = fetch_one("offers", offer_id)
        if not offer:
            return {"ok": False, "error": "Offer not found"}
        issues = []
        if offer["price"] <= 0:
            issues.append("Price must be positive")
        if offer["data_gb"] > 1000:
            issues.append("Data quota exceeds 1TB policy limit")
        passed = len(issues) == 0
        log_audit(self.name, "POLICY_CHECK", f"Offer {offer_id}: {'PASS' if passed else 'FAIL'} {issues}")
        return {"ok": True, "passed": passed, "issues": issues}
