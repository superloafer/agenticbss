"""
Agentic BSS v0.3 Database Layer
SQLite-based persistent storage for eTOM-aligned multi-view BSS platform.
"""

import sqlite3
import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "database" / "agenticbss.db"


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    cursor = conn.cursor()

    cursor.executescript("""
    -- Users & RBAC
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL,
        display_name TEXT NOT NULL,
        views TEXT,
        last_login TEXT,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS roles (
        id TEXT PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        description TEXT,
        permissions_json TEXT
    );

    -- Customer 360
    CREATE TABLE IF NOT EXISTS customers (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        segment TEXT NOT NULL,
        lifetime_value REAL DEFAULT 0,
        churn_risk REAL DEFAULT 0,
        satisfaction REAL DEFAULT 0,
        active_services INTEGER DEFAULT 0,
        open_cases INTEGER DEFAULT 0,
        last_interaction TEXT,
        created_at TEXT NOT NULL
    );

    -- Case Management (Care Console)
    CREATE TABLE IF NOT EXISTS cases (
        id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        case_type TEXT NOT NULL,
        priority TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'open',
        subject TEXT NOT NULL,
        description TEXT,
        sla_deadline TEXT,
        assigned_agent TEXT,
        ai_suggestions TEXT,
        created_at TEXT NOT NULL,
        resolved_at TEXT
    );

    -- Offers / Product Catalog
    CREATE TABLE IF NOT EXISTS offers (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        data_gb INTEGER NOT NULL,
        contract_months INTEGER NOT NULL,
        segment TEXT NOT NULL,
        status TEXT DEFAULT 'draft',
        arpu_projected REAL,
        satisfaction_projected REAL,
        churn_risk_projected REAL,
        validation_status TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        metadata TEXT
    );

    -- Orders (E2E: Order-to-Payment)
    CREATE TABLE IF NOT EXISTS orders (
        id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        offer_id TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'received',
        feasibility_status TEXT,
        credit_status TEXT,
        provisioning_status TEXT,
        billing_status TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );

    -- Incidents / Anomalies (E2E: Problem-to-Solution)
    CREATE TABLE IF NOT EXISTS incidents (
        id TEXT PRIMARY KEY,
        severity TEXT NOT NULL,
        incident_type TEXT NOT NULL,
        root_cause TEXT NOT NULL,
        affected_service TEXT,
        affected_customers INTEGER DEFAULT 0,
        status TEXT DEFAULT 'open',
        fix_script TEXT,
        approved_by TEXT,
        assigned_agent TEXT,
        sla_breach_risk REAL,
        created_at TEXT NOT NULL,
        resolved_at TEXT
    );

    -- Usage Events (E2E: Usage-to-Payment)
    CREATE TABLE IF NOT EXISTS usage_events (
        id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        service_id TEXT NOT NULL,
        usage_mb INTEGER NOT NULL,
        rated_amount REAL,
        event_time TEXT NOT NULL,
        rated_at TEXT
    );

    -- Strategies
    CREATE TABLE IF NOT EXISTS strategies (
        id TEXT PRIMARY KEY,
        competitor_name TEXT NOT NULL,
        competitor_price REAL NOT NULL,
        competitor_data_gb INTEGER NOT NULL,
        recommended_strategy TEXT NOT NULL,
        projected_revenue_impact REAL,
        strategies_json TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    -- Workflows
    CREATE TABLE IF NOT EXISTS workflows (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        definition_json TEXT NOT NULL,
        current_state TEXT NOT NULL,
        status TEXT DEFAULT 'running',
        context_json TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        completed_at TEXT
    );

    CREATE TABLE IF NOT EXISTS workflow_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        workflow_id TEXT NOT NULL,
        from_state TEXT,
        to_state TEXT NOT NULL,
        action TEXT,
        actor TEXT,
        timestamp TEXT NOT NULL,
        context_json TEXT
    );

    -- Audit Logs
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        agent TEXT NOT NULL,
        action TEXT NOT NULL,
        detail TEXT,
        severity TEXT DEFAULT 'info'
    );

    -- Conversations
    CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        agent_name TEXT,
        metadata TEXT,
        created_at TEXT NOT NULL
    );

    -- Policy Rules (Guardian)
    CREATE TABLE IF NOT EXISTS policy_rules (
        id TEXT PRIMARY KEY,
        agent_id TEXT NOT NULL,
        action_type TEXT NOT NULL,
        tier INTEGER DEFAULT 1,
        auto_approve INTEGER DEFAULT 0,
        requires_dual_approval INTEGER DEFAULT 0,
        max_amount REAL,
        description TEXT
    );

    -- Approval Queue
    CREATE TABLE IF NOT EXISTS approval_queue (
        id TEXT PRIMARY KEY,
        request_type TEXT NOT NULL,
        agent_name TEXT NOT NULL,
        target_id TEXT NOT NULL,
        risk_score REAL DEFAULT 0,
        tier INTEGER DEFAULT 1,
        details_json TEXT,
        requested_at TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        approved_by TEXT,
        approved_at TEXT,
        reason TEXT
    );
    """)
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------

