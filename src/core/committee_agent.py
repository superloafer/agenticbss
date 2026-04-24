"""
VAC Committee Agent Base Class
所有专业委员会 Agent 的抽象基类，定义标准接口与行为
"""

import asyncio
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable

from .message_bus import MessageBus, Message, MessageType, Priority


@dataclass
class AgentProfile:
    """Agent 档案"""
    agent_id: str
    name: str
    title: str
    role: str
    description: str
    authority_level: int = 3
    has_veto_power: bool = False
    capabilities: List[str] = field(default_factory=list)
    expertise_domains: List[str] = field(default_factory=list)
    decision_weights: Dict[str, float] = field(default_factory=dict)
    historical_accuracy: float = 0.80
    base_weight: float = 0.20
    competitive_mandate: str = ""
    special_power: Optional[str] = None
    personality: Dict[str, str] = field(default_factory=dict)


@dataclass
class AnalysisReport:
    """分析报告结构"""
    agent_id: str
    topic: str
    findings: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[Dict[str, Any]] = field(default_factory=list)
    risks: List[Dict[str, Any]] = field(default_factory=list)
    competitive_intelligence: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.5
    estimated_effort: str = ""
    estimated_impact: str = ""
    dissenting_views: List[str] = field(default_factory=list)


class CommitteeAgent(ABC):
    """
    委员会 Agent 基类
    每个具体 Agent 继承此类，实现领域专属的分析逻辑
    """
    
    def __init__(self, profile: AgentProfile, message_bus: MessageBus):
        self.profile = profile
        self.message_bus = message_bus
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._memory: List[Dict[str, Any]] = []  # 工作记忆
        self._current_tasks: Dict[str, Dict[str, Any]] = {}
        self._analysis_callbacks: Dict[str, Callable] = {}
    
    async def start(self):
        """启动 Agent 消息循环"""
        self._running = True
        self._task = asyncio.create_task(self._message_loop())
        print(f"[{self.profile.agent_id}] Agent started: {self.profile.name}")
    
    async def stop(self):
        """停止 Agent"""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        print(f"[{self.profile.agent_id}] Agent stopped: {self.profile.name}")
    
    async def _message_loop(self):
        """消息接收主循环"""
        while self._running:
            try:
                message = await self.message_bus.receive(self.profile.agent_id, timeout=1.0)
                if message:
                    await self._handle_message(message)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"[{self.profile.agent_id}] Message handling error: {e}")
    
    async def _handle_message(self, message: Message):
        """消息分发处理"""
        print(f"[{self.profile.agent_id}] Received: {message.summary()}")
        
        if message.message_type == MessageType.TASK:
            await self._handle_task(message)
        elif message.message_type == MessageType.PROPOSAL:
            await self._handle_proposal(message)
        elif message.message_type == MessageType.REVIEW:
            await self._handle_review_request(message)
        elif message.message_type == MessageType.OBJECTION:
            await self._handle_objection(message)
        elif message.message_type == MessageType.STRATEGY:
            await self._handle_strategy(message)
        elif message.message_type == MessageType.EMERGENCY:
            await self._handle_emergency(message)
        elif message.message_type == MessageType.DECISION:
            await self._handle_decision(message)
        elif message.message_type == MessageType.EXECUTE:
            await self._handle_execute(message)
        else:
            await self._handle_custom(message)
    
    async def _handle_task(self, message: Message):
        """处理任务分派"""
        task_id = message.content.get("task_id", str(uuid.uuid4()))
        self._current_tasks[task_id] = {
            "task": message.content,
            "received_at": datetime.utcnow(),
            "status": "processing"
        }
        
        # 执行领域分析
        report = await self.analyze(message.topic, message.content)
        
        # 发送分析报告给 CEO
        response = Message(
            thread_id=message.thread_id,
            sender=self.profile.agent_id,
            recipient="ceo",
            message_type=MessageType.ANALYSIS,
            priority=Priority.NORMAL,
            topic=f"Analysis: {message.topic}",
            content={
                "task_id": task_id,
                "report": report.__dict__,
                "agent_profile": {
                    "name": self.profile.name,
                    "role": self.profile.role,
                    "historical_accuracy": self.profile.historical_accuracy,
                }
            },
            confidence=report.confidence,
            requires_response=False,
        )
        await self.message_bus.send(response)
        self._current_tasks[task_id]["status"] = "completed"
    
    async def _handle_proposal(self, message: Message):
        """处理方案提案（评审请求）"""
        review = await self.review_proposal(message.topic, message.content)
        response = Message(
            thread_id=message.thread_id,
            sender=self.profile.agent_id,
            recipient=message.sender,
            message_type=MessageType.REVIEW,
            priority=Priority.NORMAL,
            topic=f"Review: {message.topic}",
            content=review,
            confidence=review.get("confidence", 0.5),
            requires_response=False,
        )
        await self.message_bus.send(response)
    
    async def _handle_review_request(self, message: Message):
        """处理评审请求"""
        await self._handle_proposal(message)
    
    async def _handle_objection(self, message: Message):
        """处理异议（可回应或忽略）"""
        # 默认：发送回应表明已收到
        response = Message(
            thread_id=message.thread_id,
            sender=self.profile.agent_id,
            recipient=message.sender,
            message_type=MessageType.REVIEW,
            priority=Priority.HIGH,
            topic=f"Acknowledgment: {message.topic}",
            content={"status": "acknowledged", "note": "Will consider in revised proposal"},
            confidence=0.5,
            requires_response=False,
        )
        await self.message_bus.send(response)
    
    async def _handle_strategy(self, message: Message):
        """处理战略通知"""
        # 存储到工作记忆
        self._memory.append({
            "type": "strategy",
            "content": message.content,
            "timestamp": datetime.utcnow()
        })
    
    async def _handle_emergency(self, message: Message):
        """处理紧急消息"""
        # 紧急模式下，立即进行分析
        report = await self.analyze(message.topic, message.content, emergency=True)
        response = Message(
            thread_id=message.thread_id,
            sender=self.profile.agent_id,
            recipient="ceo",
            message_type=MessageType.ANALYSIS,
            priority=Priority.CRITICAL,
            topic=f"[EMERGENCY] Analysis: {message.topic}",
            content={
                "emergency": True,
                "report": report.__dict__,
            },
            confidence=report.confidence,
            requires_response=True,
        )
        await self.message_bus.send(response)
    
    async def _handle_decision(self, message: Message):
        """处理最终决策通知"""
        decision = message.content.get("decision", {})
        print(f"[{self.profile.agent_id}] Final decision received: {decision.get('decision', 'N/A')} "
              f"(mode={decision.get('mode', 'unknown')})")
    
    async def _handle_execute(self, message: Message):
        """处理执行指令"""
        action = message.content.get("action", "N/A")
        action_items = message.content.get("action_items", [])
        print(f"[{self.profile.agent_id}] Execute instruction received: {action}")
        if action_items:
            print(f"[{self.profile.agent_id}] Action items: {len(action_items)}")
    
    async def _handle_custom(self, message: Message):
        """处理自定义消息（子类可覆盖）"""
        pass
    
    # ============ 抽象接口：子类必须实现 ============
    
    @abstractmethod
    async def analyze(self, topic: str, context: Dict[str, Any], emergency: bool = False) -> AnalysisReport:
        """
        核心分析方法
        每个 Agent 必须实现其领域专属的分析逻辑
        """
        pass
    
    @abstractmethod
    async def review_proposal(self, topic: str, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        评审提案
        对其他 Agent 的提案进行跨领域评审
        """
        pass
    
    # ============ 辅助方法 ============
    
    def generate_competitive_intelligence(self, domain: str) -> Dict[str, Any]:
        """
        生成竞对情报段落（各 Agent 必须调用）
        """
        return {
            "direct_competitor": "待填充",
            "their_likely_approach": "待填充",
            "our_differentiation": "待填充",
            "moat_building": "待填充",
            "window_of_opportunity_months": 6,
            "if_we_dont": "待填充",
            "domain": domain,
            "agent_mandate": self.profile.competitive_mandate,
        }
    
    async def send_objection(self, target_proposal_id: str, reason: str, evidence: List[Dict] = None):
        """发送异议"""
        msg = Message(
            sender=self.profile.agent_id,
            recipient="broadcast",
            message_type=MessageType.OBJECTION,
            priority=Priority.HIGH,
            topic=f"Objection to {target_proposal_id}",
            content={
                "target_proposal_id": target_proposal_id,
                "objection_reason": reason,
                "suggested_alternative": "",
            },
            evidence=evidence or [],
            confidence=0.8,
            requires_response=True,
        )
        await self.message_bus.send(msg)
    
    def get_status(self) -> Dict[str, Any]:
        """获取 Agent 状态"""
        return {
            "agent_id": self.profile.agent_id,
            "name": self.profile.name,
            "running": self._running,
            "current_tasks": len(self._current_tasks),
            "memory_size": len(self._memory),
            "historical_accuracy": self.profile.historical_accuracy,
        }
