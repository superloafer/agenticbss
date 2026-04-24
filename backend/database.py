"""
Agentic BSS Database Layer
SQLite-based persistent storage for offers, anomalies, workflows, audit logs.
Zero external ORM dependency -- uses stdlib sqlite3.
"""

import sqlite3
import json
import uuid
from datetime import datetime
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

    CREATE TABLE IF NOT EXISTS anomalies (
        id TEXT PRIMARY KEY,
        severity TEXT NOT NULL,
        type TEXT NOT NULL,
        root_cause TEXT NOT NULL,
        affected_users INTEGER NOT NULL,
        financial_impact REAL NOT NULL,
        status TEXT DEFAULT 'open',
        fix_script TEXT,
        approved_by TEXT,
        approved_at TEXT,
        cycle TEXT NOT NULL,
        created_at TEXT NOT NULL,
        metadata TEXT
    );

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

    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        agent TEXT NOT NULL,
        action TEXT NOT NULL,
        detail TEXT,
        severity TEXT DEFAULT 'info'
    );

    CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        agent_name TEXT,
        metadata TEXT,
        created_at TEXT NOT NULL
    );
    """)
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------

def insert(table: str, record: Dict[str, Any]) -> str:
    # Tables with INTEGER PRIMARY KEY AUTOINCREMENT should not get a string id injected
    auto_id_tables = {"conversations", "workflow_history", "audit_logs"}
    if table not in auto_id_tables:
        record_id = record.get("id", str(uuid.uuid4())[:8].upper())
        record["id"] = record_id
    else:
        record_id = record.get("id", "")

    now = datetime.utcnow().isoformat()
    if "created_at" not in record:
        record["created_at"] = now
    # Only add updated_at if the caller did not supply it AND we guess the table supports it
    if "updated_at" not in record and table in ("offers", "workflows"):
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


def fetch_all(table: str, order_by: str = "created_at DESC") -> List[Dict[str, Any]]:
    conn = get_conn()
    rows = conn.execute(f"SELECT * FROM {table} ORDER BY {order_by}").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update(table: str, record_id: str, changes: Dict[str, Any]) -> bool:
    if not changes:
        return False
    changes["updated_at"] = datetime.utcnow().isoformat()
    sets = ", ".join([f"{k} = ?" for k in changes])
    sql = f"UPDATE {table} SET {sets} WHERE id = ?"
    conn = get_conn()
    cur = conn.execute(sql, list(changes.values()) + [record_id])
    conn.commit()
    conn.close()
    return cur.rowcount > 0


def log_audit(agent: str, action: str, detail: str = "", severity: str = "info") -> None:
    conn = get_conn()
    conn.execute(
        "INSERT INTO audit_logs (timestamp, agent, action, detail, severity) VALUES (?, ?, ?, ?, ?)",
        (datetime.utcnow().isoformat(), agent, action, detail, severity),
    )
    conn.commit()
    conn.close()
