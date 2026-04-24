# AlphaBSS Agent - Agentic BSS原型

## 概述

基于Amdocs amAIz Studio和Salesforce Agentforce交互模式复现的Agentic BSS原型系统。

## 快速启动

```bash
# 安装依赖
pip install -r requirements.txt

# 启动应用
streamlit run app.py

# 打开浏览器访问 http://localhost:8501
```

## 三大演示场景

### 场景A: 自然语言创建套餐
输入示例:
```
给我创建一个面向年轻人的5G视频套餐，月费39元，包含50GB定向流量（抖音/快手/B站），超出后限速1Mbps，首月半价，合约期12个月
```

### 场景B: 智能故障诊断
输入示例:
```
过去3天有大量用户投诉流量扣费异常，帮我诊断
```

### 场景C: 竞品套餐智能应对
输入示例:
```
竞对中国移动刚刚推出了29元100GB不限速套餐，我们需要48小时内应对
```

## 技术栈

- Streamlit (Web UI)
- Python/FastAPI (后端骨架)
- ReAct推理模式 (Agent大脑)
- Mock BSS服务 (模拟电信业务系统)

## 文件结构

```
amdocs_alpha_bss/
├── app.py              # Streamlit主应用
├── agent_engine.py     # Agent推理引擎
├── bss_mock.py         # BSS Mock服务
├── requirements.txt    # 依赖
└── README.md           # 说明
```

## 状态

🚧 原型阶段 - 用于演示和概念验证
