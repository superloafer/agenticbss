"""
GuardianAgent v0.3 -- Policy Enforcement, Tiered Autonomy & Audit
Tier 1-4 graduated autonomy model aligned with Salesforce Agentforce patterns.
"""

from datetime import datetime
from typing import Dict, Any, Optional
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import update, log_audit, fetch_one, insert, get_conn


class GuardianAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-GRD", "GuardianAgent", "Policy & Compliance")
        self.capabilities = [
            "Tiered autonomy enforcement (Tier 1-4)",
            "Policy validation",
            "Approval gate management",
            "Risk scoring",
            "Audit trail generation",
            "Dual approval orchestration",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        return {
            "reply": "GuardianAgent is active. Use the approval endpoints to gate workflows.",
            "workspace_data": {},
        }

    def evaluate_request(self, agent_name: str, action_type: str, amount: float = 0.0, affected_customers: int = 0) -> Dict[str, Any]:
        """Evaluate a request against policy rules and return tier + decision."""
        conn = get_conn()
        rules = conn.execute(
            "SELECT * FROM policy_rules WHERE agent_id = ? AND action_type = ? ORDER BY tier DESC",
            (agent_name, action_type)
        ).fetchall()
        conn.close()

        if not rules:
            # Default: auto-approve Tier 1 read-only
            return {"tier": 1, "auto_approve": True, "requires_dual": False, "reason": "No policy found -- default Tier 1"}

        # Find matching rule
        matched = None
        for r in rules:
            max_amt = r["max_amount"]
            if max_amt is None or amount <= max_amt:
                matched = r
                break

        if not matched:
            matched = rules[0]  # Most restrictive

        tier = matched["tier"]
        auto = bool(matched["auto_approve"])
        dual = bool(matched["requires_dual_approval"])

        # Risk scoring
        risk_score = 0.0
        if tier >= 3:
            risk_score += 0.3
        if tier >= 4:
            risk_score += 0.4
        if amount > 1000:
            risk_score += min(amount / 10000, 0.3)
        if affected_customers > 100:
            risk_score += min(affected_customers / 10000, 0.3)

        result = {
            "tier": tier,
            "auto_approve": auto,
            "requires_dual": dual,
            "risk_score": round(risk_score, 2),
            "rule_id": matched["id"],
            "description": matched["description"],
        }

        log_audit(self.name, "POLICY_EVAL", f"{agent_name}/{action_type}: Tier {tier} | Auto={auto} | Risk={risk_score:.2f}")
        return result

    def create_approval_request(self, agent_name: str, target_type: str, target_id: str, details: Dict[str, Any]) -> str:
        """Create an approval queue item."""
        eval_result = self.evaluate_request(
            agent_name,
            details.get("action_type", "unknown"),
            details.get("amount", 0.0),
            details.get("affected_customers", 0),
        )

        if eval_result["auto_approve"]:
            log_audit(self.name, "AUTO_APPROVE", f"{agent_name} {target_type} {target_id} | Tier {eval_result['tier']}")
            return "AUTO_APPROVED"

        req_id = f"APR_{__import__('uuid').uuid4().hex[:6].upper()}"
        insert("approval_queue", {
            "id": req_id,
            "request_type": target_type,
            "agent_name": agent_name,
            "target_id": target_id,
            "risk_score": eval_result["risk_score"],
            "tier": eval_result["tier"],
            "details_json": str(details),
            "requested_at": datetime.utcnow().isoformat(),
            "status": "pending",
        })
        log_audit(self.name, "AWAIT_APPROVAL", f"{req_id} | {agent_name} | Tier {eval_result['tier']} | Risk {eval_result['risk_score']}")
        return req_id

    def approve(self, req_id: str, actor: str = "GuardianAgent") -> Dict[str, Any]:
        row = fetch_one("approval_queue", req_id)
        if not row:
            return {"ok": False, "error": "Approval request not found"}
        update("approval_queue", req_id, {
            "status": "approved",
            "approved_by": actor,
            "approved_at": datetime.utcnow().isoformat(),
        })
        log_audit(self.name, "APPROVE", f"{req_id} approved by {actor}")
        return {"ok": True, "message": f"Request {req_id} approved."}

    def reject(self, req_id: str, actor: str = "GuardianAgent", reason: str = "") -> Dict[str, Any]:
        row = fetch_one("approval_queue", req_id)
        if not row:
            return {"ok": False, "error": "Approval request not found"}
        update("approval_queue", req_id, {
            "status": "rejected",
            "approved_by": actor,
            "approved_at": datetime.utcnow().isoformat(),
            "reason": reason,
        })
        log_audit(self.name, "REJECT", f"{req_id} rejected by {actor}: {reason}")
        return {"ok": True, "message": f"Request {req_id} rejected."}

    def get_pending_approvals(self, limit: int = 50) -> list:
        conn = get_conn()
        rows = conn.execute(
            "SELECT * FROM approval_queue WHERE status = 'pending' ORDER BY tier DESC, requested_at ASC LIMIT ?",
            (limit,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
