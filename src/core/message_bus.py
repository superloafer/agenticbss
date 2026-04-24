"""
VAC Message Bus - Agent 通信基础设施
基于异步消息队列，支持广播、点对点、优先级路由
"""

import asyncio
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Set
from collections import defaultdict
import heapq


class MessageType(Enum):
    STRATEGY = "STR"      # 战略目标下发
    TASK = "TSK"          # 任务分派
    ANALYSIS = "ANA"      # 分析报告
    PROPOSAL = "PROP"     # 方案提案
    REVIEW = "REV"        # 评审意见
    OBJECTION = "OBJ"     # 异议/反对
    CONSENSUS = "CON"     # 共识达成
    ARBITRATION = "ARB"   # 仲裁决定
    DECISION = "DEC"      # 最终决策
    EXECUTE = "EXE"       # 执行指令
    HEARTBEAT = "HBT"     # 心跳
    EMERGENCY = "EMG"     # 紧急消息


class Priority(Enum):
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4
    BACKGROUND = 5


@dataclass
class Message:
    """VAC 标准消息结构"""
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    thread_id: str = ""
    
    # Header
    sender: str = ""           # 发送方 Agent ID
    recipient: str = ""        # 接收方 Agent ID 或 "broadcast" / "ceo"
    message_type: MessageType = MessageType.ANALYSIS
    priority: Priority = Priority.NORMAL
    
    # Body
    topic: str = ""
    content: Dict[str, Any] = field(default_factory=dict)
    evidence: List[Dict[str, Any]] = field(default_factory=list)
    confidence: float = 0.5    # 0.0 - 1.0
    
    # Footer
    requires_response: bool = False
    deadline: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.thread_id:
            self.thread_id = self.message_id
    
    @property
    def is_broadcast(self) -> bool:
        return self.recipient == "broadcast"
    
    @property
    def is_to_ceo(self) -> bool:
        return self.recipient == "ceo"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "timestamp": self.timestamp.isoformat(),
            "thread_id": self.thread_id,
            "sender": self.sender,
            "recipient": self.recipient,
            "message_type": self.message_type.value,
            "priority": self.priority.value,
            "topic": self.topic,
            "content": self.content,
            "evidence": self.evidence,
            "confidence": self.confidence,
            "requires_response": self.requires_response,
            "deadline": self.deadline.isoformat() if self.deadline else None,
        }
    
    def summary(self) -> str:
        return (f"[{self.message_type.value}] {self.sender} -> {self.recipient} | "
                f"{self.topic} | P{self.priority.value} | conf={self.confidence:.2f}")


class MessageBus:
    """
    VAC 消息总线
    - 支持优先级队列
    - 支持订阅/广播模式
    - CEO 拥有全量可见性
    - 支持消息追踪与审计
    """
    
    def __init__(self):
        self._queues: Dict[str, asyncio.PriorityQueue] = defaultdict(asyncio.PriorityQueue)
        self._subscribers: Dict[str, Set[Callable]] = defaultdict(set)
        self._message_log: List[Message] = []
        self._lock = asyncio.Lock()
        self._ceo_id = "ceo"
        self._running = False
        self._dispatcher_task: Optional[asyncio.Task] = None
    
    async def start(self):
        """启动消息总线分发器"""
        self._running = True
        self._dispatcher_task = asyncio.create_task(self._dispatch_loop())
    
    async def stop(self):
        """停止消息总线"""
        self._running = False
        if self._dispatcher_task:
            self._dispatcher_task.cancel()
            try:
                await self._dispatcher_task
            except asyncio.CancelledError:
                pass
    
    async def send(self, message: Message) -> None:
        """发送消息到总线"""
        async with self._lock:
            self._message_log.append(message)
        
        # 优先级队列：数值越小优先级越高
        priority_key = (message.priority.value, message.timestamp.timestamp())
        
        if message.is_broadcast:
            # 广播到所有订阅者
            for agent_id, queue in self._queues.items():
                await queue.put((priority_key, message))
        else:
            # 点对点发送
            target = message.recipient
            await self._queues[target].put((priority_key, message))
            
            # CEO 始终拥有副本（全量可见性）
            if message.sender != self._ceo_id and target != self._ceo_id:
                ceo_copy = Message(
                    thread_id=message.thread_id,
                    sender=message.sender,
                    recipient="ceo",
                    message_type=message.message_type,
                    priority=message.priority,
                    topic=f"[COPY] {message.topic}",
                    content=message.content,
                    evidence=message.evidence,
                    confidence=message.confidence,
                    requires_response=False,
                    metadata={"original_recipient": target, **message.metadata}
                )
                await self._queues[self._ceo_id].put((priority_key, ceo_copy))
    
    async def receive(self, agent_id: str, timeout: Optional[float] = None) -> Optional[Message]:
        """Agent 接收消息"""
        queue = self._queues[agent_id]
        try:
            _, message = await asyncio.wait_for(queue.get(), timeout=timeout)
            return message
        except asyncio.TimeoutError:
            return None
    
    async def subscribe(self, agent_id: str, callback: Callable[[Message], None]) -> None:
        """订阅消息（回调模式）"""
        self._subscribers[agent_id].add(callback)
    
    async def unsubscribe(self, agent_id: str, callback: Callable[[Message], None]) -> None:
        """取消订阅"""
        self._subscribers[agent_id].discard(callback)
    
    async def _dispatch_loop(self) -> None:
        """后台分发循环（回调模式）"""
        while self._running:
            try:
                # 检查所有队列
                for agent_id, callbacks in self._subscribers.items():
                    queue = self._queues[agent_id]
                    if not queue.empty():
                        _, message = queue.get_nowait()
                        for callback in callbacks:
                            try:
                                if asyncio.iscoroutinefunction(callback):
                                    asyncio.create_task(callback(message))
                                else:
                                    callback(message)
                            except Exception as e:
                                print(f"[MessageBus] Callback error for {agent_id}: {e}")
                await asyncio.sleep(0.1)
            except Exception as e:
                print(f"[MessageBus] Dispatch error: {e}")
    
    def get_message_history(self, thread_id: Optional[str] = None) -> List[Message]:
        """获取消息历史"""
        if thread_id:
            return [m for m in self._message_log if m.thread_id == thread_id]
        return self._message_log.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """获取总线统计"""
        return {
            "total_messages": len(self._message_log),
            "queues": {k: v.qsize() for k, v in self._queues.items()},
            "subscribers": {k: len(v) for k, v in self._subscribers.items()},
        }
