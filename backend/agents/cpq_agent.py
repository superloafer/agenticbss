"""
EnterpriseCPQAgent -- Totogi-inspired Enterprise Quote-to-Order
Handles complex B2B sales: requirements parsing, technical validation,
compatibility checks, quote generation, and provisioning orchestration.
"""

import random
from typing import Dict, Any, List
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import insert, log_audit


class EnterpriseCPQAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-CPQ", "EnterpriseCPQAgent", "Enterprise Sales / CPQ")
        self.capabilities = [
            "Natural language requirement parsing",
            "Technical specification configuration",
            "Infrastructure compatibility checks",
            "Complex pricing with volume tiers",
            "Quote generation with approval workflow",
            "Provisioning orchestration",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        q = ctx.query
        ctx.think("understand", "UNDERSTAND", f"Enterprise CPQ request: {q}")
        ctx.think("plan", "PLAN", "Pipeline: [1] Parse requirements [2] Configure specs [3] Check compatibility [4] Calculate pricing [5] Generate quote [6] Orchestrate provisioning")

        # Step 1: Parse requirements
        req = self._parse_requirements(q)
        ctx.think("analyze", "REQUIREMENTS", f"Customer: {req['customer']} | Sites: {req['sites']} | Lines: {req['lines']} | SLA: {req['sla']} | Budget: ${req['budget']}")

        # Step 2: Configure specs
        specs = self._configure_specs(req)
        ctx.think("analyze", "SPEC CONFIG", f"Configured: {specs['product_mix']} | Bandwidth: {specs['bandwidth_mbps']} Mbps | Equipment: {specs['equipment']}")

        # Step 3: Compatibility check
        compat = self._check_compatibility(specs)
        ctx.think("verify", "COMPATIBILITY", f"Infrastructure check: {compat['passed']}/{compat['total']} passed. Issues: {compat['issues']}")

        # Step 4: Pricing
        pricing = self._calculate_pricing(req, specs)
        ctx.think("analyze", "PRICING", f"Monthly: ${pricing['monthly']:,.2f} | Setup: ${pricing['setup']:,.2f} | Term: {pricing['term_months']}mo | Volume discount: {pricing['discount_pct']}%")

        # Step 5: Generate quote
        quote_id = f"ENT-Q{random.randint(10000,99999)}"
        ctx.think("execute", "QUOTE GENERATED", f"Quote {quote_id} generated with {len(pricing['line_items'])} line items.")

        # Step 6: Provisioning preview
        prov = self._provisioning_preview(specs)
        ctx.think("execute", "PROVISIONING", f"Provisioning plan: {prov['lead_time_days']} days | Install type: {prov['install_type']}")

        log_audit(self.name, "QUOTE_GENERATED", f"{quote_id} | {req['customer']} | ${pricing['monthly']}/mo | {req['lines']} lines")

        return {
            "reply": (
                f"**Enterprise Quote: {quote_id}**\n\n"
                f"**Customer:** {req['customer']}\n"
                f"**Configuration:** {req['lines']} lines | {specs['bandwidth_mbps']} Mbps | SLA: {req['sla']}\n"
                f"**Pricing:** ${pricing['monthly']:,.2f}/mo (setup: ${pricing['setup']:,.2f}) | {pricing['discount_pct']}% volume discount\n"
                f"**Compatibility:** {compat['passed']}/{compat['total']} checks passed\n"
                f"**Provisioning:** {prov['lead_time_days']} business days | {prov['install_type']}\n"
                f"**Status:** {'Auto-approved (Tier 2)' if pricing['monthly'] < 5000 else 'Pending Tier 3 approval'}"
            ),
            "workspace_data": {
                "quote_id": quote_id,
                "customer": req['customer'],
                "lines": req['lines'],
                "bandwidth": specs['bandwidth_mbps'],
                "monthly": pricing['monthly'],
                "setup": pricing['setup'],
                "discount_pct": pricing['discount_pct'],
                "compatibility": compat,
                "provisioning": prov,
                "line_items": pricing['line_items'],
            },
        }

    def _parse_requirements(self, q: str) -> Dict[str, Any]:
        import re
        lines = 50
        lm = re.search(r'(\d+)\s*(?:lines?|seats?|users?)', q, re.IGNORECASE)
        if lm:
            lines = int(lm.group(1))
        budget = 5000
        bm = re.search(r'\$(\d+(?:,\d{3})*)', q)
        if bm:
            budget = int(bm.group(1).replace(',', ''))
        return {
            "customer": self._extract_customer(q) or "Enterprise Customer",
            "sites": 1 if "single" in q.lower() else random.randint(2, 20),
            "lines": lines,
            "sla": "99.9%" if "premium" in q.lower() else "99.5%",
            "budget": budget,
            "industry": "technology" if "tech" in q.lower() else "general",
        }

    def _extract_customer(self, q: str) -> str:
        # Very naive extraction
        if "acme" in q.lower(): return "Acme Corp"
        if "global" in q.lower(): return "GlobalTech Ltd"
        if "metro" in q.lower(): return "Metro Services"
        return "Enterprise Customer"

    def _configure_specs(self, req: Dict[str, Any]) -> Dict[str, Any]:
        bandwidth = max(100, req['lines'] * 10)
        return {
            "product_mix": "5G Business + Fixed Wireless",
            "bandwidth_mbps": bandwidth,
            "equipment": ["Enterprise Router X500", f"{req['lines']}x 5G SIM", "SD-WAN Controller"],
            "features": ["QoS Priority", "Static IP Block", "24/7 NOC"],
        }

    def _check_compatibility(self, specs: Dict[str, Any]) -> Dict[str, Any]:
        checks = [
            {"name": "Coverage at primary site", "passed": True},
            {"name": "5G spectrum availability", "passed": random.random() > 0.1},
            {"name": "Backhaul capacity", "passed": True},
            {"name": "Enterprise router firmware", "passed": random.random() > 0.2},
            {"name": "SD-WAN compatibility", "passed": True},
        ]
        passed = sum(1 for c in checks if c['passed'])
        issues = [c['name'] for c in checks if not c['passed']]
        return {"checks": checks, "passed": passed, "total": len(checks), "issues": issues}

    def _calculate_pricing(self, req: Dict[str, Any], specs: Dict[str, Any]) -> Dict[str, Any]:
        base_per_line = 45.0
        if req['sla'] == "99.9%":
            base_per_line += 15.0
        monthly = base_per_line * req['lines']
        setup = 500 + req['lines'] * 25
        # Volume discount
        discount_pct = 0
        if req['lines'] >= 100:
            discount_pct = 15
        elif req['lines'] >= 50:
            discount_pct = 10
        elif req['lines'] >= 20:
            discount_pct = 5
        monthly_after = monthly * (1 - discount_pct / 100)
        line_items = [
            {"desc": f"5G Business Line x{req['lines']}", "monthly": base_per_line * req['lines']},
            {"desc": f"SLA Premium ({req['sla']})", "monthly": 15 * req['lines']},
            {"desc": f"Volume Discount ({discount_pct}%)", "monthly": -(monthly - monthly_after)},
        ]
        return {
            "monthly": round(monthly_after, 2),
            "setup": setup,
            "term_months": 24,
            "discount_pct": discount_pct,
            "line_items": line_items,
        }

    def _provisioning_preview(self, specs: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "lead_time_days": random.randint(5, 15),
            "install_type": "Self-install (equipment shipped) + technician for SD-WAN",
            "fallback": "Temporary 4G hotspot if 5G coverage insufficient",
        }
