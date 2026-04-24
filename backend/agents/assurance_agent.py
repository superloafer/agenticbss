"""
AssuranceAgent -- Anomaly Detection & Remediation
"""

import random
from typing import Dict, Any
from backend.agents.base_agent import BaseAgent, AgentContext
from backend.database import insert, log_audit


class AssuranceAgent(BaseAgent):
    def __init__(self):
        super().__init__("AGT-ASR", "AssuranceAgent", "Service Assurance")
        self.capabilities = [
            "Billing anomaly detection",
            "Root cause analysis",
            "Auto-fix script generation",
            "Guardian approval integration",
        ]

    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        q = ctx.query.lower()

        ctx.think("plan", "PLAN",
                  "Deploy 3 detection pipelines: DuplicateCharge | BoundaryError | TimezoneIssue")
        ctx.think("retrieve", "RETRIEVE",
                  "Query Service Inventory (SI) | Invoice Settlement (IS) March batch | 2.4M billing records")

        # Simulate detection
        anomaly_types = ["DuplicateCharge", "BoundaryError", "TimezoneIssue"]
        detected = random.choice(anomaly_types)
        severity = "HIGH" if detected == "DuplicateCharge" else "MEDIUM"
        affected = random.randint(500, 5000)
        impact = round(affected * random.uniform(25, 45), 2)

        ctx.think("analyze", "ANALYZE",
                  f"Detection complete: {detected} cluster | {affected} users | ${impact:,.2f} impact")

        # Generate fix script
        fix_sql = self._generate_fix(detected)
        ctx.think("decide", "DECIDE",
                  f"Severity: {severity}. Auto-fix generated. Awaiting GuardianAgent approval gate.")

        anomaly_id = insert("anomalies", {
            "severity": severity,
            "type": detected,
            "root_cause": self._root_cause(detected),
            "affected_users": affected,
            "financial_impact": impact,
            "status": "open",
            "fix_script": fix_sql,
            "cycle": "2026-03",
            "metadata": "{\"detection_confidence\": 0.94}",
        })
        log_audit(self.name, "DETECT", f"Anomaly {anomaly_id}: {detected} | {affected} users")
        ctx.think("execute", "EXECUTE", f"Anomaly {anomaly_id} logged. Fix script ready.")

        return {
            "reply": (
                f"**{severity} severity anomaly detected.**\n"
                f"Type: {detected} | Affected: {affected} accounts | Impact: ${impact:,.2f}\n"
                f"An auto-fix script has been generated and is pending **GuardianAgent** approval."
            ),
            "workspace_data": {
                "anomaly_id": anomaly_id,
                "severity": severity,
                "type": detected,
                "root_cause": self._root_cause(detected),
                "affected_users": affected,
                "financial_impact": impact,
                "fix_script": fix_sql,
                "status": "open",
            },
        }

    def _root_cause(self, anomaly_type: str) -> str:
        causes = {
            "DuplicateCharge": "Idempotency key collision in payment gateway retry",
            "BoundaryError": "Off-by-one error in prorated daily charge calc",
            "TimezoneIssue": "UTC/local mismatch in rollover batch job",
        }
        return causes.get(anomaly_type, "Unknown")

    def _generate_fix(self, anomaly_type: str) -> str:
        if anomaly_type == "DuplicateCharge":
            return """BEGIN TRANSACTION;
-- Identify duplicates
SELECT account_id, charge_id, COUNT(*) as cnt
FROM billing.charges
WHERE cycle='2026-03' AND charge_type='recurring'
GROUP BY account_id, charge_id
HAVING COUNT(*) > 1;

-- Refund duplicates
INSERT INTO billing.refunds (account_id, amount, reason)
SELECT account_id, amount, 'DuplicateCharge-DTEC-0423'
FROM billing.duplicates WHERE cycle='2026-03';

-- Update invoices
UPDATE billing.invoices SET status='corrected'
WHERE cycle='2026-03' AND account_id IN (
  SELECT account_id FROM billing.duplicates
);
COMMIT;"""
        elif anomaly_type == "BoundaryError":
            return """BEGIN TRANSACTION;
UPDATE billing.charges SET amount = amount - daily_rate
WHERE cycle='2026-03' AND charge_type='prorated' AND day_count > actual_days;
COMMIT;"""
        else:
            return """BEGIN TRANSACTION;
UPDATE billing.charges SET charge_date = charge_date - INTERVAL '1 day'
WHERE cycle='2026-03' AND batch_id IN (
  SELECT batch_id FROM billing.batches WHERE timezone='UTC+8' AND processed_as='UTC'
);
COMMIT;"""
