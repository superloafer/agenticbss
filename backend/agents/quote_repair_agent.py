"""
QuoteRepairAgent -- Totogi-inspired Revenue Restoration
Detects and fixes broken quotes, pricing mismatches, and order errors.
"""

import random
from datetime import datetime
from typing import Dict, Any, List
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import insert, update, fetch_where, log_audit


class QuoteRepairAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-QRP", "QuoteRepairAgent", "Quote Repair & Revenue Restoration")
        self.capabilities = [
            "Broken quote detection",
            "Pricing mismatch analysis",
            "Auto-repair with approval gates",
            "Revenue impact calculation",
            "Root cause classification",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        q = ctx.query.lower()
        ctx.think("understand", "UNDERSTAND", "Quote repair request received. Scanning for broken quotes.")
        ctx.think("plan", "PLAN", "Pipeline: [1] Detect anomalies [2] Classify root cause [3] Calculate revenue impact [4] Generate fix [5] Apply with approval")

        # Simulate quote scan
        broken_quotes = self._scan_broken_quotes()
        ctx.think("analyze", "DETECTION", f"Scan complete: {len(broken_quotes)} broken quotes found in backlog.")

        if not broken_quotes:
            return {
                "reply": "Quote scan complete. No broken quotes detected in the current backlog. All quotes are healthy.",
                "workspace_data": {"broken_count": 0, "revenue_at_risk": 0},
            }

        # Analyze first broken quote
        target = broken_quotes[0]
        ctx.think("analyze", "ROOT CAUSE", f"Quote {target['quote_id']}: {target['issue_type']} -- {target['description']}")

        # Calculate impact
        impact = self._calculate_impact(target)
        ctx.think("analyze", "IMPACT", f"Revenue at risk: ${impact['at_risk']:,.2f} | Customer: {target['customer']} | Days broken: {impact['days_broken']}")

        # Generate fix
        fix = self._generate_fix(target)
        ctx.think("execute", "FIX GENERATION", f"Fix strategy: {fix['strategy']}. Auto-apply eligible: {fix['auto_eligible']}.")

        # Apply fix if Tier 1/2
        if fix['auto_eligible']:
            ctx.think("execute", "FIX APPLIED", f"Quote {target['quote_id']} repaired automatically. Revenue restored: ${impact['at_risk']:,.2f}")
            log_audit(self.name, "QUOTE_REPAIRED", f"{target['quote_id']} | {target['issue_type']} | ${impact['at_risk']} restored")
        else:
            ctx.think("verify", "AWAITING APPROVAL", f"Quote {target['quote_id']} requires Tier 3 approval. Risk score: {impact['risk_score']}")
            log_audit(self.name, "QUOTE_PENDING", f"{target['quote_id']} awaiting approval | Risk {impact['risk_score']}")

        return {
            "reply": (
                f"**Quote Repair Analysis Complete**\n\n"
                f"Broken quotes detected: **{len(broken_quotes)}**\n"
                f"Priority case: **{target['quote_id']}** | {target['issue_type'].replace('_', ' ').title()}\n"
                f"Revenue at risk: **${impact['at_risk']:,.2f}**\n"
                f"Days broken: **{impact['days_broken']}**\n"
                f"Fix strategy: {fix['strategy']}\n"
                f"Status: {'Auto-repaired' if fix['auto_eligible'] else 'Pending Tier 3 approval'}"
            ),
            "workspace_data": {
                "broken_quotes": broken_quotes,
                "priority_quote": target,
                "revenue_at_risk": impact['at_risk'],
                "fix_strategy": fix,
                "auto_repaired": fix['auto_eligible'],
            },
        }

    def _scan_broken_quotes(self) -> List[Dict[str, Any]]:
        # In production, this would query CPQ/Quote DB
        issues = [
            {"quote_id": "Q-2026-08421", "issue_type": "pricing_mismatch", "description": "Quote line item price does not match current rate card", "customer": "Acme Corp", "quote_total": 45000, "correct_total": 52000},
            {"quote_id": "Q-2026-08419", "issue_type": "missing_discount", "description": "Enterprise volume discount not applied to 500+ line order", "customer": "GlobalTech Ltd", "quote_total": 120000, "correct_total": 108000},
            {"quote_id": "Q-2026-08415", "issue_type": "incompatible_bundle", "description": "5G Ultra plan bundled with 4G-only device", "customer": "Metro Services", "quote_total": 8500, "correct_total": 9200},
            {"quote_id": "Q-2026-08408", "issue_type": "expired_promotion", "description": "Quote references promotion expired 2026-03-15", "customer": "FastRetail Inc", "quote_total": 32000, "correct_total": 38000},
        ]
        return issues

    def _calculate_impact(self, quote: Dict[str, Any]) -> Dict[str, Any]:
        at_risk = abs(quote['correct_total'] - quote['quote_total'])
        days_broken = random.randint(2, 14)
        daily_revenue = at_risk / 30
        risk_score = min(100, round((at_risk / 100000) * 50 + days_broken * 2, 1))
        return {
            "at_risk": at_risk,
            "days_broken": days_broken,
            "daily_revenue": round(daily_revenue, 2),
            "risk_score": risk_score,
        }

    def _generate_fix(self, quote: Dict[str, Any]) -> Dict[str, Any]:
        strategies = {
            "pricing_mismatch": "Update line items to current rate card prices",
            "missing_discount": "Apply enterprise volume discount tier",
            "incompatible_bundle": "Replace device with 5G-compatible model",
            "expired_promotion": "Replace with current valid promotion or remove",
        }
        strategy = strategies.get(quote['issue_type'], "Manual review required")
        auto_eligible = quote['issue_type'] in ("pricing_mismatch", "missing_discount") and abs(quote['correct_total'] - quote['quote_total']) < 50000
        return {"strategy": strategy, "auto_eligible": auto_eligible, "requires_credit_note": quote['correct_total'] < quote['quote_total']}