def insert(table: str, record: Dict[str, Any]) -> str:
    auto_id_tables = {"conversations", "workflow_history", "audit_logs", "approval_queue"}
    if table not in auto_id_tables:
        record_id = record.get("id", str(uuid.uuid4())[:8].upper())
        record["id"] = record_id
    else:
        record_id = record.get("id", "")

    now = datetime.utcnow().isoformat()
    if "created_at" not in record:
        record["created_at"] = now
    if "updated_at" not in record and table in ("offers", "workflows", "orders"):
        record["updated_at"] = now

    cols = ", ".join(record.keys())
    placeholders = ", ".join(["?"] * len(record))
    sql = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"

    conn = get_conn()
    cur = conn.execute(sql, list(record.values()))
    if table in auto_id_tables and not record_id:
        record_id = str(cur.lastrowid)
    conn.commit()
    conn.close()
    return record_id


def fetch_one(table: str, record_id: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (record_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def fetch_all(table: str, order_by: str = "created_at DESC", limit: int = 100) -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute(f"SELECT * FROM {table} ORDER BY {order_by} LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def fetch_where(table: str, where: str, params: tuple, order_by: str = "created_at DESC", limit: int = 100) -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute(f"SELECT * FROM {table} WHERE {where} ORDER BY {order_by} LIMIT ?", params + (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update(table: str, record_id: str, changes: Dict[str, Any]) -> bool:
    if not changes:
        return False
    if "updated_at" not in changes and table in ("offers", "workflows", "orders"):
        changes["updated_at"] = datetime.utcnow().isoformat()
    sets = ", ".join([f"{k} = ?" for k in changes])
    sql = f"UPDATE {table} SET {sets} WHERE id = ?"
    conn = get_conn()
    cur = conn.execute(sql, list(changes.values()) + [record_id])
    conn.commit()
    conn.close()
    return cur.rowcount > 0


def count_where(table: str, where: str, params: tuple) -> int:
    conn = get_conn()
    row = conn.execute(f"SELECT COUNT(*) as cnt FROM {table} WHERE {where}", params).fetchone()
    conn.close()
    return row["cnt"] if row else 0


def log_audit(agent: str, action: str, detail: str = "", severity: str = "info") -> None:
    conn = get_conn()
    conn.execute(
        "INSERT INTO audit_logs (timestamp, agent, action, detail, severity) VALUES (?, ?, ?, ?, ?)",
        (datetime.utcnow().isoformat(), agent, action, detail, severity),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Seed data
# ---------------------------------------------------------------------------

def seed_demo_data() -> None:
    """Populate demo customers, cases, and policy rules."""
    conn = get_conn()
    cur = conn.cursor()

    # Seed customers if empty
    cnt = cur.execute("SELECT COUNT(*) as c FROM customers").fetchone()["c"]
    if cnt == 0:
        customers = [
            ("CUST001", "Alice Johnson", "Premium", 12400.0, 0.12, 8.5, 3, 0, None, datetime.utcnow().isoformat()),
            ("CUST002", "Bob Smith", "Mass Market", 3200.0, 0.45, 6.2, 1, 1, datetime.utcnow().isoformat(), datetime.utcnow().isoformat()),
            ("CUST003", "Carol White", "SME", 8500.0, 0.22, 7.8, 2, 0, None, datetime.utcnow().isoformat()),
            ("CUST004", "David Lee", "Premium", 15600.0, 0.08, 9.1, 4, 0, None, datetime.utcnow().isoformat()),
            ("CUST005", "Eva Brown", "Mass Market", 1800.0, 0.68, 5.1, 1, 2, datetime.utcnow().isoformat(), datetime.utcnow().isoformat()),
        ]
        cur.executemany(
            "INSERT INTO customers (id, name, segment, lifetime_value, churn_risk, satisfaction, active_services, open_cases, last_interaction, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            customers,
        )

    # Seed cases if empty
    cnt2 = cur.execute("SELECT COUNT(*) as c FROM cases").fetchone()["c"]
    if cnt2 == 0:
        cases = [
            ("CASE001", "CUST002", "billing_inquiry", "high", "open", "Duplicate charge on March bill", "Customer reports being charged twice for premium plan.", (datetime.utcnow() + timedelta(hours=4)).isoformat(), None, None, datetime.utcnow().isoformat(), None),
            ("CASE002", "CUST005", "technical_issue", "medium", "in_progress", "5G speed degradation", "Speedtest showing 50Mbps instead of contracted 300Mbps.", (datetime.utcnow() + timedelta(hours=8)).isoformat(), "TroubleResolutionAgent", None, datetime.utcnow().isoformat(), None),
            ("CASE003", "CUST003", "sales_inquiry", "low", "open", "Family plan upgrade options", "Interested in upgrading to family plan with 4 lines.", (datetime.utcnow() + timedelta(hours=24)).isoformat(), None, None, datetime.utcnow().isoformat(), None),
        ]
        cur.executemany(
            "INSERT INTO cases (id, customer_id, case_type, priority, status, subject, description, sla_deadline, assigned_agent, ai_suggestions, created_at, resolved_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            cases,
        )

    # Seed policy rules if empty
    cnt3 = cur.execute("SELECT COUNT(*) as c FROM policy_rules").fetchone()["c"]
    if cnt3 == 0:
        rules = [
            ("POL001", "GreeterAgent", "route_intent", 1, 1, 0, None, "Auto-route customer intent to specialist agent"),
            ("POL002", "SalesAssistAgent", "generate_quote", 2, 1, 0, 5000.0, "Auto-approve quotes under $5,000"),
            ("POL003", "SalesAssistAgent", "apply_discount", 3, 0, 0, 1000.0, "Require approval for discounts over $1,000"),
            ("POL004", "BillingSupportAgent", "issue_credit", 3, 0, 0, 500.0, "Require approval for credits over $500"),
            ("POL005", "BillingSupportAgent", "issue_credit", 4, 0, 1, 2000.0, "Require dual approval for credits over $2,000"),
            ("POL006", "OrderOrchestratorAgent", "activate_service", 3, 0, 0, None, "Require approval before service activation"),
            ("POL007", "TroubleResolutionAgent", "execute_fix", 3, 0, 0, None, "Require approval for automated remediation scripts"),
            ("POL008", "TroubleResolutionAgent", "execute_fix", 4, 0, 1, None, "Require dual approval for fixes affecting >1000 customers"),
        ]
        cur.executemany(
            "INSERT INTO policy_rules (id, agent_id, action_type, tier, auto_approve, requires_dual_approval, max_amount, description) VALUES (?,?,?,?,?,?,?,?)",
            rules,
        )

    conn.commit()
    conn.close()
