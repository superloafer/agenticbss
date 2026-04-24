"""
Agentic BSS -- Lightweight BPM / Workflow Engine
State-machine based process orchestration with human approval gates.
"""

import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
from enum import Enum

from backend.database import get_conn, insert, fetch_one, update, log_audit


class WorkflowStatus(str, Enum):
    RUNNING = "running"
    WAITING = "waiting"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Transition:
    def __init__(
        self,
        name: str,
        from_state: str,
        to_state: str,
        guard: Optional[Callable[[Dict], bool]] = None,
        action: Optional[Callable[[Dict], None]] = None,
        requires_approval: bool = False,
        approver_role: Optional[str] = None,
    ):
        self.name = name
        self.from_state = from_state
        self.to_state = to_state
        self.guard = guard
        self.action = action
        self.requires_approval = requires_approval
        self.approver_role = approver_role


class WorkflowDefinition:
    def __init__(self, name: str, initial_state: str):
        self.name = name
        self.initial_state = initial_state
        self.transitions: List[Transition] = []

    def add_transition(self, t: Transition) -> "WorkflowDefinition":
        self.transitions.append(t)
        return self

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "initial_state": self.initial_state,
            "transitions": [
                {
                    "name": t.name,
                    "from": t.from_state,
                    "to": t.to_state,
                    "requires_approval": t.requires_approval,
                    "approver_role": t.approver_role,
                }
                for t in self.transitions
            ],
        }


