"""
VAC Unit Tests
虚拟架构委员会单元测试
"""

import asyncio
import pytest
from datetime import datetime

from src.core.message_bus import MessageBus, Message, MessageType, Priority
from src.core.ceo_agent import CEOAgent, StrategicObjective, ConsensusResult
from src.core.committee_agent import AgentProfile, AnalysisReport
from src.agents.tech_architect import CTOAgent
from src.agents.product_strategist import CPOAgent
from src.orchestrator import VACOrchestrator


class TestMessageBus:
    """消息总线测试"""
    
    @pytest.mark.asyncio
    async def test_send_and_receive(self):
        bus = MessageBus()
        await bus.start()
        
        msg = Message(
            sender="test_sender",
            recipient="test_recipient",
            message_type=MessageType.TASK,
            priority=Priority.HIGH,
            topic="Test Topic",
            content={"key": "value"},
            confidence=0.9
        )
        
        await bus.send(msg)
        received = await bus.receive("test_recipient", timeout=1.0)
        
        assert received is not None
        assert received.topic == "Test Topic"
        assert received.sender == "test_sender"
        
        await bus.stop()
    
    @pytest.mark.asyncio
    async def test_broadcast(self):
        bus = MessageBus()
        await bus.start()
        
        msg = Message(
            sender="ceo",
            recipient="broadcast",
            message_type=MessageType.STRATEGY,
            priority=Priority.NORMAL,
            topic="Broadcast Test",
            content={"strategy": "test"}
        )
        
        await bus.send(msg)
        
        # CEO 也应该收到副本
        ceo_copy = await bus.receive("ceo", timeout=1.0)
        assert ceo_copy is None  # CEO 是发送方，不会收到自己的副本
        
        await bus.stop()
    
    @pytest.mark.asyncio
    async def test_ceo_visibility(self):
        """测试 CEO 全量可见性"""
        bus = MessageBus()
        await bus.start()
        
        msg = Message(
            sender="cto",
            recipient="cpo",
            message_type=MessageType.PROPOSAL,
            topic="Private Proposal",
            content={"proposal": "test"}
        )
        
        await bus.send(msg)
        
        # CEO 应该收到副本
        ceo_copy = await bus.receive("ceo", timeout=1.0)
        assert ceo_copy is not None
        assert "[COPY]" in ceo_copy.topic
        
        await bus.stop()


class TestCEOAgent:
    """CEO Agent 测试"""
    
    @pytest.mark.asyncio
    async def test_strategic_decomposition(self):
        bus = MessageBus()
        await bus.start()
        
        ceo = CEOAgent(bus)
        await ceo.start()
        
        objective = StrategicObjective(
            objective_id="test-001",
            statement="Test objective",
            key_results=["KR1"],
            timeline_quarters=1,
            competitive_intent="Test"
        )
        
        tasks = await ceo.set_strategic_objective(objective)
        
        assert len(tasks) == 5  # 5 个委员会 Agent 各一个任务
        assert all(task.assigned_to for task in tasks)
        
        await ceo.stop()
        await bus.stop()
    
    @pytest.mark.asyncio
    async def test_consensus_computation(self):
        bus = MessageBus()
        ceo = CEOAgent(bus)
        
        # 创建模拟报告
        reports = [
            AnalysisReport(
                agent_id="cto",
                topic="test",
                recommendations=[{"option": "option_a", "score": 0.8, "confidence": 0.9}],
                confidence=0.9
            ),
            AnalysisReport(
                agent_id="cpo",
                topic="test",
                recommendations=[{"option": "option_a", "score": 0.7, "confidence": 0.8}],
                confidence=0.8
            ),
        ]
        
        # 通过反射测试私有方法
        options = ceo._extract_options(reports)
        assert "option_a" in options
        
        weights = {"cto": 0.5, "cpo": 0.5}
        consensus = ceo._compute_consensus(options, weights, reports)
        
        assert consensus.winner == "option_a"
        assert consensus.disagreement_rate < 0.5
        assert consensus.confidence > 0


class TestCommitteeAgents:
    """委员会 Agent 测试"""
    
    @pytest.mark.asyncio
    async def test_cto_analysis(self):
        bus = MessageBus()
        cto = CTOAgent(bus)
        
        report = await cto.analyze(
            topic="Test Architecture",
            context={"objective": "Build AI platform", "competitive_intent": "Lead"}
        )
        
        assert report.agent_id == "cto"
        assert report.confidence > 0
        assert len(report.recommendations) > 0
        assert "competitive_intelligence" in report.__dict__
    
    @pytest.mark.asyncio
    async def test_cpo_analysis(self):
        bus = MessageBus()
        cpo = CPOAgent(bus)
        
        report = await cpo.analyze(
            topic="Test Product",
            context={"objective": "Build AI platform", "competitive_intent": "Lead"}
        )
        
        assert report.agent_id == "cpo"
        assert report.confidence > 0
        assert len(report.recommendations) > 0


class TestOrchestrator:
    """编排器集成测试"""
    
    @pytest.mark.asyncio
    async def test_full_workflow(self):
        """完整工作流测试"""
        orchestrator = VACOrchestrator()
        
        await orchestrator.initialize()
        
        objective = StrategicObjective(
            objective_id="integration-test",
            statement="Build a test platform",
            key_results=["Test KR"],
            timeline_quarters=1,
            competitive_intent="Test competitive intent"
        )
        
        result = await orchestrator.run_standard_review(objective, timeout_seconds=5.0)
        
        assert "session_id" in result
        assert "decisions" in result
        assert "message_stats" in result
        
        status = orchestrator.get_system_status()
        assert status["initialized"] is True
        
        await orchestrator.shutdown()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
