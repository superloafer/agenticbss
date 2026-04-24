"""
BSS Mock Services - 模拟电信业务支撑系统后端
模仿Amdocs CES/aOS的核心BSS能力
"""

import json
import uuid
import random
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any
from enum import Enum


class CustomerType(Enum):
    PREPAID = "prepaid"
    POSTPAID = "postpaid"
    HYBRID = "hybrid"


class OfferStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    EXPIRED = "expired"


@dataclass
class PricePlan:
    plan_id: str
    name: str
    base_price: float
    currency: str = "CNY"
    billing_cycle: str = "monthly"
    
    def to_dict(self):
        return asdict(self)


@dataclass
class QuotaRule:
    rule_id: str
    resource_type: str  # data, voice, sms
    quota_amount: float
    unit: str  # GB, minutes, count
    direction: str = "both"  # inbound, outbound, both
    
    def to_dict(self):
        return asdict(self)


@dataclass
class ThrottlePolicy:
    policy_id: str
    condition: str  # e.g., "quota_exceeded"
    action: str  # e.g., "throttle_to_1mbps"
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self):
        return asdict(self)


@dataclass
class Promotion:
    promo_id: str
    name: str
    promo_type: str  # discount, bonus, free_trial
    value: float
    duration_months: int = 1
    conditions: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self):
        return asdict(self)


@dataclass
class Offer:
    offer_id: str
    name: str
    description: str
    target_segment: str
    customer_type: CustomerType
    price_plan: PricePlan
    quota_rules: List[QuotaRule]
    throttle_policies: List[ThrottlePolicy]
    promotions: List[Promotion]
    contract_period: int = 0  # months
    status: OfferStatus = OfferStatus.DRAFT
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    compliance_checked: bool = False
    compliance_issues: List[str] = field(default_factory=list)
    estimated_arpu_impact: float = 0.0
    estimated_churn_reduction: float = 0.0
    
    def to_dict(self):
        return {
            "offer_id": self.offer_id,
            "name": self.name,
            "description": self.description,
            "target_segment": self.target_segment,
            "customer_type": self.customer_type.value,
            "price_plan": self.price_plan.to_dict(),
            "quota_rules": [r.to_dict() for r in self.quota_rules],
            "throttle_policies": [p.to_dict() for p in self.throttle_policies],
            "promotions": [p.to_dict() for p in self.promotions],
            "contract_period": self.contract_period,
            "status": self.status.value,
            "created_at": self.created_at,
            "compliance_checked": self.compliance_checked,
            "compliance_issues": self.compliance_issues,
            "estimated_arpu_impact": self.estimated_arpu_impact,
            "estimated_churn_reduction": self.estimated_churn_reduction,
        }


@dataclass
class Customer:
    customer_id: str
    msisdn: str
    name: str
    customer_type: CustomerType
    segment: str
    balance: float = 0.0
    current_offer_id: Optional[str] = None
    registration_date: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self):
        return {
            "customer_id": self.customer_id,
            "msisdn": self.msisdn,
            "name": self.name,
            "customer_type": self.customer_type.value,
            "segment": self.segment,
            "balance": self.balance,
            "current_offer_id": self.current_offer_id,
            "registration_date": self.registration_date,
        }


@dataclass
class ChargeEvent:
    event_id: str
    customer_id: str
    event_type: str
    resource_type: str
    amount: float
    unit: str
    timestamp: str
    rated_amount: float = 0.0
    status: str = "pending"
    anomaly_flag: bool = False
    anomaly_reason: str = ""
    
    def to_dict(self):
        return asdict(self)


