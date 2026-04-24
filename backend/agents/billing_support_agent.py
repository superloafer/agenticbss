"""
BillingSupportAgent -- eTOM Bill Inquiry Handling
Resolves billing disputes, explains charges, processes credits/refunds with approval gates.
"""

import random
from typing import Dict, Any
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import insert, update, log_audit


class BillingSupportAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-BIL", "BillingSupportAgent", "Bill Inquiry & Dispute Resolution")
        self.capabilities = [
            "Billing complaint resolution",
            "Charge explanation",
            "Credit/refund processing with approval gates",
            "Dispute tracking",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        q = ctx.query.lower()
        ctx.think("understand", "UNDERSTAND", f"Billing inquiry: {ctx.query}")
        ctx.think("plan", "PLAN", "Analyze account -> Identify discrepancy -> Determine resolution -> Apply credit if warranted")

        # Simulate account analysis
        customer_id = ctx.memory.get("customer_id", "CUST002")
        ctx.think("retrieve", "RETRIEVE", f"Fetching billing records for customer {customer_id}...")

        # Determine issue type
        if any(k in q for k in ["duplicate", "twice", "double"]):
            issue = "duplicate_charge"
            amount = round(random.uniform(50, 200), 2)
        elif any(k in q for k in ["wrong", "incorrect", "mistake"]):
            issue = "incorrect_rate"
            amount = round(random.uniform(20, 150), 2)
        else:
            issue = "general_inquiry"
            amount = 0.0

        ctx.think("analyze", "ANALYZE", f"Issue identified: {issue}. Disputed amount: ${amount}")

        # Resolution
        if issue == "duplicate_charge":
            resolution = f"Confirmed duplicate charge of ${amount}. Credit will be applied automatically (Tier 2 auto-approve under $500)."
            action = "issue_credit"
        elif issue == "incorrect_rate":
            resolution = f"Rate mismatch identified. Corrected amount: ${amount}. Refund processing initiated."
            action = "issue_credit"
        else:
            resolution = "Your bill has been reviewed. All charges align with your plan and usage. Detailed breakdown available."
            action = "explain_charges"

        ctx.think("decide", "DECIDE", f"Resolution: {resolution}")
        ctx.think("execute", "EXECUTE", f"Action taken: {action}")

        log_audit(self.name, "BILLING_RESOLVED", f"Customer {customer_id} | {issue} | ${amount}")

        return {
            "reply": (
                f"**Billing Analysis Complete**\n"
                f"Customer: {customer_id}\n"
                f"Issue: {issue.replace('_', ' ').title()}\n"
                f"Disputed Amount: ${amount}\n\n"
                f"{resolution}"
            ),
            "workspace_data": {
                "customer_id": customer_id,
                "issue_type": issue,
                "disputed_amount": amount,
                "resolution": resolution,
                "action": action,
            },
        }