class WorkflowInstance:
    def __init__(self, wf_id: str, definition: WorkflowDefinition, context: Dict[str, Any]):
        self.wf_id = wf_id
        self.definition = definition
        self.context = context
        self.current_state = definition.initial_state
        self.status = WorkflowStatus.RUNNING
        self.history: List[Dict] = []

    def get_available_actions(self) -> List[str]:
        actions = []
        for t in self.definition.transitions:
            if t.from_state == self.current_state:
                if t.guard is None or t.guard(self.context):
                    actions.append(t.name)
        return actions

    def transition(self, action_name: str, actor: str = "system") -> Dict[str, Any]:
        for t in self.definition.transitions:
            if t.from_state == self.current_state and t.name == action_name:
                if t.guard and not t.guard(self.context):
                    return {"ok": False, "error": f"Guard blocked transition {action_name}"}

                old_state = self.current_state
                self.current_state = t.to_state
                if t.action:
                    try:
                        t.action(self.context)
                    except Exception as e:
                        self.status = WorkflowStatus.FAILED
                        return {"ok": False, "error": str(e)}

                self._record_history(old_state, t.to_state, action_name, actor)

                if t.requires_approval:
                    self.status = WorkflowStatus.WAITING
                    log_audit("BPM", "AWAIT_APPROVAL", f"Workflow {self.wf_id} needs {t.approver_role} approval at {t.to_state}")
                    return {"ok": True, "state": self.current_state, "awaiting_approval": True, "approver_role": t.approver_role}

                self._check_terminal()
                return {"ok": True, "state": self.current_state}

        return {"ok": False, "error": f"No transition '{action_name}' from state '{self.current_state}'"}

    def approve(self, actor: str) -> Dict[str, Any]:
        if self.status != WorkflowStatus.WAITING:
            return {"ok": False, "error": "Not awaiting approval"}
        self.status = WorkflowStatus.RUNNING
        self._record_history(self.current_state, self.current_state, "APPROVE", actor)
        log_audit("BPM", "APPROVED", f"Workflow {self.wf_id} approved by {actor}")
        self._check_terminal()
        return {"ok": True, "state": self.current_state}

    def reject(self, actor: str, reason: str = "") -> Dict[str, Any]:
        if self.status != WorkflowStatus.WAITING:
            return {"ok": False, "error": "Not awaiting approval"}
        self.status = WorkflowStatus.CANCELLED
        self._record_history(self.current_state, self.current_state, "REJECT", actor, {"reason": reason})
        log_audit("BPM", "REJECTED", f"Workflow {self.wf_id} rejected by {actor}: {reason}")
        return {"ok": True, "state": self.current_state}

    def _record_history(self, from_s: str, to_s: str, action: str, actor: str, ctx: Optional[Dict] = None):
        entry = {
            "from": from_s,
            "to": to_s,
            "action": action,
            "actor": actor,
            "timestamp": datetime.utcnow().isoformat(),
            "context": ctx or {},
        }
        self.history.append(entry)
        conn = get_conn()
        conn.execute(
            """INSERT INTO workflow_history
               (workflow_id, from_state, to_state, action, actor, timestamp, context_json)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (self.wf_id, from_s, to_s, action, actor, entry["timestamp"], json.dumps(ctx or {})),
        )
        conn.commit()
        conn.close()

    def _check_terminal(self):
        outgoing = [t for t in self.definition.transitions if t.from_state == self.current_state]
        if not outgoing:
            self.status = WorkflowStatus.COMPLETED
            log_audit("BPM", "COMPLETED", f"Workflow {self.wf_id} reached terminal state {self.current_state}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.wf_id,
            "name": self.definition.name,
            "current_state": self.current_state,
            "status": self.status.value,
            "context": self.context,
            "available_actions": self.get_available_actions(),
            "history": self.history,
        }


# ---------------------------------------------------------------------------
# Pre-defined BSS Process Definitions
# ---------------------------------------------------------------------------

def build_offer_creation_wf() -> WorkflowDefinition:
    wd = WorkflowDefinition("OfferCreation", "INTENT_CAPTURED")
    wd.add_transition(Transition("validate", "INTENT_CAPTURED", "VALIDATING",
                                  action=lambda ctx: ctx.update({"validation_started": True})))
    wd.add_transition(Transition("simulate", "VALIDATING", "SIMULATING",
                                  guard=lambda ctx: ctx.get("validation_passed") is True))
    wd.add_transition(Transition("reject", "VALIDATING", "REJECTED"))
    wd.add_transition(Transition("submit_for_approval", "SIMULATING", "PENDING_APPROVAL",
                                  action=lambda ctx: ctx.update({"submitted": True}),
                                  requires_approval=True, approver_role="GuardianAgent"))
    wd.add_transition(Transition("publish", "PENDING_APPROVAL", "PUBLISHED",
                                  action=lambda ctx: ctx.update({"published": True})))
    wd.add_transition(Transition("rollback", "PENDING_APPROVAL", "ROLLED_BACK"))
    return wd


def build_anomaly_remediation_wf() -> WorkflowDefinition:
    wd = WorkflowDefinition("AnomalyRemediation", "DETECTED")
    wd.add_transition(Transition("analyze", "DETECTED", "ANALYZING"))
    wd.add_transition(Transition("generate_fix", "ANALYZING", "FIX_GENERATED"))
    wd.add_transition(Transition("submit_for_approval", "FIX_GENERATED", "PENDING_APPROVAL",
                                  requires_approval=True, approver_role="GuardianAgent"))
    wd.add_transition(Transition("execute", "PENDING_APPROVAL", "EXECUTED",
                                  action=lambda ctx: ctx.update({"executed": True})))
    wd.add_transition(Transition("escalate", "PENDING_APPROVAL", "ESCALATED"))
    wd.add_transition(Transition("close", "EXECUTED", "CLOSED"))
    return wd


class WorkflowEngine:
    def __init__(self):
        self._registry: Dict[str, WorkflowDefinition] = {}
        self._instances: Dict[str, WorkflowInstance] = {}

    def register(self, wd: WorkflowDefinition):
        self._registry[wd.name] = wd

    def start(self, wf_name: str, context: Dict[str, Any] = None) -> WorkflowInstance:
        if wf_name not in self._registry:
            raise ValueError(f"Unknown workflow: {wf_name}")
        wf_id = f"WF_{uuid.uuid4().hex[:8].upper()}"
        inst = WorkflowInstance(wf_id, self._registry[wf_name], context or {})
        self._instances[wf_id] = inst
        insert("workflows", {
            "id": wf_id,
            "name": wf_name,
            "definition_json": json.dumps(self._registry[wf_name].to_dict()),
            "current_state": inst.current_state,
            "status": inst.status.value,
            "context_json": json.dumps(inst.context),
        })
        log_audit("BPM", "START", f"Workflow {wf_id} ({wf_name}) started")
        return inst

    def get(self, wf_id: str) -> Optional[WorkflowInstance]:
        return self._instances.get(wf_id)

    def list_instances(self) -> List[Dict]:
        conn = get_conn()
        rows = conn.execute("SELECT * FROM workflows ORDER BY created_at DESC").fetchall()
        conn.close()
        return [dict(r) for r in rows]


# Singleton engine
engine = WorkflowEngine()
engine.register(build_offer_creation_wf())
engine.register(build_anomaly_remediation_wf())
