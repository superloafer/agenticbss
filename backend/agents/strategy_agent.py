"""
StrategyAgent -- Market Intelligence & Competitive Response
"""

import random
from typing import Dict, Any, List
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import insert, log_audit


class StrategyAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-STR", "StrategyAgent", "Market Intelligence")
        self.capabilities = [
            "Competitor pricing intel",
            "Elasticity modeling",
            "Counter-strategy generation",
            "Revenue impact projection",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        q = ctx.query.lower()

        ctx.think("plan", "PLAN",
                  "Intelligence pipeline: parse competitor params | fetch comparable | elasticity model | generate strategies")
        ctx.think("retrieve", "RETRIEVE",
                  "Loading comparable offer: Alpha 5G Pro (100GB @ $79.99). Loading elasticity curves.")

        # Parse competitor params (naive)
        comp_price = 69.99
        comp_data = 120
        comp_name = "Competitor X"
        import re
        pm = re.search(r"\$(\d+(?:\.\d+)?)", ctx.query)
        if pm:
            comp_price = float(pm.group(1))
        dm = re.search(r"(\d+)\s*gb", ctx.query, re.IGNORECASE)
        if dm:
            comp_data = int(dm.group(1))

        ctx.think("analyze", "ANALYZE",
                  f"Competitor: {comp_data}GB @ ${comp_price} | Our gap: -${79.99-comp_price:.2f} | Elasticity: -0.82")

        strategies = self._generate_strategies(comp_price, comp_data)
        recommended = next(s for s in strategies if s["recommended"])

        ctx.think("decide", "DECIDE",
                  f"Recommended: {recommended['title']} | Projected quarterly impact: +${recommended['projected_revenue_impact']:.1f}M")

        strat_id = insert("strategies", {
            "competitor_name": comp_name,
            "competitor_price": comp_price,
            "competitor_data_gb": comp_data,
            "recommended_strategy": recommended["title"],
            "projected_revenue_impact": recommended["projected_revenue_impact"],
            "strategies_json": str(strategies).replace("'", '"'),
        })
        log_audit(self.name, "GENERATE", f"Strategy {strat_id} | Reco: {recommended['title']}")
        ctx.think("execute", "EXECUTE", f"Strategy set {strat_id} persisted.")

        return {
            "reply": (
                f"Competitive analysis complete.\n"
                f"**Recommended:** {recommended['title']}\n"
                f"Projected quarterly revenue impact: **+${recommended['projected_revenue_impact']:.1f}M**\n"
                f"ODA Component: Market Intelligence (MI) | Product Catalog (PC)"
            ),
            "workspace_data": {
                "strategy_id": strat_id,
                "competitor_name": comp_name,
                "competitor_price": comp_price,
                "competitor_data_gb": comp_data,
                "recommended": recommended,
                "strategies": strategies,
            },
        }

    def _generate_strategies(self, comp_price: float, comp_data: int) -> List[Dict[str, Any]]:
        gap = 79.99 - comp_price
        return [
            {
                "title": "A. Match Price",
                "description": f"Drop to ${comp_price:.2f}. ARPU loss -12.5%, retention gain +8%.",
                "projected_revenue_impact": round(-2.1 + random.uniform(-0.2, 0.2), 1),
                "recommended": False,
            },
            {
                "title": "B. Match+ Bundle",
                "description": f"Match ${comp_price:.2f} + Add Cloud Storage + Family Sharing. ARPU loss -5%, NPS +15%.",
                "projected_revenue_impact": round(1.8 + random.uniform(-0.2, 0.2), 1),
                "recommended": True,
            },
            {
                "title": "C. Premium Differentiate",
                "description": "Hold $79.99 + Add Network Priority QoS. Premium positioning.",
                "projected_revenue_impact": round(0.4 + random.uniform(-0.1, 0.1), 1),
                "recommended": False,
            },
        ]
