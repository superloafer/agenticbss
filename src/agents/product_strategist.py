"""
CPO Agent - 首席产品战略家
确保产品架构始终围绕用户价值与商业成功
"""

from typing import Any, Dict, List

from ..core.committee_agent import CommitteeAgent, AgentProfile, AnalysisReport
from ..core.message_bus import MessageBus


class CPOAgent(CommitteeAgent):
    """
    CPO Agent
    
    核心专长：
    - 用户旅程映射与价值设计
    - 产品组合管理
    - AI 功能优先级排序
    - 商业模式设计
    - 平台生态战略
    """
    
    def __init__(self, message_bus: MessageBus):
        profile = AgentProfile(
            agent_id="cpo",
            name="CPO Agent",
            title="Chief Product Officer",
            role="product_strategy",
            description="产品战略家，确保架构围绕用户价值与商业成功",
            authority_level=4,
            has_veto_power=False,
            capabilities=[
                "user_journey_mapping",
                "portfolio_management",
                "value_proposition_design",
                "ai_feature_prioritization",
                "ux_architecture"
            ],
            expertise_domains=[
                "product_management",
                "user_research",
                "business_model_design",
                "platform_strategy"
            ],
            decision_weights={
                "user_value": 0.35,
                "market_timing": 0.25,
                "business_viability": 0.25,
                "brand_consistency": 0.15
            },
            historical_accuracy=0.85,
            base_weight=0.20,
            competitive_mandate="产品差异化不可替代",
            personality={
                "decision_style": "user_centered_but_pragmatic",
                "communication_tone": "visionary_and_evidence_based"
            }
        )
        super().__init__(profile, message_bus)
        
        # 产品原则
        self._product_principles = [
            "AI First, not AI Only - 智能增强而非替代人类判断",
            "Progressive Disclosure - 复杂度分层展示",
            "Zero-Config Onboarding - 新用户 30 秒感知价值",
            "Contextual Intelligence - 在正确场景提供正确建议",
            "Transparent AI - 可解释、可质疑、可覆盖"
        ]
    
    async def analyze(self, topic: str, context: Dict[str, Any], emergency: bool = False) -> AnalysisReport:
        """产品战略分析"""
        objective = context.get("objective", topic)
        competitive_intent = context.get("competitive_intent", "")
        
        # 用户价值分析
        user_value = self._analyze_user_value(objective)
        
        # 市场定位
        market_position = self._determine_market_position(objective)
        
        # 功能优先级（RICE + AI Impact）
        feature_priority = self._prioritize_features(objective)
        
        # 商业模式
        business_model = self._design_business_model(objective)
        
        # 风险评估
        risks = self._identify_product_risks(objective)
        
        # 竞对情报
        ci = self._product_competitive_intelligence(objective, competitive_intent)
        
        recommendations = [
            {
                "option": "ai_native_reimagining",
                "score": 0.90,
                "confidence": 0.88,
                "description": "彻底重设计为 AI 原生体验，而非在旧产品上嫁接 AI",
                "rationale": "AI Native 产品比 Bolt-on AI 用户留存率高 3-5x",
                "action_items": [
                    {"task": "重新设计核心用户旅程", "owner": "产品设计", "weeks": 3},
                    {"task": "定义 AI 交互范式（对话式/嵌入式/主动式）", "owner": "UX 研究", "weeks": 2},
                    {"task": "构建用户价值验证原型", "owner": "产品组", "weeks": 2},
                ]
            },
            {
                "option": "incremental_ai_enhancement",
                "score": 0.65,
                "confidence": 0.80,
                "description": "在现有产品逐步增加 AI 功能模块",
                "rationale": "风险低，但差异化弱，容易被竞对复制",
                "action_items": [
                    {"task": "识别最高频用户痛点", "owner": "数据分析", "weeks": 1},
                ]
            }
        ]
        
        confidence = 0.85 if not emergency else 0.70
        
        return AnalysisReport(
            agent_id=self.profile.agent_id,
            topic=topic,
            findings={
                "user_value_proposition": user_value,
                "market_position": market_position,
                "feature_priority_matrix": feature_priority,
                "business_model": business_model,
                "product_principles_applied": self._product_principles
            },
            recommendations=recommendations,
            risks=risks,
            competitive_intelligence=ci,
            confidence=confidence,
            estimated_effort="2-3 months for product-market fit validation",
            estimated_impact="Very High - defines product success",
        )
    
    async def review_proposal(self, topic: str, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """评审提案的产品可行性"""
        concerns = []
        score = 0.85
        
        # 检查用户体验影响
        ux_impact = proposal.get("ux_impact", "unknown")
        if ux_impact == "high_friction":
            concerns.append("高摩擦的用户体验可能影响 adoption rate")
            score -= 0.20
        
        return {
            "agent_id": self.profile.agent_id,
            "review_type": "product_viability",
            "score": max(0, score),
            "confidence": 0.82,
            "concerns": concerns,
            "suggestions": [
                "建议增加用户测试验证环节",
                "建议定义清晰的 North Star Metric"
            ],
            "approval": score > 0.70
        }
    
    def _analyze_user_value(self, objective: str) -> Dict[str, Any]:
        """分析用户价值"""
        return {
            "primary_user_segments": [
                {"segment": "技术决策者", "pain": "架构选型耗时", "value": "AI 辅助决策加速 10x"},
                {"segment": "开发者", "pain": "重复性编码", "value": "智能代码生成与审查"},
                {"segment": "运维人员", "pain": "故障排查慢", "value": "根因自动分析"}
            ],
            "aha_moment": "用户在第一次使用时，AI 主动识别并解决了一个隐藏问题",
            "value_quantification": "预计节省 40% 架构设计时间，30% 开发时间"
        }
    
    def _determine_market_position(self, objective: str) -> Dict[str, Any]:
        """确定市场定位"""
        return {
            "positioning": "AI-Native Architecture Platform",
            "category": "Developer Tools / AI Infrastructure",
            "target_persona": "VP Engineering, Chief Architect, Senior Developer",
            "price_strategy": "Freemium with enterprise AI features",
            "distribution": "PLG (Product-Led Growth) + Enterprise Sales"
        }
    
    def _prioritize_features(self, objective: str) -> List[Dict[str, Any]]:
        """功能优先级排序（RICE + AI Impact）"""
        return [
            {"feature": "智能架构推荐引擎", "rice_score": 95, "ai_impact": "core", "priority": "P0"},
            {"feature": "自然语言架构查询", "rice_score": 88, "ai_impact": "high", "priority": "P0"},
            {"feature": "自动技术债务检测", "rice_score": 82, "ai_impact": "high", "priority": "P1"},
            {"feature": "多模态架构图生成", "rice_score": 75, "ai_impact": "medium", "priority": "P1"},
            {"feature": "竞对架构对比分析", "rice_score": 70, "ai_impact": "medium", "priority": "P2"},
        ]
    
    def _design_business_model(self, objective: str) -> Dict[str, Any]:
        """设计商业模式"""
        return {
            "model": "SaaS Subscription + Usage-based AI credits",
            "tiers": [
                {"name": "Free", "price": 0, "limit": "100 AI queries/month"},
                {"name": "Pro", "price": 49, "limit": "Unlimited + advanced features"},
                {"name": "Enterprise", "price": "custom", "limit": "SLA + on-premise option"}
            ],
            "unit_economics": "LTV/CAC target > 3x, Payback period < 12 months",
            "expansion_revenue": "AI credit top-ups, team seats, API calls"
        }
    
    def _identify_product_risks(self, objective: str) -> List[Dict[str, Any]]:
        """识别产品风险"""
        return [
            {
                "risk": "AI 幻觉导致错误架构建议",
                "severity": "high",
                "probability": "medium",
                "mitigation": "人在回路验证 + 多模型交叉验证 + 置信度阈值",
                "blocked_option": None
            },
            {
                "risk": "用户过度依赖 AI，丧失架构思维",
                "severity": "medium",
                "probability": "medium",
                "mitigation": "教育性输出 + 原理说明 + 手动覆盖机制",
                "blocked_option": None
            },
            {
                "risk": "功能蔓延导致产品复杂化",
                "severity": "medium",
                "probability": "high",
                "mitigation": "严格的 RICE + 季度功能淘汰机制",
                "blocked_option": None
            }
        ]
    
    def _product_competitive_intelligence(self, objective: str, competitive_intent: str) -> Dict[str, Any]:
        """产品竞对情报"""
        ci = self.generate_competitive_intelligence("product")
        ci.update({
            "direct_competitor": "GitHub Copilot Workspace / Vercel v0 / Replit Agent",
            "their_likely_approach": "聚焦代码生成， Architecture 层面的 AI 辅助是空白",
            "our_differentiation": "唯一聚焦 Architecture 决策层的 AI 平台，从代码上升到系统设计",
            "moat_building": "积累架构决策数据，形成网络效应 - 越多用户使用，推荐越精准",
            "window_of_opportunity_months": 6,
            "if_we_dont": "6 个月后竞对可能扩展至 Architecture 层，我们失去先发优势"
        })
        return ci
