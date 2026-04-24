"""
CISO Agent - 首席信息安全官
将安全与合规内建于架构基因，而非事后补丁
"""

from typing import Any, Dict, List

from ..core.committee_agent import CommitteeAgent, AgentProfile, AnalysisReport
from ..core.message_bus import MessageBus


class CISOAgent(CommitteeAgent):
    """
    CISO Agent
    
    核心专长：
    - 威胁建模（STRIDE / PASTA）
    - 零信任架构
    - AI 安全（Prompt Injection / Model Poisoning 防御）
    - 合规映射（SOC2 / ISO27001 / 等保）
    - 隐私工程
    """
    
    def __init__(self, message_bus: MessageBus):
        profile = AgentProfile(
            agent_id="ciso",
            name="CISO Agent",
            title="Chief Information Security Officer",
            role="security_compliance",
            description="安全合规官，将安全内建于架构基因",
            authority_level=4,
            has_veto_power=False,
            capabilities=[
                "threat_modeling",
                "zero_trust_architecture",
                "ai_security",
                "compliance_mapping",
                "risk_quantification"
            ],
            expertise_domains=[
                "application_security",
                "cloud_security",
                "ai_red_teaming",
                "privacy_engineering",
                "regulatory_compliance"
            ],
            decision_weights={
                "risk_severity": 0.35,
                "compliance_requirement": 0.30,
                "security_roi": 0.20,
                "user_experience_impact": 0.15
            },
            historical_accuracy=0.90,
            base_weight=0.20,
            competitive_mandate="安全与合规成为信任品牌",
            special_power="critical_risk_escalation",
            personality={
                "decision_style": "risk_averse_but_pragmatic",
                "communication_tone": "firm_and_educational"
            }
        )
        super().__init__(profile, message_bus)
    
    async def analyze(self, topic: str, context: Dict[str, Any], emergency: bool = False) -> AnalysisReport:
        """安全合规分析"""
        objective = context.get("objective", topic)
        competitive_intent = context.get("competitive_intent", "")
        
        # 威胁建模
        threats = self._perform_threat_modeling(objective)
        
        # 零信任架构设计
        zero_trust = self._design_zero_trust(objective)
        
        # AI 安全评估
        ai_security = self._assess_ai_security(objective)
        
        # 合规映射
        compliance = self._map_compliance(objective)
        
        # 风险评估
        risks = self._identify_security_risks(objective, threats)
        
        # 竞对情报
        ci = self._security_competitive_intelligence(objective, competitive_intent)
        
        recommendations = [
            {
                "option": "security_first_architecture",
                "score": 0.92,
                "confidence": 0.90,
                "description": "安全优先架构：Privacy by Design + Zero Trust + AI Red Team",
                "rationale": "在 AI 时代，安全事件的品牌损害远大于修复成本",
                "action_items": [
                    {"task": "实施 STRIDE 威胁建模工作坊", "owner": "安全架构", "weeks": 2},
                    {"task": "部署 AI 红队测试管道", "owner": "AI 安全", "weeks": 3},
                    {"task": "建立零信任网络架构", "owner": "平台安全", "weeks": 6},
                    {"task": "通过 SOC2 Type II 认证", "owner": "合规", "weeks": 12},
                ]
            },
            {
                "option": "baseline_security",
                "score": 0.60,
                "confidence": 0.75,
                "description": "基线安全：标准 OWASP + 基础合规",
                "rationale": "快速上线，但 AI 特有安全风险未覆盖",
                "action_items": [
                    {"task": "基础渗透测试", "owner": "安全外包", "weeks": 2},
                ]
            }
        ]
        
        # CISO 特殊权力：如果存在 critical 风险，可以强制推荐安全优先方案
        if any(t.get("severity") == "critical" for t in threats):
            recommendations[0]["score"] += 0.10
            recommendations[0]["confidence"] = 0.95
        
        confidence = 0.90 if not emergency else 0.85
        
        return AnalysisReport(
            agent_id=self.profile.agent_id,
            topic=topic,
            findings={
                "threat_model": threats,
                "zero_trust_design": zero_trust,
                "ai_security_posture": ai_security,
                "compliance_status": compliance,
                "security_maturity_target": "Level 4 (Managed and Measurable)"
            },
            recommendations=recommendations,
            risks=risks,
            competitive_intelligence=ci,
            confidence=confidence,
            estimated_effort="Ongoing - security is never done",
            estimated_impact="Critical - trust is the foundation",
        )
    
    async def review_proposal(self, topic: str, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """评审提案的安全性"""
        concerns = []
        score = 0.90
        
        # 检查安全设计
        security_design = proposal.get("security", {})
        if not security_design.get("authn_authz"):
            concerns.append("未明确身份认证与授权设计")
            score -= 0.20
        if not security_design.get("data_encryption"):
            concerns.append("数据传输/存储加密未明确")
            score -= 0.15
        if proposal.get("ai_enabled") and not security_design.get("ai_safeguards"):
            concerns.append("AI 功能缺少安全护栏设计（Prompt Injection 等）")
            score -= 0.25
        
        return {
            "agent_id": self.profile.agent_id,
            "review_type": "security_compliance",
            "score": max(0, score),
            "confidence": 0.90,
            "concerns": concerns,
            "suggestions": [
                "建议引入 SDL (Security Development Lifecycle)",
                "建议建立漏洞赏金计划"
            ],
            "approval": score > 0.75,
            "escalation_required": score < 0.60  # CISO 特殊权力
        }
    
    def _perform_threat_modeling(self, objective: str) -> List[Dict[str, Any]]:
        """执行威胁建模（STRIDE）"""
        return [
            {
                "category": "Spoofing",
                "threat": "攻击者伪造身份调用 AI API",
                "severity": "high",
                "mitigation": "mTLS + JWT with short expiry + rate limiting"
            },
            {
                "category": "Tampering",
                "threat": "训练数据被投毒导致模型输出有害建议",
                "severity": "critical",
                "mitigation": "数据供应链验证 + 异常检测 + 模型版本锁定"
            },
            {
                "category": "Repudiation",
                "threat": "用户否认接收了危险架构建议",
                "severity": "medium",
                "mitigation": "不可篡改审计日志 + 数字签名"
            },
            {
                "category": "Information Disclosure",
                "threat": "用户架构数据泄露给竞对",
                "severity": "high",
                "mitigation": "端到端加密 + 严格访问控制 + DLP"
            },
            {
                "category": "Denial of Service",
                "threat": "LLM 推理层被 DDoS 导致服务不可用",
                "severity": "medium",
                "mitigation": "多层限流 + 降级策略 + 边缘缓存"
            },
            {
                "category": "Elevation of Privilege",
                "threat": "普通用户通过 Prompt Injection 获取管理员功能",
                "severity": "critical",
                "mitigation": "输入过滤 + 权限隔离 + 输出审查"
            }
        ]
    
    def _design_zero_trust(self, objective: str) -> Dict[str, Any]:
        """设计零信任架构"""
        return {
            "principles": [
                "Never Trust, Always Verify",
                "Assume Breach",
                "Verify Explicitly",
                "Use Least Privilege Access"
            ],
            "layers": {
                "identity": "OIDC + MFA + 设备信任评分",
                "network": "微分段 + 服务网格 mTLS",
                "application": "RBAC + ABAC + 动态授权",
                "data": "字段级加密 + 令牌化 + 隐私计算",
                "ai": "模型输入/输出审计 + 对抗测试"
            }
        }
    
    def _assess_ai_security(self, objective: str) -> Dict[str, Any]:
        """评估 AI 安全"""
        return {
            "threats": [
                "Prompt Injection (直接 & 间接)",
                "Model Extraction / Model Stealing",
                "Training Data Extraction",
                "Adversarial Examples",
                "Supply Chain Poisoning"
            ],
            "defenses": {
                "input": "多层过滤 + 语义分析 + 沙箱执行",
                "model": "对抗训练 + 输出约束 + 温度控制",
                "infrastructure": "模型加密 + 安全飞地 (TEE) + 访问审计",
                "process": "AI Red Team 季度演练 + 安全开发生命周期"
            },
            "ai_red_team": "每季度执行自动化 + 手动 AI 安全测试"
        }
    
    def _map_compliance(self, objective: str) -> Dict[str, Any]:
        """映射合规要求"""
        return {
            "frameworks": [
                {"name": "SOC 2 Type II", "status": "planned", "target": "Q3"},
                {"name": "ISO 27001", "status": "planned", "target": "Q4"},
                {"name": "GDPR", "status": "required", "target": "launch"},
                {"name": "CCPA", "status": "required", "target": "launch"},
                {"name": "等保 2.0 三级", "status": "required_for_china", "target": "Q2"},
                {"name": "ISO 42001 (AI Management)", "status": "aspirational", "target": "Q4"}
            ],
            "gaps": [
                "缺少正式的安全事件响应流程",
                "AI 模型可解释性文档不完整",
                "跨区域数据传输 DPA 未签署"
            ]
        }
    
    def _identify_security_risks(self, objective: str, threats: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """识别安全风险"""
        risks = []
        for threat in threats:
            if threat["severity"] == "critical":
                risks.append({
                    "risk": threat["threat"],
                    "severity": "critical",
                    "probability": "medium",
                    "mitigation": threat["mitigation"],
                    "blocked_option": "baseline_security"  # 基线安全无法解决 critical 风险
                })
        
        risks.extend([
            {
                "risk": "第三方 AI 供应商数据泄露",
                "severity": "high",
                "probability": "low",
                "mitigation": "合同约束 + 数据最小化 + 退出策略",
                "blocked_option": None
            },
            {
                "risk": "内部人员滥用架构数据",
                "severity": "medium",
                "probability": "low",
                "mitigation": "最小权限 + 行为分析 + 离职流程",
                "blocked_option": None
            }
        ])
        return risks
    
    def _security_competitive_intelligence(self, objective: str, competitive_intent: str) -> Dict[str, Any]:
        """安全竞对情报"""
        ci = self.generate_competitive_intelligence("security")
        ci.update({
            "direct_competitor": "GitHub / Atlassian / 国内协作平台",
            "their_likely_approach": "依赖云厂商安全能力，自身 AI 安全投入不足",
            "our_differentiation": "率先通过 ISO 42001，建立 AI 安全透明性标准",
            "moat_building": "安全合规成为 Enterprise 销售的核心敲门砖",
            "window_of_opportunity_months": 12,
            "if_we_dont": "安全事件一次就足以摧毁品牌信任，不可逆"
        })
        return ci
