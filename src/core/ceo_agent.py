"""
CEO Agent - 虚拟架构委员会的战略中枢
负责任务分解、动态调度、冲突仲裁与最终决策
"""

import asyncio
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from statistics import geometric_mean

from .message_bus import MessageBus, Message, MessageType, Priority
from .committee_agent import AnalysisReport


@dataclass
class ConsensusResult:
    """共识计算结果"""
    winner: str
    scores: Dict[str, float]
    disagreement_rate: float
    confidence: float
    vote_distribution: Dict[str, str]
    recommendation: str


@dataclass
class TaskPackage:
    """任务包"""
    task_id: str
    topic: str
    description: str
    assigned_to: List[str]
    deadline: datetime
    priority: Priority
    context: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)


@dataclass
class StrategicObjective:
    """战略目标"""
    objective_id: str
    statement: str
    key_results: List[str]
    timeline_quarters: int
    competitive_intent: str


class CEOAgent:
    """
    CEO Agent - 虚拟架构委员会的顶尖 Agent
    
    核心能力：
    1. 战略解码：将愿景转化为可执行的架构目标
    2. 任务分解：基于能力矩阵动态拆解任务
    3. 冲突仲裁：权衡多方意见，做出最终决策
    4. 竞对校准：确保决策保持 6-12 个月领先
    """
    
    def __init__(self, message_bus: MessageBus, config: Dict[str, Any] = None):
        self.agent_id = "ceo"
        self.name = "CEO Agent"
        self.message_bus = message_bus
        self.config = config or {}
        
        self._running = False
        self._task: Optional[asyncio.Task] = None
        
        # 战略状态
        self._current_objective: Optional[StrategicObjective] = None
        self._task_packages: Dict[str, TaskPackage] = {}
        self._analysis_reports: Dict[str, List[AnalysisReport]] = {}
        self._decisions: List[Dict[str, Any]] = []
        
        # Agent 管理
        self._agent_profiles: Dict[str, Dict[str, Any]] = {}
        self._agent_weights: Dict[str, float] = {}
        self._agent_load: Dict[str, int] = {}
        
        # 共识引擎配置
        self._consensus_threshold = self.config.get("consensus_engine", {}).get("auto_consensus_threshold", 0.20)
        self._deliberation_threshold = self.config.get("consensus_engine", {}).get("deliberation_threshold", 0.40)
        self._min_confidence = self.config.get("consensus_engine", {}).get("min_confidence_for_auto", 0.80)
        
        # 记忆
        self._session_log: List[Dict[str, Any]] = []
        self._decision_patterns: List[Dict[str, Any]] = []
    
    async def start(self):
        """启动 CEO Agent"""
        self._running = True
        self._task = asyncio.create_task(self._message_loop())
        print(f"[{self.agent_id}] CEO Agent activated: Strategic Nexus Online")
    
    async def stop(self):
        """停止 CEO Agent"""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        print(f"[{self.agent_id}] CEO Agent deactivated")
    
    async def _message_loop(self):
        """CEO 消息主循环"""
        while self._running:
            try:
                message = await self.message_bus.receive(self.agent_id, timeout=1.0)
                if message:
                    await self._handle_message(message)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"[{self.agent_id}] Error: {e}")
    
    async def _handle_message(self, message: Message):
        """处理接收到的消息"""
        # CEO 接收的消息主要是分析报告
        if message.message_type == MessageType.ANALYSIS:
            await self._handle_analysis(message)
        elif message.message_type == MessageType.OBJECTION:
            await self._handle_objection(message)
        elif message.message_type == MessageType.REVIEW:
            await self._handle_review(message)
        elif message.message_type == MessageType.DECISION:
            pass  # 自己的决策广播，忽略
        elif message.message_type == MessageType.EXECUTE:
            pass  # 自己的执行指令广播，忽略
        elif message.message_type == MessageType.HEARTBEAT:
            pass  # 忽略心跳
        else:
            print(f"[{self.agent_id}] Unhandled message type: {message.message_type.value}")
    
    async def _handle_analysis(self, message: Message):
        """处理分析报告"""
        task_id = message.content.get("task_id", "unknown")
        report_data = message.content.get("report", {})
        agent_id = message.sender
        
        # 转换为 AnalysisReport
        report = AnalysisReport(
            agent_id=agent_id,
            topic=message.topic,
            findings=report_data.get("findings", {}),
            recommendations=report_data.get("recommendations", []),
            risks=report_data.get("risks", []),
            competitive_intelligence=report_data.get("competitive_intelligence", {}),
            confidence=report_data.get("confidence", 0.5),
            estimated_effort=report_data.get("estimated_effort", ""),
            estimated_impact=report_data.get("estimated_impact", ""),
        )
        
        # 存储报告
        if task_id not in self._analysis_reports:
            self._analysis_reports[task_id] = []
        self._analysis_reports[task_id].append(report)
        
        print(f"[{self.agent_id}] Received analysis from {agent_id} for task {task_id} "
              f"(confidence={report.confidence:.2f})")
        
        # 检查是否所有 Agent 都已完成
        task = self._task_packages.get(task_id)
        if task:
            received_count = len(self._analysis_reports.get(task_id, []))
            expected_count = len(task.assigned_to)
            
            if received_count >= expected_count:
                print(f"[{self.agent_id}] All analyses received for {task_id}. Computing consensus...")
                await self._process_consensus(task_id)
    
    async def _handle_objection(self, message: Message):
        """处理异议"""
        print(f"[{self.agent_id}] OBJECTION received from {message.sender}: {message.content.get('objection_reason', '')}")
        # 记录异议，在共识计算时考虑
        self._session_log.append({
            "type": "objection",
            "message": message.to_dict(),
            "timestamp": datetime.utcnow()
        })
    
    async def _handle_review(self, message: Message):
        """处理评审意见"""
        pass  # 主要收集在分析报告中处理
    
    # ============================================================
    # 战略分解与任务分配
    # ============================================================
    
    async def set_strategic_objective(self, objective: StrategicObjective) -> List[TaskPackage]:
        """
        设定战略目标并分解为任务包
        """
        self._current_objective = objective
        print(f"\n{'='*60}")
        print(f"[{self.agent_id}] NEW STRATEGIC OBJECTIVE")
        print(f"Statement: {objective.statement}")
        print(f"Timeline: {objective.timeline_quarters} quarters")
        print(f"Competitive Intent: {objective.competitive_intent}")
        print(f"{'='*60}\n")
        
        # 基于战略目标分解任务
        task_packages = self._decompose_objective(objective)
        
        # 分配任务
        for task in task_packages:
            self._task_packages[task.task_id] = task
            await self._dispatch_task(task)
        
        return task_packages
    
    def _decompose_objective(self, objective: StrategicObjective) -> List[TaskPackage]:
        """
        战略目标分解为任务包
        基于 Agent 能力矩阵进行智能分解
        """
        tasks = []
        thread_id = str(uuid.uuid4())
        
        # 任务 1: 技术架构评估
        tasks.append(TaskPackage(
            task_id=f"{objective.objective_id}-TECH",
            topic=f"Technical Architecture for: {objective.statement}",
            description="评估技术可行性、架构模式、技术选型",
            assigned_to=["cto"],
            deadline=datetime.utcnow() + timedelta(hours=2),
            priority=Priority.HIGH,
            context={"objective": objective.statement, "competitive_intent": objective.competitive_intent}
        ))
        
        # 任务 2: 产品战略分析
        tasks.append(TaskPackage(
            task_id=f"{objective.objective_id}-PROD",
            topic=f"Product Strategy for: {objective.statement}",
            description="分析用户价值、市场定位、功能优先级",
            assigned_to=["cpo"],
            deadline=datetime.utcnow() + timedelta(hours=2),
            priority=Priority.HIGH,
            context={"objective": objective.statement, "competitive_intent": objective.competitive_intent}
        ))
        
        # 任务 3: 数据与 AI 架构
        tasks.append(TaskPackage(
            task_id=f"{objective.objective_id}-DATA",
            topic=f"Data & AI Architecture for: {objective.statement}",
            description="设计数据架构、AI 模型策略、智能管道",
            assigned_to=["cdo"],
            deadline=datetime.utcnow() + timedelta(hours=2),
            priority=Priority.HIGH,
            context={"objective": objective.statement, "competitive_intent": objective.competitive_intent}
        ))
        
        # 任务 4: 安全合规评估
        tasks.append(TaskPackage(
            task_id=f"{objective.objective_id}-SEC",
            topic=f"Security & Compliance for: {objective.statement}",
            description="威胁建模、合规要求、安全架构",
            assigned_to=["ciso"],
            deadline=datetime.utcnow() + timedelta(hours=2),
            priority=Priority.HIGH,
            context={"objective": objective.statement, "competitive_intent": objective.competitive_intent}
        ))
        
        # 任务 5: 市场竞争分析
        tasks.append(TaskPackage(
            task_id=f"{objective.objective_id}-MKT",
            topic=f"Market & Competitive Analysis for: {objective.statement}",
            description="竞品分析、市场趋势、差异化策略",
            assigned_to=["cmo"],
            deadline=datetime.utcnow() + timedelta(hours=2),
            priority=Priority.HIGH,
            context={"objective": objective.statement, "competitive_intent": objective.competitive_intent}
        ))
        
        # 设置统一 thread_id
        for task in tasks:
            task.context["thread_id"] = thread_id
            task.context["objective_id"] = objective.objective_id
        
        return tasks
    
    async def _dispatch_task(self, task: TaskPackage):
        """下发任务到指定 Agent"""
        for agent_id in task.assigned_to:
            msg = Message(
                thread_id=task.context.get("thread_id", str(uuid.uuid4())),
                sender=self.agent_id,
                recipient=agent_id,
                message_type=MessageType.TASK,
                priority=task.priority,
                topic=task.topic,
                content={
                    "task_id": task.task_id,
                    "description": task.description,
                    "context": task.context,
                    "deadline": task.deadline.isoformat(),
                },
                deadline=task.deadline,
                requires_response=True,
            )
            await self.message_bus.send(msg)
            self._agent_load[agent_id] = self._agent_load.get(agent_id, 0) + 1
            print(f"[{self.agent_id}] Dispatched task {task.task_id} to {agent_id}")
    
    # ============================================================
    # 共识引擎
    # ============================================================
    
    async def _process_consensus(self, task_id: str):
        """
        处理共识计算
        """
        reports = self._analysis_reports.get(task_id, [])
        if not reports:
            print(f"[{self.agent_id}] No reports for {task_id}")
            return
        
        print(f"\n[{self.agent_id}] ===== CONSENSUS ENGINE START =====")
        print(f"Task: {task_id}")
        print(f"Reports received: {len(reports)}")
        
        # 提取各 Agent 的推荐方案
        options = self._extract_options(reports)
        
        # 动态权重计算
        weights = self._compute_dynamic_weights(reports)
        
        # 加权共识计算
        consensus = self._compute_consensus(options, weights, reports)
        
        print(f"\nConsensus Result:")
        print(f"  Winner: {consensus.winner}")
        print(f"  Disagreement Rate: {consensus.disagreement_rate:.2%}")
        print(f"  Aggregated Confidence: {consensus.confidence:.2f}")
        print(f"  Vote Distribution: {consensus.vote_distribution}")
        
        # 根据分歧率决定后续流程
        if consensus.disagreement_rate < self._consensus_threshold and consensus.confidence >= self._min_confidence:
            await self._auto_consensus(task_id, consensus, reports)
        elif consensus.disagreement_rate < self._deliberation_threshold:
            await self._trigger_deliberation(task_id, consensus, reports)
        else:
            await self._ceo_arbitration(task_id, consensus, reports)
        
        print(f"[{self.agent_id}] ===== CONSENSUS ENGINE END =====\n")
    
    def _extract_options(self, reports: List[AnalysisReport]) -> List[str]:
        """提取所有推荐选项"""
        options = set()
        for report in reports:
            for rec in report.recommendations:
                option = rec.get("option", "default")
                options.add(option)
        return list(options) if options else ["proceed", "pivot", "delay"]
    
    def _compute_dynamic_weights(self, reports: List[AnalysisReport]) -> Dict[str, float]:
        """基于历史准确率计算动态权重"""
        weights = {}
        for report in reports:
            base_weight = self._agent_weights.get(report.agent_id, 0.20)
            accuracy = 0.85  # 默认，实际应从 profile 获取
            # 动态调整：历史准确率高的 Agent 权重略增
            adjusted = base_weight * (0.5 + 0.5 * accuracy)
            weights[report.agent_id] = adjusted
        
        # 归一化
        total = sum(weights.values())
        if total > 0:
            weights = {k: v/total for k, v in weights.items()}
        return weights
    
    def _compute_consensus(self, options: List[str], weights: Dict[str, float], 
                           reports: List[AnalysisReport]) -> ConsensusResult:
        """计算加权共识"""
        # 为简化，每个 Agent 投票给最高置信度的推荐
        votes = {}
        confidences = []
        
        for report in reports:
            if report.recommendations:
                best_rec = max(report.recommendations, key=lambda x: x.get("confidence", 0))
                votes[report.agent_id] = best_rec.get("option", "proceed")
                confidences.append(report.confidence)
            else:
                votes[report.agent_id] = "proceed"
                confidences.append(report.confidence)
        
        # 计算各选项得分
        scores = {opt: 0.0 for opt in options}
        for agent_id, vote in votes.items():
            weight = weights.get(agent_id, 0.20)
            if vote in scores:
                scores[vote] += weight
        
        # 分歧率 = 1 - 最高得分占比
        total_score = sum(scores.values())
        max_score = max(scores.values()) if scores else 0
        disagreement_rate = 1 - (max_score / total_score) if total_score > 0 else 0
        
        # 聚合置信度
        confidence = geometric_mean(confidences) if confidences else 0.5
        
        winner = max(scores, key=scores.get) if scores else "undecided"
        
        # 生成推荐文本
        if disagreement_rate < 0.20:
            recommendation = "Strong consensus reached. Proceed with winner option."
        elif disagreement_rate < 0.40:
            recommendation = "Moderate consensus. Recommend deliberation round."
        else:
            recommendation = "Significant disagreement. CEO arbitration required."
        
        return ConsensusResult(
            winner=winner,
            scores=scores,
            disagreement_rate=disagreement_rate,
            confidence=confidence,
            vote_distribution=votes,
            recommendation=recommendation
        )
    
    async def _auto_consensus(self, task_id: str, consensus: ConsensusResult, reports: List[AnalysisReport]):
        """自动共识 - 分歧小，直接通过"""
        print(f"[{self.agent_id}] AUTO CONSENSUS: Proceeding with '{consensus.winner}'")
        
        decision = {
            "task_id": task_id,
            "decision": consensus.winner,
            "mode": "auto_consensus",
            "disagreement_rate": consensus.disagreement_rate,
            "confidence": consensus.confidence,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self._decisions.append(decision)
        
        # 广播决策
        await self._broadcast_decision(task_id, decision, "Auto-consensus achieved. CEO confirms.")
    
    async def _trigger_deliberation(self, task_id: str, consensus: ConsensusResult, reports: List[AnalysisReport]):
        """触发深度审议"""
        print(f"[{self.agent_id}] DELIBERATION TRIGGERED: Disagreement={consensus.disagreement_rate:.2%}")
        
        # 在实际系统中，这里会触发多轮对话
        # 简化版：CEO 直接基于权重做出决策
        
        # 生成审议摘要
        deliberation_summary = self._generate_deliberation_summary(reports, consensus)
        
        # CEO 做出权衡决策
        final_decision = self._ceo_weighted_decision(reports, consensus)
        
        decision = {
            "task_id": task_id,
            "decision": final_decision,
            "mode": "deliberation",
            "disagreement_rate": consensus.disagreement_rate,
            "confidence": consensus.confidence,
            "deliberation_summary": deliberation_summary,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self._decisions.append(decision)
        
        await self._broadcast_decision(task_id, decision, 
            f"After deliberation, CEO decides: {final_decision}. "
            f"Key trade-off: {deliberation_summary.get('key_tradeoff', 'N/A')}")
    
    async def _ceo_arbitration(self, task_id: str, consensus: ConsensusResult, reports: List[AnalysisReport]):
        """CEO 强制仲裁"""
        print(f"[{self.agent_id}] CEO ARBITRATION: High disagreement={consensus.disagreement_rate:.2%}")
        
        # 在真实高分歧场景下，CEO 需要综合更多信息
        # 策略：优先选择技术可行 + 市场差异化 + 风险可控的方案
        
        final_decision = self._ceo_strategic_arbitration(reports, consensus)
        
        decision = {
            "task_id": task_id,
            "decision": final_decision,
            "mode": "ceo_arbitration",
            "disagreement_rate": consensus.disagreement_rate,
            "confidence": consensus.confidence * 0.9,  # 仲裁决策置信度略降
            "arbitration_reason": "High disagreement required CEO strategic override",
            "timestamp": datetime.utcnow().isoformat(),
        }
        self._decisions.append(decision)
        
        await self._broadcast_decision(task_id, decision,
            f"CEO ARBITRATION: Decision is {final_decision}. "
            f"This override prioritizes long-term competitive advantage over short-term consensus.")
    
    def _generate_deliberation_summary(self, reports: List[AnalysisReport], consensus: ConsensusResult) -> Dict[str, Any]:
        """生成审议摘要"""
        all_risks = []
        for report in reports:
            all_risks.extend(report.risks)
        
        return {
            "key_tradeoff": "Speed vs. Security vs. Market differentiation",
            "top_risks": all_risks[:3],
            "agent_positions": {r.agent_id: r.recommendations[0].get("option", "unknown") if r.recommendations else "unknown" 
                               for r in reports},
        }
    
    def _ceo_weighted_decision(self, reports: List[AnalysisReport], consensus: ConsensusResult) -> str:
        """CEO 加权决策（审议模式）"""
        # 策略矩阵：技术可行性 × 用户价值 × 差异化 × (1 - 风险)
        option_scores = {}
        
        for report in reports:
            for rec in report.recommendations:
                option = rec.get("option", "default")
                score = rec.get("score", 0.5)
                
                # 根据 Agent 类型加权
                multiplier = 1.0
                if report.agent_id == "cto":
                    multiplier = 1.2  # 技术可行性权重稍高
                elif report.agent_id == "cpo":
                    multiplier = 1.1
                elif report.agent_id == "ciso":
                    # 安全 Agent 的否决权重：高风险时倍增
                    if any(r.get("severity", "low") == "critical" for r in report.risks):
                        multiplier = 1.5
                
                if option not in option_scores:
                    option_scores[option] = 0
                option_scores[option] += score * multiplier
        
        return max(option_scores, key=option_scores.get) if option_scores else consensus.winner
    
    def _ceo_strategic_arbitration(self, reports: List[AnalysisReport], consensus: ConsensusResult) -> str:
        """CEO 战略仲裁（高分歧模式）"""
        # 在高分歧时，CEO 优先选择：
        # 1. 差异化最大（CMO 建议）
        # 2. 技术可落地（CTO 建议）
        # 3. 且安全风险可控（CISO 不反对）
        
        options = {}
        for report in reports:
            for rec in report.recommendations:
                opt = rec.get("option", "default")
                if opt not in options:
                    options[opt] = {"score": 0, "agents": []}
                options[opt]["score"] += rec.get("score", 0.5) * rec.get("confidence", 0.5)
                options[opt]["agents"].append(report.agent_id)
        
        # 排除被 CISO 强烈反对的方案（如果有 critical 风险）
        for report in reports:
            if report.agent_id == "ciso":
                for risk in report.risks:
                    if risk.get("severity") == "critical":
                        blocked_option = risk.get("blocked_option")
                        if blocked_option and blocked_option in options:
                            options[blocked_option]["score"] *= 0.3  # 大幅降权
        
        if options:
            return max(options, key=lambda x: options[x]["score"])
        return consensus.winner
    
    async def _broadcast_decision(self, task_id: str, decision: Dict[str, Any], reasoning: str):
        """广播最终决策"""
        msg = Message(
            sender=self.agent_id,
            recipient="broadcast",
            message_type=MessageType.DECISION,
            priority=Priority.HIGH,
            topic=f"Final Decision: {task_id}",
            content={
                "task_id": task_id,
                "decision": decision,
                "reasoning": reasoning,
            },
            confidence=decision.get("confidence", 0.5),
            requires_response=False,
        )
        await self.message_bus.send(msg)
        
        # 同时发送执行指令
        exec_msg = Message(
            sender=self.agent_id,
            recipient="broadcast",
            message_type=MessageType.EXECUTE,
            priority=Priority.HIGH,
            topic=f"Execute: {task_id}",
            content={
                "task_id": task_id,
                "action": decision.get("decision"),
                "action_items": self._extract_action_items(task_id),
            },
            requires_response=False,
        )
        await self.message_bus.send(exec_msg)
    
    def _extract_action_items(self, task_id: str) -> List[Dict[str, Any]]:
        """提取行动项"""
        reports = self._analysis_reports.get(task_id, [])
        action_items = []
        for report in reports:
            for rec in report.recommendations:
                if rec.get("action_items"):
                    action_items.extend(rec["action_items"])
        return action_items
    
    # ============================================================
    # 公共接口
    # ============================================================
    
    def get_decisions(self) -> List[Dict[str, Any]]:
        """获取所有决策记录"""
        return self._decisions.copy()
    
    def get_status(self) -> Dict[str, Any]:
        """获取 CEO Agent 状态"""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "running": self._running,
            "current_objective": self._current_objective.statement if self._current_objective else None,
            "active_tasks": len(self._task_packages),
            "completed_analyses": sum(len(v) for v in self._analysis_reports.values()),
            "total_decisions": len(self._decisions),
            "agent_load": self._agent_load,
        }
    
    async def send_emergency_alert(self, alert: Dict[str, Any]):
        """发送紧急警报（激活战时模式）"""
        msg = Message(
            sender=self.agent_id,
            recipient="broadcast",
            message_type=MessageType.EMERGENCY,
            priority=Priority.CRITICAL,
            topic=f"[EMERGENCY] {alert.get('title', 'Unknown')}",
            content=alert,
            requires_response=True,
        )
        await self.message_bus.send(msg)
        print(f"[{self.agent_id}] EMERGENCY ALERT SENT: {alert.get('title')}")
