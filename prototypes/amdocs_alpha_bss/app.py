"""
AlphaBSS Agent - Streamlit Web Application
模仿Amdocs amAIz Studio + Salesforce Agent Builder 交互风格
深色科技主题，Agent思考过程可视化
"""

import json
import time
import streamlit as st
from agent_engine import AlphaBSSAgent, ThoughtType
from bss_mock import bss_service


# ============================================================
# 页面配置与样式
# ============================================================

st.set_page_config(
    page_title="AlphaBSS Agent - Agentic BSS Platform",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 自定义CSS - 深色科技主题（模仿Amdocs/Salesforce风格）
st.markdown("""
<style>
    /* 全局主题 */
    .stApp {
        background-color: #0a0e17;
        color: #e0e6ed;
    }
    
    /* 侧边栏 */
    .css-1d391kg, .css-12oz5g7 {
        background-color: #111827;
    }
    
    /* 主标题 */
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #00d4aa;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }
    
    .sub-title {
        font-size: 1rem;
        color: #6b7280;
        margin-bottom: 2rem;
    }
    
    /* Agent卡片 */
    .agent-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    
    /* 思考过程 */
    .thought-box {
        background-color: #1e293b;
        border-left: 3px solid #00d4aa;
        border-radius: 0 8px 8px 0;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.9rem;
    }
    
    .thought-understand { border-left-color: #3b82f6; }
    .thought-plan { border-left-color: #8b5cf6; }
    .thought-retrieve { border-left-color: #f59e0b; }
    .thought-analyze { border-left-color: #ec4899; }
    .thought-decide { border-left-color: #00d4aa; }
    .thought-execute { border-left-color: #10b981; }
    .thought-verify { border-left-color: #06b6d4; }
    .thought-reflect { border-left-color: #ef4444; }
    
    /* 行动标签 */
    .action-badge {
        display: inline-block;
        background-color: #1e40af;
        color: #dbeafe;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 8px;
    }
    
    /* 状态指示器 */
    .status-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        margin-right: 6px;
    }
    .status-active { background-color: #10b981; box-shadow: 0 0 6px #10b981; }
    .status-pending { background-color: #f59e0b; }
    .status-error { background-color: #ef4444; }
    
    /* 结果卡片 */
    .result-card {
        background: linear-gradient(135deg, #064e3b 0%, #065f46 100%);
        border: 1px solid #059669;
        border-radius: 12px;
        padding: 1.5rem;
        margin-top: 1rem;
    }
    
    .result-warning {
        background: linear-gradient(135deg, #713f12 0%, #854d0e 100%);
        border: 1px solid #ca8a04;
    }
    
    /* 输入框 */
    .stTextInput > div > div > input {
        background-color: #1e293b;
        color: #e0e6ed;
        border: 1px solid #475569;
        border-radius: 8px;
    }
    
    /* 按钮 */
    .stButton > button {
        background: linear-gradient(90deg, #059669 0%, #00d4aa 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        font-weight: 600;
    }
    
    .stButton > button:hover {
        background: linear-gradient(90deg, #047857 0%, #00b894 100%);
        box-shadow: 0 4px 12px rgba(0, 212, 170, 0.3);
    }
    
    /* 表格 */
    .stDataFrame {
        background-color: #1e293b;
    }
    
    /* 代码块 */
    .stCode {
        background-color: #0f172a;
        border: 1px solid #334155;
        border-radius: 8px;
    }
    
    /* 指标卡片 */
    .metric-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #00d4aa;
    }
    
    .metric-label {
        font-size: 0.8rem;
        color: #6b7280;
        margin-top: 0.3rem;
    }
    
    /* 进度条 */
    .stProgress > div > div {
        background-color: #00d4aa;
    }
    
    /* 隐藏默认元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* 滚动条 */
    ::-webkit-scrollbar {
        width: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #0f172a;
    }
    ::-webkit-scrollbar-thumb {
        background: #334155;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #475569;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 初始化
# ============================================================

if "agent" not in st.session_state:
    st.session_state.agent = AlphaBSSAgent(bss_service)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "show_thinking" not in st.session_state:
    st.session_state.show_thinking = True

if "scenario_mode" not in st.session_state:
    st.session_state.scenario_mode = "auto"


# ============================================================
# 侧边栏
# ============================================================

with st.sidebar:
    st.markdown("<div style='text-align:center; margin-bottom:2rem;'>"
                "<div style='font-size:1.8rem; font-weight:700; color:#00d4aa;'>AlphaBSS Agent</div>"
                "<div style='font-size:0.8rem; color:#6b7280; margin-top:0.3rem;'>Network-Aware Agentic Platform</div>"
                "<div style='font-size:0.7rem; color:#374151; margin-top:0.2rem;'>v0.1.0-alpha | Huawei Software BU</div>"
                "</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Agent状态
    st.markdown("### 🤖 Agent Status")
    st.markdown("<span class='status-dot status-active'></span> **Online** | Model: Claude-3.5-Sonnet", unsafe_allow_html=True)
    st.markdown("<span class='status-dot status-active'></span> **BSS Mock** | Connected", unsafe_allow_html=True)
    st.markdown("<span class='status-dot status-active'></span> **Ontology** | v0.1-lite loaded", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 设置
    st.markdown("### ⚙️ Settings")
    st.session_state.show_thinking = st.toggle("Show Agent Thinking", value=True)
    st.session_state.show_actions = st.toggle("Show Actions Log", value=True)
    
    scenario_options = {
        "auto": "🎯 Auto Detect",
        "offer_creation": "📱 Offer Creation",
        "troubleshooting": "🔧 Troubleshooting",
        "competitive_response": "⚔️ Competitive Response",
    }
    selected = st.selectbox("Scenario Override", options=list(scenario_options.keys()), format_func=lambda x: scenario_options[x])
    st.session_state.scenario_mode = selected
    
    st.markdown("---")
    
    # 快速示例
    st.markdown("### 🚀 Quick Presets")
    
    presets = {
        "创建5G视频套餐": "给我创建一个面向年轻人的5G视频套餐，月费39元，包含50GB定向流量（抖音/快手/B站），超出后限速1Mbps，首月半价，合约期12个月",
        "流量扣费异常": "过去3天有大量用户投诉流量扣费异常，帮我诊断",
        "竞对29元套餐": "竞对中国移动刚刚推出了29元100GB不限速套餐，我们需要48小时内应对",
        "创建家庭套餐": "创建一个全家享5G套餐，月费129元，包含100GB流量和500分钟通话",
    }
    
    for label, query in presets.items():
        if st.button(label, use_container_width=True):
            st.session_state.preset_query = query
            st.rerun()
    
    st.markdown("---")
    st.markdown("<div style='font-size:0.7rem; color:#374151; text-align:center;'>"
                "Inspired by Amdocs amAIz & Salesforce Agentforce<br>"
                "Built with Kimi Code | 45-Day Sprint</div>", unsafe_allow_html=True)


# ============================================================
# 主界面
# ============================================================

st.markdown("<div class='main-title'>AlphaBSS Agent</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-title'>自然语言驱动的电信BSS智能代理平台 | 说人话，Agent帮你干</div>", unsafe_allow_html=True)

# 输入区域
col1, col2 = st.columns([6, 1])

with col1:
    default_query = st.session_state.get("preset_query", "")
    user_input = st.text_input(
        "",
        value=default_query,
        placeholder="描述你的BSS需求，例如：创建一个面向年轻人的5G视频套餐，月费39元...",
        key="user_query",
    )
    if "preset_query" in st.session_state:
        del st.session_state["preset_query"]

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    run_button = st.button("🚀 Execute", use_container_width=True)


# ============================================================
# 处理逻辑
# ============================================================

if run_button and user_input:
    with st.spinner("Agent is thinking..."):
        # 执行Agent推理
        scenario = st.session_state.scenario_mode
        response = st.session_state.agent.process(user_input, scenario_type=scenario)
        
        # 添加到历史
        st.session_state.chat_history.append({
            "query": user_input,
            "response": response,
            "timestamp": time.time(),
        })


# ============================================================
# 显示结果
# ============================================================

if st.session_state.chat_history:
    latest = st.session_state.chat_history[-1]
    resp = latest["response"]
    
    # 显示Agent思考过程
    if st.session_state.show_thinking and resp.thoughts:
        st.markdown("### 🧠 Agent Thinking Process")
        
        # 思考进度条
        progress = st.progress(1.0)
        
        for thought in resp.thoughts:
            thought_class = f"thought-{thought.thought_type.value}"
            confidence_color = "#10b981" if thought.confidence > 0.9 else "#f59e0b" if thought.confidence > 0.7 else "#ef4444"
            
            st.markdown(f"""
            <div class='thought-box {thought_class}'>
                <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:0.3rem;'>
                    <span style='font-weight:600; color:#94a3b8; font-size:0.8rem; text-transform:uppercase;'>
                        {thought.thought_type.value}
                    </span>
                    <span style='font-size:0.75rem; color:{confidence_color}; font-weight:600;'>
                        conf: {thought.confidence:.0%}
                    </span>
                </div>
                <div style='color:#e2e8f0; line-height:1.5;'>{thought.content}</div>
            </div>
            """, unsafe_allow_html=True)
    
    # 显示Actions
    if st.session_state.show_actions and resp.actions:
        with st.expander(f"📋 Actions Taken ({len(resp.actions)} operations, {resp.total_duration_ms}ms)"):
            for action in resp.actions:
                status_icon = "✅" if action.status == "completed" else "⏳" if action.status == "pending" else "❌"
                st.markdown(f"""
                <div style='background-color:#1e293b; border-radius:6px; padding:0.6rem; margin:0.3rem 0;'>
                    <span class='action-badge'>{action.action_type.value}</span>
                    <span style='color:#e2e8f0;'>{action.description}</span>
                    <span style='float:right; color:#6b7280; font-size:0.8rem;'>
                        {status_icon} {action.duration_ms}ms
                    </span>
                </div>
                """, unsafe_allow_html=True)
                
                if action.result:
                    with st.container():
                        st.json(action.result)
    
    # 显示最终输出
    output = resp.final_output
    output_type = output.get("type", "unknown")
    
    st.markdown("---")
    st.markdown("### 📊 Execution Result")
    
    # 顶部指标
    cols = st.columns(4)
    metrics = [
        ("Agent Version", resp.agent_version, "🔧"),
        ("Total Time", f"{resp.total_duration_ms}ms", "⏱️"),
        ("Thinking Steps", f"{len(resp.thoughts)} steps", "🧠"),
        ("Actions", f"{len(resp.actions)} ops", "⚡"),
    ]
    for col, (label, value, icon) in zip(cols, metrics):
        col.markdown(f"""
        <div class='metric-card'>
            <div class='metric-value'>{icon} {value}</div>
            <div class='metric-label'>{label}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # 场景特定展示
    if output_type == "offer_creation":
        _display_offer_creation(output)
    elif output_type == "troubleshooting":
        _display_troubleshooting(output)
    elif output_type == "competitive_response":
        _display_competitive_response(output)
    else:
        st.info(output.get("message", "No output available"))


def _display_offer_creation(output):
    """展示套餐创建结果"""
    offer = output.get("offer", {})
    validation = output.get("validation", {})
    simulation = output.get("simulation", {})
    rec = output.get("recommendation", {})
    
    # 推荐状态
    is_approved = rec.get("action") == "approve"
    card_class = "result-card" if is_approved else "result-card result-warning"
    status_icon = "✅" if is_approved else "⚠️"
    
    st.markdown(f"""
    <div class='{card_class}'>
        <div style='font-size:1.3rem; font-weight:700; margin-bottom:0.5rem;'>
            {status_icon} {offer.get('name', 'Unknown')}
        </div>
        <div style='color:#94a3b8; font-size:0.9rem;'>
            Offer ID: <code>{offer.get('offer_id', 'N/A')}</code> | 
            Status: <span style='color:{"#10b981" if is_approved else "#f59e0b"}; font-weight:600;'>
                {rec.get('action', 'unknown').upper()}
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 套餐详情
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 💰 Price Plan")
        price = offer.get("price_plan", {})
        st.markdown(f"""
        - **Base Price**: {price.get('base_price', 0)} {price.get('currency', 'CNY')}/{price.get('billing_cycle', 'monthly')}
        - **Contract Period**: {offer.get('contract_period', 0)} months
        - **Target Segment**: {offer.get('target_segment', 'N/A')}
        - **Customer Type**: {offer.get('customer_type', 'N/A')}
        """)
        
        st.markdown("#### 📦 Quota Rules")
        for rule in offer.get("quota_rules", []):
            st.markdown(f"- **{rule['resource_type'].upper()}**: {rule['quota_amount']} {rule['unit']}")
        
        if offer.get("throttle_policies"):
            st.markdown("#### 🐢 Throttle Policies")
            for tp in offer.get("throttle_policies", []):
                st.markdown(f"- When **{tp['condition']}** → {tp['action']}")
        
        if offer.get("promotions"):
            st.markdown("#### 🎁 Promotions")
            for promo in offer.get("promotions", []):
                st.markdown(f"- **{promo['name']}**: {promo['promo_type']} ({promo['value']})")
    
    with col2:
        st.markdown("#### ✅ Compliance Check")
        if validation.get("valid"):
            st.success("All compliance checks passed!")
        else:
            st.warning(f"Issues found: {len(validation.get('issues', []))}")
            for issue in validation.get("issues", []):
                st.markdown(f"- ⚠️ {issue}")
        
        st.markdown("#### 📈 Simulation Results (n=100)")
        
        sim_cols = st.columns(3)
        sim_cols[0].metric("Avg ARPU", f"¥{simulation.get('avg_monthly_revenue_per_user', 0):.2f}")
        sim_cols[1].metric("Overage Rate", f"{simulation.get('overage_rate', 0)}%")
        sim_cols[2].metric("Satisfaction", f"{simulation.get('avg_satisfaction_score', 0)}/100")
        
        st.markdown(f"""
        - **Total Monthly Revenue**: ¥{simulation.get('total_monthly_revenue', 0):,.2f}
        - **Avg Data Usage**: {simulation.get('avg_data_usage_gb', 0):.1f} GB / {simulation.get('data_quota_gb', 0)} GB quota
        - **Overage Users**: {simulation.get('overage_users', 0)} ({simulation.get('overage_rate', 0)}%)
        - **Churn Risk**: {simulation.get('estimated_churn_risk', 0)}%
        """)
    
    # JSON导出
    with st.expander("📄 Raw JSON Output"):
        st.json(output)


def _display_troubleshooting(output):
    """展示故障诊断结果"""
    analysis = output.get("analysis", {})
    events = output.get("events_sample", [])
    rec = output.get("recommendation", {})
    
    anomaly_detected = analysis.get("anomaly_detected", False)
    card_class = "result-card result-warning" if anomaly_detected else "result-card"
    status_icon = "🚨" if anomaly_detected else "✅"
    
    st.markdown(f"""
    <div class='{card_class}'>
        <div style='font-size:1.3rem; font-weight:700; margin-bottom:0.5rem;'>
            {status_icon} Anomaly Detection: {'ALERT' if anomaly_detected else 'CLEAR'}
        </div>
        <div style='color:#94a3b8; font-size:0.9rem;'>
            Severity: <span style='color:{"#ef4444" if analysis.get("severity") == "high" else "#f59e0b"}; font-weight:600;'>
                {analysis.get('severity', 'N/A').upper()}
            </span> | 
            Events Checked: {analysis.get('total_events_checked', 0)}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if anomaly_detected:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🔍 Root Cause Analysis")
            st.error(f"**{analysis.get('root_cause', 'Unknown')}**")
            st.markdown(f"""
            - **Frequency**: {analysis.get('root_cause_frequency', 0)} occurrences
            - **Affected Customers**: {analysis.get('affected_customers', 0)}
            - **Financial Impact**: ¥{analysis.get('estimated_financial_impact', 0):,.2f}
            """)
            
            st.markdown("#### 📋 All Detected Issues")
            for reason, count in analysis.get("all_reasons", {}).items():
                st.markdown(f"- {reason}: **{count}** times")
        
        with col2:
            st.markdown("#### 🔧 Auto-Generated Fix Script")
            st.code(analysis.get("fix_script", "-- No script generated --"), language="sql")
            
            st.markdown("#### 🔄 Rollback Plan")
            st.code(analysis.get("rollback_plan", "-- No rollback plan --"), language="sql")
        
        st.markdown("---")
        st.markdown(f"**🎯 Recommended Action**: {analysis.get('recommended_action', 'N/A')}")
        
        if analysis.get("human_approval_required"):
            col_a, col_d = st.columns(2)
            with col_a:
                st.button("✅ Approve & Execute Fix", type="primary", use_container_width=True)
            with col_d:
                st.button("❌ Deny - Escalate to Human", use_container_width=True)
    
    # 事件样本
    with st.expander(f"📊 Recent Charge Events ({len(events)} shown)"):
        st.dataframe(events, use_container_width=True)
    
    with st.expander("📄 Raw JSON Output"):
        st.json(output)


def _display_competitive_response(output):
    """展示竞品应对结果"""
    target = output.get("target_competitor", {})
    strategies = output.get("strategies", [])
    recommended = output.get("recommended_strategy", {})
    rec = output.get("recommendation", {})
    
    st.markdown(f"""
    <div class='result-card'>
        <div style='font-size:1.3rem; font-weight:700; margin-bottom:0.5rem;'>
            ⚔️ Competitive Response Analysis
        </div>
        <div style='color:#94a3b8; font-size:0.9rem;'>
            Target: <strong>{target.get('competitor', 'N/A')}</strong> - {target.get('offer_name', 'N/A')} | 
            Their Price: ¥{target.get('monthly_price', 0)}/month
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 竞对信息
    col1, col2 = st.columns([1, 3])
    with col1:
        st.markdown("#### 🎯 Target Competitor")
        st.markdown(f"""
        **{target.get('competitor', 'N/A')}**
        - **Plan**: {target.get('offer_name', 'N/A')}
        - **Price**: ¥{target.get('monthly_price', 0)}/mo
        - **Data**: {target.get('data_gb', 0)} GB
        - **Voice**: {target.get('voice_minutes', 0)} min
        - **Throttle**: {target.get('throttle_policy', 'N/A')}
        - **Contract**: {target.get('contract_months', 0)} mo
        """)
    
    with col2:
        st.markdown("#### 📊 Comparison Matrix")
        
        comparison_data = []
        for s in strategies:
            comp = s.get("comparison", {})
            fin = s.get("financial_model", {})
            risk = s.get("risk_assessment", {})
            comparison_data.append({
                "Strategy": s.get("strategy_name", "N/A"),
                "Our Price": f"¥{comp.get('our_price', 0)}",
                "Our Data": f"{comp.get('our_data', 0)}GB",
                "Est. Acquisitions": fin.get("estimated_new_acquisitions", 0),
                "Monthly Margin": f"¥{fin.get('total_monthly_margin_k', 0)}K",
                "Break-even": f"{fin.get('break_even_months', 0)}mo",
                "Cannibalization": f"{risk.get('cannibalization_risk_percent', 0)}%",
                "Recommended": "✅" if s.get("recommended") else "",
            })
        
        st.dataframe(comparison_data, use_container_width=True, hide_index=True)
    
    # 推荐策略详情
    st.markdown("---")
    st.markdown("### 🏆 Recommended Strategy")
    
    rec_strategy = recommended.get("strategy_name", "N/A")
    rec_offer = recommended.get("counter_offer", {})
    rec_fin = recommended.get("financial_model", {})
    rec_risk = recommended.get("risk_assessment", {})
    
    st.success(f"**{rec_strategy}** | Confidence: {rec.get('confidence', 0):.0%}")
    
    cols = st.columns(4)
    cols[0].metric("New Acquisitions", f"{rec_fin.get('estimated_new_acquisitions', 0):,}")
    cols[1].metric("Revenue/User", f"¥{rec_fin.get('revenue_per_user_monthly', 0):.2f}")
    cols[2].metric("Monthly Margin", f"¥{rec_fin.get('total_monthly_margin_k', 0)}K")
    cols[3].metric("Break-even", f"{rec_fin.get('break_even_months', 0)}mo")
    
    with st.expander("📋 Counter-Offer Details"):
        st.json(rec_offer)
    
    with st.expander("⚠️ Risk Assessment"):
        st.json(rec_risk)
    
    st.markdown("---")
    st.markdown(f"**🎯 Recommended Action**: {rec.get('reasoning', 'N/A')}")
    st.markdown(f"**⏰ Deadline**: {rec.get('deadline', 'N/A')}")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.button("🚀 Launch Counter-Offer", type="primary", use_container_width=True)
    with col_b:
        st.button("📊 Deep Dive Analysis", use_container_width=True)
    
    with st.expander("📄 Raw JSON Output"):
        st.json(output)


# ============================================================
# 历史记录
# ============================================================

if len(st.session_state.chat_history) > 1:
    st.markdown("---")
    st.markdown("### 📚 Session History")
    
    for i, item in enumerate(reversed(st.session_state.chat_history[:-1]), 1):
        with st.expander(f"#{len(st.session_state.chat_history)-i}: {item['query'][:60]}..."):
            st.markdown(f"**Query**: {item['query']}")
            st.markdown(f"**Type**: {item['response'].final_output.get('type', 'unknown')}")
            st.markdown(f"**Duration**: {item['response'].total_duration_ms}ms")
            st.json(item['response'].final_output)
