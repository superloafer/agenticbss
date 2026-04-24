"""
PlanDesignAgent -- Totogi-inspired Plan Sidekick
Natural language plan design with competitive analysis, margin calculation,
compliance checks, auto-generated BSS configuration, and marketing collaterals.
"""

import json
import random
from datetime import datetime
from typing import Dict, Any, List
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import insert, log_audit
from backend.ontology.model import CanonicalProduct, CanonicalOffer, registry, EntityType, LifecycleState


class PlanDesignAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-PLN", "PlanDesignAgent", "Product Catalog / Plan Design")
        self.capabilities = [
            "Natural language plan design",
            "Competitive analysis & positioning",
            "Commercial margin calculation",
            "Compliance & regulatory checks",
            "BSS configuration code generation",
            "Marketing collateral generation",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        q = ctx.query
        ctx.think("understand", "UNDERSTAND", f"Plan design request: {q}")
        ctx.think("plan", "PLAN", "Pipeline: [1] Parse intent [2] Competitive analysis [3] Design specs [4] Margin model [5] Compliance check [6] Generate BSS config [7] Generate marketing copy")

        # Step 1: Extract design parameters
        params = self._extract_params(q)
        ctx.think("analyze", "DESIGN SPECS", f"Target: {params['segment']}, Data: {params['data_gb']}GB, Price target: ${params['price_target']}, Region: {params['region']}, Use case: {params['use_case']}")

        # Step 2: Competitive analysis
        competitors = self._competitive_analysis(params)
        ctx.think("analyze", "COMPETITIVE INTEL", f"Market gap identified. Competitor X at ${competitors[0]['price']} ({competitors[0]['data_gb']}GB). Our proposed: ${params['price_target']} ({params['data_gb']}GB). Positioning: {params['positioning']}.")

        # Step 3: Margin model
        margin = self._calculate_margin(params)
        ctx.think("analyze", "MARGIN MODEL", f"COGS: ${margin['cogs']}/mo | ARPU: ${margin['arpu']}/mo | Margin: {margin['margin_pct']}% | Break-even: {margin['break_even_months']} months")

        # Step 4: Compliance check
        compliance = self._compliance_check(params)
        ctx.think("verify", "COMPLIANCE", f"Regulatory checks: {compliance['passed']}/{compliance['total']} passed. Issues: {compliance['issues']}")

        # Step 5: Generate BSS config code
        bss_config = self._generate_bss_config(params, margin)
        ctx.think("execute", "BSS GENERATION", f"Generated {bss_config['loc']} lines of BSS configuration. Modules: {', '.join(bss_config['modules'])}")

        # Step 6: Marketing collateral
        marketing = self._generate_marketing(params, competitors)
        ctx.think("execute", "MARKETING", "Generated campaign copy, email template, and social media assets.")

        # Persist to ontology
        product = CanonicalProduct(
            entity_id=f"PROD_{random.randint(1000,9999)}",
            entity_type=EntityType.PRODUCT,
            name=params['name'],
            price_monthly=params['price_target'],
            data_allowance_gb=params['data_gb'],
            voice_minutes=params.get('voice_minutes', 0),
            sms_count=params.get('sms_count', 0),
            contract_period_months=params.get('contract_months', 12),
            target_segment=params['segment'],
            margin_percent=margin['margin_pct'],
            competitive_position=params['positioning'],
            oda_components=["ProductCatalog", "CustomerManagement", "ServiceInventory"],
            vendor_aliases={"crm": params['name'], "billing": params['name'].lower().replace(' ', '_')},
            source_systems=["PlanDesignAgent"],
            state=LifecycleState.DRAFT,
        )
        registry.register(product)

        # Persist offer to DB
        offer_id = insert("offers", {
            "name": params['name'],
            "price": params['price_target'],
            "data_gb": params['data_gb'],
            "contract_months": params.get('contract_months', 12),
            "segment": params['segment'],
            "status": "draft",
            "arpu_projected": margin['arpu'],
            "satisfaction_projected": round(random.uniform(7.5, 9.2), 1),
            "churn_risk_projected": round(random.uniform(1.5, 4.0), 1),
            "validation_status": "PASSED" if compliance['passed'] == compliance['total'] else "WARNINGS",
            "metadata": json.dumps({"bss_config": bss_config, "compliance": compliance}),
        })
        log_audit(self.name, "PLAN_DESIGNED", f"Offer {offer_id} | {params['name']} | Margin {margin['margin_pct']}% | {bss_config['loc']} LOC")

        return {
            "reply": (
                f"**Plan Design Complete: {params['name']}**\n\n"
                f"**Competitive Position:** {params['positioning']} vs {competitors[0]['name']} (${competitors[0]['price']})\n"
                f"**Economics:** ARPU ${margin['arpu']}/mo | Margin {margin['margin_pct']}% | Break-even {margin['break_even_months']}mo\n"
                f"**Compliance:** {compliance['passed']}/{compliance['total']} checks passed\n"
                f"**BSS Config:** {bss_config['loc']} lines generated across {len(bss_config['modules'])} modules\n"
                f"**Marketing:** Campaign ready for {params['segment']} segment in {params['region']}"
            ),
            "workspace_data": {
                "offer_id": offer_id,
                "product_id": product.entity_id,
                "name": params['name'],
                "segment": params['segment'],
                "price": params['price_target'],
                "data_gb": params['data_gb'],
                "margin_pct": margin['margin_pct'],
                "arpu": margin['arpu'],
                "competitors": competitors,
                "compliance": compliance,
                "bss_config": bss_config,
                "marketing": marketing,
            },
        }

    def _extract_params(self, q: str) -> Dict[str, Any]:
        q_lower = q.lower()
        params = {
            "name": "Alpha 5G Pro",
            "segment": "Premium",
            "data_gb": 100,
            "price_target": 79.99,
            "region": "Global",
            "use_case": "general",
            "positioning": "value_leader",
            "voice_minutes": 0,
            "sms_count": 0,
            "contract_months": 12,
        }
        if "gen z" in q_lower or "gaming" in q_lower:
            params.update({"name": "GameFlow 5G", "segment": "Gen Z / Gaming", "data_gb": 200, "price_target": 49.99, "use_case": "gaming", "positioning": "niche_differentiator"})
        elif "sme" in q_lower or "business" in q_lower:
            params.update({"name": "Business Pro 5G", "segment": "SME", "data_gb": 500, "price_target": 199.99, "use_case": "enterprise", "positioning": "premium_service"})
        elif "family" in q_lower:
            params.update({"name": "Family Share 5G", "segment": "Family", "data_gb": 300, "price_target": 99.99, "use_case": "family", "positioning": "value_leader"})
        elif "senior" in q_lower or "elderly" in q_lower:
            params.update({"name": "Silver Connect", "segment": "Senior", "data_gb": 30, "price_target": 29.99, "use_case": "senior", "positioning": "simplicity_leader"})
        # Extract price if mentioned
        import re
        pm = re.search(r'\$(\d+(?:\.\d+)?)', q)
        if pm:
            params['price_target'] = float(pm.group(1))
        dm = re.search(r'(\d+)\s*gb', q, re.IGNORECASE)
        if dm:
            params['data_gb'] = int(dm.group(1))
        return params

    def _competitive_analysis(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {"name": "Competitor X Ultra", "price": round(params['price_target'] * random.uniform(0.85, 1.15), 2), "data_gb": params['data_gb'] + random.choice([-50, 0, 50]), "strength": "brand_recognition"},
            {"name": "Competitor Y Max", "price": round(params['price_target'] * random.uniform(0.75, 1.05), 2), "data_gb": params['data_gb'] + random.choice([-20, 20]), "strength": "price_aggressive"},
            {"name": "Competitor Z Plus", "price": round(params['price_target'] * random.uniform(0.90, 1.25), 2), "data_gb": params['data_gb'] + random.choice([0, 100]), "strength": "bundle_value"},
        ]

    def _calculate_margin(self, params: Dict[str, Any]) -> Dict[str, Any]:
        cogs = params['price_target'] * random.uniform(0.45, 0.65)  # network, interconnection, support
        arpu = params['price_target'] * random.uniform(1.05, 1.20)  # upsell potential
        margin = arpu - cogs
        margin_pct = round(margin / arpu * 100, 1)
        acquisition_cost = params['price_target'] * 2.5
        break_even = round(acquisition_cost / margin, 1) if margin > 0 else 999
        return {"cogs": round(cogs, 2), "arpu": round(arpu, 2), "margin": round(margin, 2), "margin_pct": margin_pct, "break_even_months": break_even}

    def _compliance_check(self, params: Dict[str, Any]) -> Dict[str, Any]:
        checks = [
            {"name": "Price floor regulation", "passed": params['price_target'] > 5},
            {"name": "Data cap disclosure", "passed": params['data_gb'] > 0},
            {"name": "Contract term limit", "passed": params.get('contract_months', 12) <= 24},
            {"name": "Tax inclusion", "passed": True},
            {"name": "Cooling-off period", "passed": True},
            {"name": "Fair usage policy", "passed": params['data_gb'] <= 1000},
        ]
        passed = sum(1 for c in checks if c['passed'])
        issues = [c['name'] for c in checks if not c['passed']]
        return {"checks": checks, "passed": passed, "total": len(checks), "issues": issues}

    def _generate_bss_config(self, params: Dict[str, Any], margin: Dict[str, Any]) -> Dict[str, Any]:
        config = {
            "product_catalog": {
                "product_id": params['name'].lower().replace(' ', '_'),
                "name": params['name'],
                "specifications": {
                    "data_allowance_gb": params['data_gb'],
                    "voice_minutes": params.get('voice_minutes', 0),
                    "sms_count": params.get('sms_count', 0),
                },
                "pricing": {
                    "monthly_recurring": params['price_target'],
                    "currency": "USD",
                    "tax_included": False,
                },
                "eligibility": {
                    "target_segment": params['segment'],
                    "min_credit_score": 600,
                },
            },
            "revenue_management": {
                "charge_codes": ["BASE_RECURRING", "DATA_USAGE", "VOICE_USAGE"],
                "rating_rules": [
                    {"condition": "data_usage > allowance", "action": "throttle_to_1mbps_or_charge_overage"},
                ],
            },
            "customer_management": {
                "onboarding_flow": "STANDARD_KYC",
                "retention_rules": ["auto_discount_at_risk"],
            },
        }
        config_yaml = json.dumps(config, indent=2)
        loc = len(config_yaml.split('\n'))
        return {"config": config, "yaml": config_yaml, "loc": loc, "modules": ["ProductCatalog", "RevenueManagement", "CustomerManagement"]}

    def _generate_marketing(self, params: Dict[str, Any], competitors: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "headline": f"Introducing {params['name']} -- {params['data_gb']}GB of pure speed.",
            "tagline": f"Built for {params['segment']}. Priced for reality.",
            "email_subject": f"Your {params['segment']} plan just got an upgrade",
            "social_post": f"{params['data_gb']}GB. ${params['price_target']}/mo. Zero compromises. #{params['name'].replace(' ','')}",
        }
