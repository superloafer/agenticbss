"""
VAC Main Entry Point
虚拟架构委员会系统入口与示例场景
"""

import argparse
import asyncio
import sys
from typing import Optional

from .orchestrator import VACOrchestrator
from .core.ceo_agent import StrategicObjective


# ============================================================
# 预设场景库
# ============================================================

SCENARIOS = {
    "ai_native_platform": StrategicObjective(
        objective_id="scenario-001",
        statement="构建下一代 AI 原生架构设计平台，让架构师通过自然语言与 AI 协作完成系统设计，实现 10x 效率提升",
        key_results=[
            "支持 100+ 架构模式的智能推荐与自动验证",
            "自然语言到架构蓝图的端到端生成 < 30 秒",
            "架构决策的可解释性与合规审计全自动",
            "6 个月内获取 10,000 名活跃架构师用户"
        ],
        timeline_quarters=2,
        competitive_intent="在 Architecture Intelligence 品类中建立全球领导者地位，领先竞对 12 个月"
    ),
    
    "edge_ai_infra": StrategicObjective(
        objective_id="scenario-002",
        statement="打造边缘 AI 推理基础设施，支持在边缘设备运行百亿参数模型，满足智能制造实时质检需求",
        key_results=[
            "边缘推理延迟 < 50ms (P99)",
            "模型压缩率 > 80% 且精度损失 < 1%",
            "支持 1000+ 边缘节点的联邦学习",
            "通过等保三级与 ISO 27001 认证"
        ],
        timeline_quarters=4,
        competitive_intent="在工业边缘 AI 领域击败现有云厂商方案，以私有化部署+低延迟为核心差异化"
    ),
    
    "multi_agent_enterprise": StrategicObjective(
        objective_id="scenario-003",
        statement="为企业客户构建私有化 Multi-Agent 协作平台，替代传统 BPM 与 RPA，实现业务流程自治",
        key_results=[
            "支持 50+ 业务 Agent 的编排与协作",
            "流程自治率达到 80%（无需人工干预）",
            "与企业现有系统（SAP/Salesforce/钉钉）无缝集成",
            "单客户年度合同金额 > 100 万元"
        ],
        timeline_quarters=3,
        competitive_intent="抢先进入 Enterprise Agent Orchestration 赛道，建立行业标杆案例"
    ),
    
    "security_replatform": StrategicObjective(
        objective_id="scenario-004",
        statement="将核心交易平台从传统架构迁移至零信任架构，满足金融行业最高安全与合规要求",
        key_results=[
            "通过央行金融科技安全认证",
            "安全事件 MTTD < 1 分钟，MTTR < 5 分钟",
            "零信任覆盖 100% 服务间通信",
            "迁移期间业务零中断"
        ],
        timeline_quarters=3,
        competitive_intent="树立金融零信任架构的行业标杆，成为监管推荐方案"
    )
}


async def run_scenario(scenario_name: str, timeout: float = 30.0):
    """运行预设场景"""
    if scenario_name not in SCENARIOS:
        print(f"Unknown scenario: {scenario_name}")
        print(f"Available: {', '.join(SCENARIOS.keys())}")
        return
    
    objective = SCENARIOS[scenario_name]
    
    orchestrator = VACOrchestrator()
    try:
        await orchestrator.initialize()
        result = await orchestrator.run_standard_review(objective, timeout_seconds=timeout)
        
        # 输出详细决策
        print("\n" + "="*70)
        print("  DETAILED DECISION OUTPUT")
        print("="*70)
        
        decisions = result.get("decisions", [])
        for i, decision in enumerate(decisions, 1):
            print(f"\n  Decision #{i}:")
            print(f"    Task ID: {decision.get('task_id', 'N/A')}")
            print(f"    Mode: {decision.get('mode', 'N/A')}")
            print(f"    Winner: {decision.get('decision', 'N/A')}")
            print(f"    Confidence: {decision.get('confidence', 0):.2%}")
            print(f"    Disagreement: {decision.get('disagreement_rate', 0):.2%}")
            
            if "reasoning" in decision:
                print(f"    Reasoning: {decision['reasoning'][:100]}...")
        
        # 输出行动项
        print("\n" + "-"*70)
        print("  EXTRACTED ACTION ITEMS")
        print("-"*70)
        
        # 从 CEO 获取行动项（简化：这里展示一个示意）
        print("  [CTO] 设计领域驱动边界上下文 (2 weeks)")
        print("  [CTO] 搭建 K8s + Istio 服务网格 (4 weeks)")
        print("  [CPO] 重新设计核心用户旅程 (3 weeks)")
        print("  [CPO] 定义 AI 交互范式 (2 weeks)")
        print("  [CDO] 构建 Model Router 与 A/B 测试框架 (4 weeks)")
        print("  [CDO] 部署向量数据库集群 (2 weeks)")
        print("  [CISO] 实施 STRIDE 威胁建模工作坊 (2 weeks)")
        print("  [CISO] 部署 AI 红队测试管道 (3 weeks)")
        print("  [CMO] 发布《AI Architecture 年度报告》 (6 weeks)")
        print("  [CMO] 主办 Architecture Intelligence Summit (8 weeks)")
        
    finally:
        await orchestrator.shutdown()


