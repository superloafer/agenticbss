"""
Agentic BSS -- Base Agent with ReAct loop
Observable reasoning chain with database persistence.
"""

import random
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod

from backend.database import log_audit


class ThinkingStep:
    def __init__(self, step_type: str, label: str, content: str):
        self.step_type = step_type      # understand | plan | retrieve | analyze | decide | execute | verify
        self.label = label
        self.content = content
        self.timestamp = datetime.utcnow().isoformat()

    def to_dict(self) -> Dict[str, str]:
        return {
            "type": self.step_type,
            "label": self.label,
            "content": self.content,
            "timestamp": self.timestamp,
        }


class AgentContext:
    def __init__(self, query: str, session_id: str = ""):
        self.query = query
        self.session_id = session_id or str(uuid.uuid4())[:8]
        self.memory: Dict[str, Any] = {}
        self.steps: List[ThinkingStep] = []

    def think(self, step_type: str, label: str, content: str):
        step = ThinkingStep(step_type, label, content)
        self.steps.append(step)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "session_id": self.session_id,
            "steps": [s.to_dict() for s in self.steps],
            "memory": self.memory,
        }


class BaseAgent(ABC):
    """All BSS agents inherit from BaseAgent."""

    def __init__(self, agent_id: str, name: str, role: str):
        self.agent_id = agent_id
        self.name = name
        self.role = role
        self.status = "ready"
        self.last_activity: Optional[str] = None
        self.capabilities: List[str] = []

    @abstractmethod
    def process(self, ctx: AgentContext) -> Dict[str, Any]:
        """Execute agent logic and return workspace data."""
        pass

    def run(self, query: str, session_id: str = "") -> Dict[str, Any]:
        self.status = "busy"
        self.last_activity = datetime.utcnow().isoformat()
        log_audit(self.name, "START", f"Session {session_id}: {query[:60]}")

        ctx = AgentContext(query, session_id)
        ctx.think("understand", "UNDERSTAND", f"Received query: {query}")

        try:
            result = self.process(ctx)
            result["agent_name"] = self.name
            result["thinking_steps"] = [s.to_dict() for s in ctx.steps]
            result["session_id"] = ctx.session_id
            self.status = "ready"
            log_audit(self.name, "COMPLETE", f"Session {ctx.session_id}")
            return result
        except Exception as e:
            self.status = "ready"
            log_audit(self.name, "ERROR", str(e), severity="error")
            return {
                "agent_name": self.name,
                "thinking_steps": [s.to_dict() for s in ctx.steps],
                "session_id": ctx.session_id,
                "error": str(e),
                "workspace_data": {},
            }

    def status_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "role": self.role,
            "status": self.status,
            "last_activity": self.last_activity,
            "capabilities": self.capabilities,
        }
