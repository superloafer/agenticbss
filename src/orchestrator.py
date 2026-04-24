"""
VAC Orchestrator - 编排器 / 调度引擎
负责系统初始化、Agent 生命周期管理、工作流编排
"""

import asyncio
import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

from .core.message_bus import MessageBus
from .core.ceo_agent import CEOAgent, StrategicObjective
from .core.committee_agent import CommitteeAgent
from .agents.tech_architect import CTOAgent
from .agents.product_strategist import CPOAgent
from .agents.data_scientist import CDOAgent
from .agents.security_officer import CISOAgent
from .agents.market_analyst import CMOAgent


class VACOrchestrator:
    """
    VAC 编排器
    
    职责：
    1. 加载配置并初始化所有 Agent
    2. 管理 Agent 生命周期（启动/停止）
    3. 编排工作流（标准评审 / 深度审议 / 紧急响应）
    4. 收集并展示决策结果
    5. 系统状态监控
    """
    
    def __init__(self, config_path: str = "config/agents.yaml"):
        self.config = self._load_config(config_path)
        self.message_bus = MessageBus()
        
        # Agent 注册表
        self._agents: Dict[str, CommitteeAgent] = {}
        self._ceo: Optional[CEOAgent] = None
        self._initialized = False
        
        # 会话状态
        self._session_id: Optional[str] = None
        self._start_time: Optional[datetime] = None
    
    def _load_config(self, path: str) -> Dict[str, Any]:
        """加载配置文件"""
        config_file = Path(path)
        if not config_file.exists():
            # 尝试相对路径
            config_file = Path(__file__).parent.parent / path
        
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}
    
    async def initialize(self):
        """初始化系统：创建所有 Agent"""
        if self._initialized:
            return
        
        print("\n" + "="*70)
        print("  VIRTUAL ARCHITECTURE COMMITTEE")
        print("  Multi-Agent System Initialization")
        print("="*70 + "\n")
        
        # 启动消息总线
        await self.message_bus.start()
        print("[Orchestrator] Message Bus started")
        
        # 创建 CEO Agent
        self._ceo = CEOAgent(self.message_bus, self.config)
        await self._ceo.start()
        
        # 创建专业委员会 Agent
        agents_config = [
            ("cto", CTOAgent),
            ("cpo", CPOAgent),
            ("cdo", CDOAgent),
            ("ciso", CISOAgent),
            ("cmo", CMOAgent),
        ]
        
        for agent_id, agent_class in agents_config:
            agent = agent_class(self.message_bus)
            self._agents[agent_id] = agent
            await agent.start()
        
        self._initialized = True
        self._start_time = datetime.utcnow()
        
        print("\n[Orchestrator] All Agents initialized successfully")
        print(f"  Total Agents: {len(self._agents) + 1} (1 CEO + 5 Committees)")
        print("="*70 + "\n")
    
    async def shutdown(self):
        """关闭系统"""
        print("\n[Orchestrator] Shutting down VAC...")
        
        # 停止所有 Agent
        for agent_id, agent in self._agents.items():
            await agent.stop()
        
        if self._ceo:
            await self._ceo.stop()
        
        await self.message_bus.stop()
        self._initialized = False
        print("[Orchestrator] VAC shutdown complete")
    
    async def run_standard_review(self, objective: StrategicObjective, 
                                   timeout_seconds: float = 30.0) -> Dict[str, Any]:
        """
        执行标准架构评审流程
        
        流程：
        1. CEO 设定战略目标
        2. CEO 分解任务并分派给各 Agent
        3. 各 Agent 并行分析
        4. CEO 收集报告并计算共识
        5. 根据分歧率决定：自动通过 / 深度审议 / CEO 仲裁
        6. 输出最终决策
        """
        if not self._initialized:
            raise RuntimeError("VAC not initialized. Call initialize() first.")
        
        self._session_id = f"session-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
        
        print(f"\n{'#'*70}")
        print(f"# WORKFLOW: Standard Architecture Review")
        print(f"# Session: {self._session_id}")
        print(f"# Objective: {objective.statement[:60]}...")
        print(f"{'#'*70}\n")
        
        # Phase 1: 战略分解与任务分派
        print("[Phase 1] Strategic Decomposition & Task Dispatch")
        print("-" * 50)
        task_packages = await self._ceo.set_strategic_objective(objective)
        
        # Phase 2: 等待所有 Agent 完成分析
        print("\n[Phase 2] Parallel Analysis by Committee Agents")
        print("-" * 50)
        
        # 等待分析完成（通过轮询 CEO 的状态）
        await self._wait_for_analysis_completion(timeout_seconds)
        
        # Phase 3: 获取结果
        print("\n[Phase 3] Decision Collection")
        print("-" * 50)
        
        decisions = self._ceo.get_decisions()
        status = self._ceo.get_status()
        
        # 汇总报告
        result = {
            "session_id": self._session_id,
            "objective": objective.__dict__,
            "status": status,
            "decisions": decisions,
            "message_stats": self.message_bus.get_stats(),
            "completion_time": datetime.utcnow().isoformat(),
        }
        
        self._print_summary(result)
        
        return result
    
    async def run_emergency_response(self, alert: Dict[str, Any],
                                      timeout_seconds: float = 10.0) -> Dict[str, Any]:
        """
        执行紧急响应流程
        
        激活所有 Agent 的战时模式，CEO 在 30 分钟内（模拟）做出决策
        """
        if not self._initialized:
            raise RuntimeError("VAC not initialized. Call initialize() first.")
        
        print(f"\n{'!'*70}")
        print(f"! WORKFLOW: EMERGENCY RESPONSE MODE")
        print(f"! Alert: {alert.get('title', 'Unknown')}")
        print(f"{'!'*70}\n")
        
        # CEO 发送紧急警报
        await self._ceo.send_emergency_alert(alert)
        
        # 等待紧急响应
        await asyncio.sleep(min(timeout_seconds, 5.0))
        
        decisions = self._ceo.get_decisions()
        
        return {
            "mode": "emergency",
            "alert": alert,
            "decisions": decisions,
            "message_stats": self.message_bus.get_stats(),
        }
    
    async def _wait_for_analysis_completion(self, timeout_seconds: float):
        """等待分析完成"""
        start = datetime.utcnow()
        check_interval = 0.5
        elapsed = 0
        
        while elapsed < timeout_seconds:
            await asyncio.sleep(check_interval)
            elapsed = (datetime.utcnow() - start).total_seconds()
            
            # 检查 CEO 是否已做出决策
            decisions = self._ceo.get_decisions()
            if decisions:
                # 检查最新的决策是否对应当前任务
                latest = decisions[-1]
                print(f"  [Wait] Decision detected: {latest.get('decision', 'N/A')} "
                      f"(mode={latest.get('mode', 'unknown')})")
                break
            
            # 打印进度
            if int(elapsed) % 2 == 0:
                status = self._ceo.get_status()
                print(f"  [Wait] Elapsed: {elapsed:.1f}s | "
                      f"Analyses: {status['completed_analyses']}/{status['active_tasks'] * 5}")
        else:
            print(f"  [Wait] Timeout reached after {timeout_seconds}s")
    
    def _print_summary(self, result: Dict[str, Any]):
        """打印决策摘要"""
        print(f"\n{'='*70}")
        print("  FINAL DECISION SUMMARY")
        print(f"{'='*70}")
        
        decisions = result.get("decisions", [])
        if decisions:
            latest = decisions[-1]
            print(f"\n  Decision Mode: {latest.get('mode', 'unknown').upper()}")
            print(f"  Winner Option: {latest.get('decision', 'N/A')}")
            print(f"  Confidence: {latest.get('confidence', 0):.2%}")
            print(f"  Disagreement Rate: {latest.get('disagreement_rate', 0):.2%}")
            
            if latest.get('mode') == 'ceo_arbitration':
                print(f"\n  [CEO OVERRIDE] {latest.get('arbitration_reason', '')}")
            elif latest.get('mode') == 'deliberation':
                summary = latest.get('deliberation_summary', {})
                print(f"\n  [DELIBERATION] Key trade-off: {summary.get('key_tradeoff', 'N/A')}")
        else:
            print("\n  No decision reached yet.")
        
        stats = result.get("message_stats", {})
        print(f"\n  Messages exchanged: {stats.get('total_messages', 0)}")
        print(f"  Session completed at: {result.get('completion_time', 'N/A')}")
        print(f"{'='*70}\n")
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            "initialized": self._initialized,
            "session_id": self._session_id,
            "start_time": self._start_time.isoformat() if self._start_time else None,
            "ceo_status": self._ceo.get_status() if self._ceo else None,
            "agent_statuses": {aid: agent.get_status() for aid, agent in self._agents.items()},
            "message_bus_stats": self.message_bus.get_stats(),
        }