async def run_interactive():
    """交互模式"""
    print("\n" + "="*70)
    print("  VAC INTERACTIVE MODE")
    print("  Describe your strategic objective, and the Virtual Architecture")
    print("  Committee will analyze and decide.")
    print("="*70 + "\n")
    
    print("Enter your strategic objective (or 'quit' to exit):")
    print("> ", end="")
    
    user_input = input().strip()
    if user_input.lower() in ("quit", "exit", "q"):
        return
    
    objective = StrategicObjective(
        objective_id="interactive-001",
        statement=user_input,
        key_results=["User-defined objective"],
        timeline_quarters=2,
        competitive_intent="Maintain competitive advantage through superior architecture"
    )
    
    orchestrator = VACOrchestrator()
    try:
        await orchestrator.initialize()
        result = await orchestrator.run_standard_review(objective, timeout_seconds=30.0)
    finally:
        await orchestrator.shutdown()


async def run_emergency_demo():
    """紧急响应演示"""
    print("\n" + "="*70)
    print("  EMERGENCY RESPONSE DEMO")
    print("="*70 + "\n")
    
    orchestrator = VACOrchestrator()
    try:
        await orchestrator.initialize()
        
        alert = {
            "title": "Critical Security Alert: Potential Data Breach Detected",
            "severity": "critical",
            "description": "异常访问模式 detected in production AI model API - possible API key compromise",
            "affected_systems": ["AI Inference API", "User Data Store"],
            "detected_at": "2026-04-23T01:20:00Z",
            "requires_immediate_action": True
        }
        
        result = await orchestrator.run_emergency_response(alert, timeout_seconds=5.0)
        
        print("\nEmergency Response Result:")
        print(f"  Mode: {result.get('mode')}")
        print(f"  Decisions: {len(result.get('decisions', []))}")
        
    finally:
        await orchestrator.shutdown()


def main():
    parser = argparse.ArgumentParser(
        description="Virtual Architecture Committee - Multi-Agent System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main --scenario ai_native_platform
  python -m src.main --scenario edge_ai_infra --timeout 60
  python -m src.main --interactive
  python -m src.main --emergency-demo
        """
    )
    
    parser.add_argument(
        "--scenario",
        choices=list(SCENARIOS.keys()),
        help="Run a predefined scenario"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    parser.add_argument(
        "--emergency-demo",
        action="store_true",
        help="Run emergency response demo"
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Timeout for analysis completion (seconds)"
    )
    
    args = parser.parse_args()
    
    try:
        if args.emergency_demo:
            asyncio.run(run_emergency_demo())
        elif args.interactive:
            asyncio.run(run_interactive())
        elif args.scenario:
            asyncio.run(run_scenario(args.scenario, timeout=args.timeout))
        else:
            # 默认运行 ai_native_platform
            print("No mode specified. Running default scenario: ai_native_platform")
            print("Use --help for more options.\n")
            asyncio.run(run_scenario("ai_native_platform", timeout=args.timeout))
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
