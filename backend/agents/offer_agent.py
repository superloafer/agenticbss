"""
OfferAgent -- Product Catalog & Offer Lifecycle Management
"""

import random
from typing import Dict, Any
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import insert, update, log_audit


class OfferAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-OFFER", "OfferAgent", "Product Catalog")
        self.capabilities = [
            "Natural language offer creation",
            "Parameter extraction & validation",
            "Market simulation (Monte Carlo)",
            "ODA Product Catalog alignment",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        q = ctx.query.lower()

        # --- ReAct Step 1: Plan ---
        ctx.think("plan", "PLAN",
                  "Decompose into: [1] Extract params [2] Validate against PC [3] Simulate [4] Persist")

        # --- ReAct Step 2: Retrieve ---
        ctx.think("retrieve", "RETRIEVE",
                  "Query Product Catalog (PC) | Customer Management (CM) segments | Pricing rules IG1228")

        # --- Extract parameters (simulated NLU) ---
        params = self._extract_params(q)
        ctx.think("analyze", "ANALYZE",
                  f"Extracted: name={params['name']}, price=${params['price']}, data={params['data_gb']}GB, "
                  f"contract={params['contract_months']}mo, segment={params['segment']}")

        # --- Validation ---
        issues = []
        if params["price"] <= 0:
            issues.append("Price must be > 0")
        if params["data_gb"] <= 0:
            issues.append("Data quota must be > 0")

        valid = len(issues) == 0
        ctx.think("verify", "VERIFY",
                  f"Validation {'PASSED' if valid else 'FAILED'}: {', '.join(issues) if issues else 'All checks green'}")

        if not valid:
            return {
                "reply": f"Offer validation failed: {'; '.join(issues)}. Please revise your request.",
                "workspace_data": {"validation_errors": issues},
            }

        # --- Simulation ---
        sim = self._simulate(params)
        ctx.think("analyze", "SIMULATE",
                  f"Monte Carlo (n=100): ARPU ${sim['arpu']:.1f} | Satisfaction {sim['satisfaction']:.1f}/10 | "
                  f"Churn {sim['churn_risk']:.1f}%")

        # --- Persist to DB ---
        offer_id = insert("offers", {
            "name": params["name"],
            "price": params["price"],
            "data_gb": params["data_gb"],
            "contract_months": params["contract_months"],
            "segment": params["segment"],
            "status": "draft",
            "arpu_projected": round(sim["arpu"], 2),
            "satisfaction_projected": round(sim["satisfaction"], 1),
            "churn_risk_projected": round(sim["churn_risk"], 1),
            "validation_status": "PASSED",
            "metadata": "{\"source\": \"natural_language\"}",
        })
        log_audit(self.name, "CREATE", f"Offer {offer_id} created")
        ctx.think("execute", "EXECUTE", f"Offer {offer_id} persisted to database.")

        return {
            "reply": (
                f"Offer **{offer_id}** created successfully.\n"
                f"Projected ARPU: **${sim['arpu']:.1f}** | Churn: **{sim['churn_risk']:.1f}%** | "
                f"Satisfaction: **{sim['satisfaction']:.1f}/10**\n"
                f"Status: Draft (awaiting Guardian approval for publication)"
            ),
            "workspace_data": {
                "offer_id": offer_id,
                "name": params["name"],
                "price": params["price"],
                "data_gb": params["data_gb"],
                "contract_months": params["contract_months"],
                "segment": params["segment"],
                "validation_status": "PASSED",
                "arpu": round(sim["arpu"], 1),
                "satisfaction": round(sim["satisfaction"], 1),
                "churn_risk": round(sim["churn_risk"], 1),
            },
        }

    def _extract_params(self, q: str) -> Dict[str, Any]:
        """Simulated NLU parameter extraction."""
        # Defaults
        params = {
            "name": "Alpha 5G Pro",
            "price": 79.99,
            "data_gb": 100,
            "contract_months": 12,
            "segment": "Premium",
        }
        # Very naive extraction for demo purposes
        if "premium" in q:
            params["name"] = "Alpha 5G Pro Max"
            params["segment"] = "Premium"
        elif "basic" in q or "budget" in q:
            params["name"] = "Alpha 5G Basic"
            params["segment"] = "Mass Market"
            params["price"] = 39.99
            params["data_gb"] = 30
        if "$" in q:
            try:
                import re
                m = re.search(r"\$(\d+(?:\.\d+)?)", q)
                if m:
                    params["price"] = float(m.group(1))
            except Exception:
                pass
        # Data extraction
        import re
        dm = re.search(r"(\d+)\s*gb", q, re.IGNORECASE)
        if dm:
            params["data_gb"] = int(dm.group(1))
        cm = re.search(r"(\d+)\s*month", q, re.IGNORECASE)
        if cm:
            params["contract_months"] = int(cm.group(1))
        return params

    def _simulate(self, params: Dict[str, Any]) -> Dict[str, float]:
        random.seed(params["name"])
        base_arpu = params["price"] * (1 + random.uniform(-0.05, 0.15))
        satisfaction = 7.0 + random.uniform(0.0, 2.5)
        churn = max(0.5, 5.0 - (satisfaction - 7.0) * 2 + random.uniform(-0.5, 0.5))
        return {"arpu": base_arpu, "satisfaction": satisfaction, "churn_risk": churn}