class BSSMockService:
    """
    BSS Mock Service
    模拟Amdocs CES25 BSS核心能力
    """
    
    def __init__(self):
        self.offers: Dict[str, Offer] = {}
        self.customers: Dict[str, Customer] = {}
        self.charge_events: Dict[str, ChargeEvent] = {}
        self._seed_data()
    
    def _seed_data(self):
        """初始化种子数据"""
        # 创建一些基础客户
        segments = ["young", "family", "enterprise", "senior", "student"]
        for i in range(100):
            customer = Customer(
                customer_id=f"CUST_{i:04d}",
                msisdn=f"138{random.randint(10000000, 99999999)}",
                name=f"User_{i}",
                customer_type=random.choice(list(CustomerType)),
                segment=random.choice(segments),
                balance=random.uniform(0, 500),
            )
            self.customers[customer.customer_id] = customer
        
        # 创建一些现有套餐
        self._create_seed_offers()
    
    def _create_seed_offers(self):
        """创建种子套餐"""
        offers_data = [
            {
                "name": "4G基础套餐",
                "segment": "senior",
                "price": 29,
                "data": 10,
                "contract": 0,
            },
            {
                "name": "5G畅玩套餐",
                "segment": "young",
                "price": 59,
                "data": 30,
                "contract": 12,
            },
            {
                "name": "全家享套餐",
                "segment": "family",
                "price": 129,
                "data": 100,
                "contract": 24,
            },
        ]
        
        for data in offers_data:
            offer = self.create_offer_from_params(
                name=data["name"],
                segment=data["segment"],
                base_price=data["price"],
                data_quota=data["data"],
                contract_period=data["contract"],
            )
            offer.status = OfferStatus.ACTIVE
            self.offers[offer.offer_id] = offer
    
    def create_offer_from_params(
        self,
        name: str,
        segment: str,
        base_price: float,
        data_quota: float = 0,
        voice_quota: float = 0,
        sms_quota: float = 0,
        throttle_speed: Optional[str] = None,
        promotions: List[Dict] = None,
        contract_period: int = 0,
        customer_type_str: str = "postpaid",
    ) -> Offer:
        """从参数创建套餐"""
        
        offer_id = f"OFFER_{uuid.uuid4().hex[:8].upper()}"
        
        price_plan = PricePlan(
            plan_id=f"PLAN_{uuid.uuid4().hex[:8].upper()}",
            name=f"{name}资费计划",
            base_price=base_price,
        )
        
        quota_rules = []
        if data_quota > 0:
            quota_rules.append(QuotaRule(
                rule_id=f"Q_{uuid.uuid4().hex[:6].upper()}",
                resource_type="data",
                quota_amount=data_quota,
                unit="GB",
            ))
        if voice_quota > 0:
            quota_rules.append(QuotaRule(
                rule_id=f"Q_{uuid.uuid4().hex[:6].upper()}",
                resource_type="voice",
                quota_amount=voice_quota,
                unit="minutes",
            ))
        if sms_quota > 0:
            quota_rules.append(QuotaRule(
                rule_id=f"Q_{uuid.uuid4().hex[:6].upper()}",
                resource_type="sms",
                quota_amount=sms_quota,
                unit="count",
            ))
        
        throttle_policies = []
        if throttle_speed:
            throttle_policies.append(ThrottlePolicy(
                policy_id=f"T_{uuid.uuid4().hex[:6].upper()}",
                condition="quota_exceeded",
                action=f"throttle_to_{throttle_speed}",
                parameters={"speed": throttle_speed},
            ))
        
        promo_list = []
        if promotions:
            for p in promotions:
                promo_list.append(Promotion(
                    promo_id=f"P_{uuid.uuid4().hex[:6].upper()}",
                    name=p.get("name", "Promotion"),
                    promo_type=p.get("type", "discount"),
                    value=p.get("value", 0),
                    duration_months=p.get("duration", 1),
                    conditions=p.get("conditions", {}),
                ))
        
        customer_type = CustomerType(customer_type_str) if customer_type_str in [e.value for e in CustomerType] else CustomerType.POSTPAID
        
        offer = Offer(
            offer_id=offer_id,
            name=name,
            description=f"面向{segment}用户的套餐",
            target_segment=segment,
            customer_type=customer_type,
            price_plan=price_plan,
            quota_rules=quota_rules,
            throttle_policies=throttle_policies,
            promotions=promo_list,
            contract_period=contract_period,
        )
        
        return offer
    
    def validate_offer(self, offer: Offer) -> Dict[str, Any]:
        """验证套餐合规性"""
        issues = []
        
        # 检查价格合理性
        if offer.price_plan.base_price < 0:
            issues.append("价格不能为负数")
        
        # 检查合约期
        if offer.contract_period < 0:
            issues.append("合约期不能为负数")
        if offer.contract_period > 36:
            issues.append("合约期不能超过36个月（监管要求）")
        
        # 检查限速策略
        for tp in offer.throttle_policies:
            if "Mbps" in tp.action:
                speed_str = tp.action.replace("throttle_to_", "").replace("Mbps", "")
                try:
                    speed = float(speed_str)
                    if speed < 0.128:
                        issues.append("限速不能低于128Kbps（用户体验最低要求）")
                except:
                    pass
        
        # 检查促销冲突
        discount_count = sum(1 for p in offer.promotions if p.promo_type == "discount")
        if discount_count > 3:
            issues.append("同一套餐折扣促销不能超过3个（财务控制）")
        
        offer.compliance_checked = True
        offer.compliance_issues = issues
        
        return {
            "offer_id": offer.offer_id,
            "valid": len(issues) == 0,
            "issues": issues,
            "check_time": datetime.now().isoformat(),
        }
    
    def simulate_customers(self, offer: Offer, num_customers: int = 100) -> Dict[str, Any]:
        """模拟用户使用新套餐的计费情况"""
        total_revenue = 0
        total_data_used = 0
        overage_count = 0
        satisfaction_score = 0
        
        data_quota = sum(q.quota_amount for q in offer.quota_rules if q.resource_type == "data")
        
        for i in range(num_customers):
            # 模拟用户行为
            monthly_data = random.gauss(data_quota * 0.8, data_quota * 0.3)
            monthly_data = max(0, monthly_data)
            
            monthly_revenue = offer.price_plan.base_price
            
            # 计算超出流量费用
            if monthly_data > data_quota:
                overage = monthly_data - data_quota
                overage_fee = overage * 5  # 5元/GB
                monthly_revenue += overage_fee
                overage_count += 1
            
            total_revenue += monthly_revenue
            total_data_used += monthly_data
            
            # 满意度估算
            satisfaction = 100
            if monthly_data > data_quota * 1.5:
                satisfaction -= 30
            elif monthly_data > data_quota:
                satisfaction -= 15
            if offer.price_plan.base_price > 100:
                satisfaction -= 10
            satisfaction_score += max(0, satisfaction)
        
        avg_revenue = total_revenue / num_customers
        avg_satisfaction = satisfaction_score / num_customers
        churn_risk = 100 - avg_satisfaction
        
        offer.estimated_arpu_impact = avg_revenue
        offer.estimated_churn_reduction = max(0, 20 - churn_risk * 0.3)
        
        return {
            "simulated_customers": num_customers,
            "total_monthly_revenue": round(total_revenue, 2),
            "avg_monthly_revenue_per_user": round(avg_revenue, 2),
            "avg_data_usage_gb": round(total_data_used / num_customers, 2),
            "data_quota_gb": data_quota,
            "overage_users": overage_count,
            "overage_rate": round(overage_count / num_customers * 100, 1),
            "avg_satisfaction_score": round(avg_satisfaction, 1),
            "estimated_churn_risk": round(churn_risk, 1),
        }
    
    def get_recent_charge_events(self, hours: int = 72) -> List[Dict]:
        """获取近期计费事件"""
        cutoff = datetime.now() - timedelta(hours=hours)
        events = []
        
        # 生成一些模拟的异常事件
        anomaly_types = [
            {"type": "duplicate_charge", "reason": "重复计费：同一事件被计费两次"},
            {"type": "wrong_rate", "reason": "错误费率：应用了错误的资费计划"},
            {"type": "boundary_error", "reason": "边界错误：流量刚好在阈值附近导致计算错误"},
            {"type": "time_zone_issue", "reason": "时区问题：跨时区漫游计费时间戳错误"},
        ]
        
        for i in range(20):
            event_time = datetime.now() - timedelta(hours=random.randint(0, hours))
            is_anomaly = random.random() < 0.3
            anomaly = random.choice(anomaly_types) if is_anomaly else None
            
            event = ChargeEvent(
                event_id=f"EVT_{uuid.uuid4().hex[:8].upper()}",
                customer_id=random.choice(list(self.customers.keys())),
                event_type="data_usage",
                resource_type="data",
                amount=random.uniform(0.1, 5.0),
                unit="GB",
                timestamp=event_time.isoformat(),
                rated_amount=random.uniform(0, 50),
                status="completed",
                anomaly_flag=is_anomaly,
                anomaly_reason=anomaly["reason"] if anomaly else "",
            )
            events.append(event.to_dict())
        
        return sorted(events, key=lambda x: x["timestamp"], reverse=True)
    
    def analyze_anomaly(self, events: List[Dict]) -> Dict[str, Any]:
        """分析计费异常"""
        anomaly_events = [e for e in events if e["anomaly_flag"]]
        
        if not anomaly_events:
            return {
                "anomaly_detected": False,
                "message": "近期未检测到明显计费异常",
            }
        
        # 根因分析
        reasons = {}
        for e in anomaly_events:
            reason = e.get("anomaly_reason", "unknown")
            reasons[reason] = reasons.get(reason, 0) + 1
        
        top_reason = max(reasons, key=reasons.get)
        affected_customers = list(set(e["customer_id"] for e in anomaly_events))
        total_overcharge = sum(e["rated_amount"] for e in anomaly_events)
        
        # 生成修复脚本（模拟）
        fix_script = f"""
-- 自动修复脚本生成于 {datetime.now().isoformat()}
-- 问题: {top_reason}
-- 影响用户: {len(affected_customers)} 人
-- 预估多收金额: {total_overcharge:.2f} 元

BEGIN TRANSACTION;

-- 1. 标记异常事件待复核
UPDATE charge_events 
SET status = 'under_review', 
    review_flag = true,
    review_reason = '{top_reason}'
WHERE event_id IN ({', '.join([f"'{e['event_id']}'" for e in anomaly_events[:5]])});

-- 2. 计算应退金额
INSERT INTO refund_queue (customer_id, amount, reason, status)
SELECT customer_id, rated_amount * 0.95, '{top_reason}', 'pending'
FROM charge_events 
WHERE anomaly_flag = true;

-- 3. 修复资费规则（临时方案）
-- 注意: 此修复需在测试环境验证后应用于生产
UPDATE rating_rules 
SET boundary_handling = 'inclusive', 
    last_modified = NOW()
WHERE rule_name LIKE '%threshold%';

COMMIT;
        """.strip()
        
        rollback_plan = f"""
-- 回滚预案
-- 如果修复导致新问题，执行以下回滚:

BEGIN TRANSACTION;

-- 1. 撤销退款标记
UPDATE refund_queue 
SET status = 'cancelled', cancel_reason = 'rollback_due_to_issue'
WHERE created_at > '{(datetime.now() - timedelta(hours=1)).isoformat()}';

-- 2. 恢复事件状态
UPDATE charge_events 
SET status = 'completed', review_flag = false
WHERE status = 'under_review';

COMMIT;
        """.strip()
        
        return {
            "anomaly_detected": True,
            "severity": "high" if len(anomaly_events) > 5 else "medium",
            "total_events_checked": len(events),
            "anomaly_events_count": len(anomaly_events),
            "affected_customers": len(affected_customers),
            "estimated_financial_impact": round(total_overcharge, 2),
            "root_cause": top_reason,
            "root_cause_frequency": reasons[top_reason],
            "all_reasons": reasons,
            "fix_script": fix_script,
            "rollback_plan": rollback_plan,
            "recommended_action": "立即执行修复脚本（建议先在影子环境验证）",
            "human_approval_required": True,
        }
    
    def get_competitor_offers(self) -> List[Dict]:
        """获取竞对套餐信息（模拟）"""
        return [
            {
                "competitor": "中国移动",
                "offer_name": "动感地带5G版",
                "monthly_price": 29,
                "data_gb": 100,
                "voice_minutes": 100,
                "throttle_policy": "不限速",
                "contract_months": 0,
                "special_perks": ["视频会员", "云盘空间"],
                "target_segment": "young",
            },
            {
                "competitor": "中国电信",
                "offer_name": "天翼超值卡",
                "monthly_price": 39,
                "data_gb": 80,
                "voice_minutes": 200,
                "throttle_policy": "超出后3Mbps",
                "contract_months": 6,
                "special_perks": ["宽带提速", "IPTV"],
                "target_segment": "family",
            },
            {
                "competitor": "中国联通",
                "offer_name": "沃派青春版",
                "monthly_price": 29,
                "data_gb": 100,
                "voice_minutes": 50,
                "throttle_policy": "不限速",
                "contract_months": 0,
                "special_perks": ["游戏加速", "定向免流"],
                "target_segment": "young",
            },
        ]
    
    def generate_counter_offer(
        self,
        competitor_offer: Dict,
        strategy: str = "match_plus",
    ) -> Dict[str, Any]:
        """生成反制套餐方案"""
        
        base = competitor_offer["monthly_price"]
        
        if strategy == "match_plus":
            # 同价加码策略
            our_price = base
            our_data = competitor_offer["data_gb"] * 1.2
            our_voice = competitor_offer["voice_minutes"] * 1.5
            perks = competitor_offer.get("special_perks", []) + ["5G极速服务", "专属客服"]
        elif strategy == "undercut":
            # 低价渗透策略
            our_price = base * 0.85
            our_data = competitor_offer["data_gb"]
            our_voice = competitor_offer["voice_minutes"]
            perks = ["首年7折", "老用户专属"]
        else:  # premium
            # 高端差异化策略
            our_price = base * 1.3
            our_data = competitor_offer["data_gb"] * 2
            our_voice = 500
            perks = ["全球漫游", "机场贵宾厅", "专属号码"]
        
        # 财务模型
        estimated_acquisition = random.randint(5000, 15000)
        revenue_per_user = our_price
        cost_per_user = our_price * 0.6  # 网络成本约60%
        margin = revenue_per_user - cost_per_user
        total_monthly_margin = margin * estimated_acquisition
        
        #  cannibalization风险
        cannibalization_risk = random.uniform(5, 20)
        
        counter_offer = self.create_offer_from_params(
            name=f"反制-{competitor_offer['competitor']}-{strategy}",
            segment=competitor_offer["target_segment"],
            base_price=round(our_price, 2),
            data_quota=round(our_data, 0),
            voice_quota=our_voice,
            contract_period=0 if strategy == "undercut" else 12,
        )
        
        return {
            "strategy": strategy,
            "strategy_name": {
                "match_plus": "同价加码 (Match+)",
                "undercut": "低价渗透 (Undercut)",
                "premium": "高端差异化 (Premium)",
            }.get(strategy, strategy),
            "counter_offer": counter_offer.to_dict(),
            "comparison": {
                "their_price": base,
                "our_price": round(our_price, 2),
                "their_data": competitor_offer["data_gb"],
                "our_data": round(our_data, 0),
                "their_voice": competitor_offer["voice_minutes"],
                "our_voice": our_voice,
            },
            "financial_model": {
                "estimated_new_acquisitions": estimated_acquisition,
                "revenue_per_user_monthly": round(revenue_per_user, 2),
                "cost_per_user_monthly": round(cost_per_user, 2),
                "margin_per_user_monthly": round(margin, 2),
                "total_monthly_margin_k": round(total_monthly_margin / 1000, 1),
                "break_even_months": round(3 + random.uniform(0, 3), 1),
            },
            "risk_assessment": {
                "cannibalization_risk_percent": round(cannibalization_risk, 1),
                "network_capacity_risk": "medium" if our_data > 100 else "low",
                "margin_pressure": "high" if strategy == "undercut" else "medium",
            },
            "recommended": strategy == "match_plus",
        }


# 全局BSS服务实例
bss_service = BSSMockService()
