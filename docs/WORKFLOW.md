# VAC 协同工作流与通信协议
## Virtual Architecture Committee - Workflow & Protocol Design

---

## 一、通信协议 VACP（VAC Protocol）

### 1.1 消息 Schema

所有 Agent 间通信采用结构化消息，确保机器可读与人可理解：

```yaml
Message:
  message_id: uuid          # 全局唯一标识
  timestamp: iso8601        # UTC 时间戳
  thread_id: uuid           # 会话线程（用于追踪同一议题）
  
  header:
    from: agent_id          # 发送方
    to: agent_id | "broadcast" | "ceo"  # 接收方
    message_type: enum      # 消息类型（见下文）
    priority: 1-5           # 1=Critical, 5=Low
    
  body:
    topic: str              # 议题名称
    content: dict           # 具体载荷（类型相关）
    evidence: list          # 支撑证据/数据
    confidence: 0.0-1.0     # 置信度
    
  footer:
    signature: agent_sig    # Agent 数字签名（模拟）
    requires_response: bool # 是否需要回应
    deadline: iso8601       # 响应截止时间
```

### 1.2 消息类型枚举

| 类型 | 代码 | 说明 | 流向 |
|------|------|------|------|
| **STRATEGY** | `STR` | 战略目标下发 | CEO → All |
| **TASK** | `TSK` | 任务分派 | CEO → Agent |
| **ANALYSIS** | `ANA` | 分析报告 | Agent → CEO |
| **PROPOSAL** | `PROP` | 方案提案 | Agent → All |
| **REVIEW** | `REV` | 评审意见 | Agent → Agent/CEO |
| **OBJECTION** | `OBJ` | 异议/反对 | Agent → All |
| **CONSENSUS** | `CON` | 共识达成 | Consensus Engine → All |
| **ARBITRATION** | `ARB` | 仲裁决定 | CEO → All |
| **DECISION** | `DEC` | 最终决策 | CEO → All |
| **EXECUTE** | `EXE` | 执行指令 | CEO → All |

### 1.3 通信拓扑规则

```
规则集：
1. CEO 可向任何 Agent 发送任何类型消息
2. Agent 默认向 CEO 汇报（星型模式）
3. Agent 间直接通信仅限以下场景：
   - PROPOSAL 需要跨领域评审时
   - OBJECTION 需要回应时
   - 进入 Deliberation Mode 时
4. 所有消息通过 Message Bus 路由，CEO 拥有全量读取权
5. 紧急消息（Priority=1）可绕过正常队列
```

---

## 二、工作流模式

### 2.1 模式一：标准架构评审流程 (Standard Review)

适用于常规架构决策，如技术选型、模块设计等。

```
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│  START  │───▶│  PHASE  │───▶│  PHASE  │───▶│  PHASE  │───▶│   END   │
│         │    │   1     │    │   2     │    │   3     │    │         │
│ 输入议题  │    │ 战略解码 │    │ 并行分析 │    │ 共识决策 │    │ 输出蓝图 │
└─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘
                   │               │               │
                   ▼               ▼               ▼
              CEO 分解任务     五 Agent        共识引擎
              下发 Task      并行 Analysis     + CEO 仲裁
```

**Phase 1: 战略解码（Strategic Decomposition）**
- 输入：原始议题（如"构建下一代 AI 原生客服平台"）
- CEO Agent 执行：
  1. 意图识别与澄清
  2. 利益相关方映射
  3. 分解为 3-5 个子任务包
  4. 评估各 Agent 专长匹配度
  5. 下发 Task 消息

**Phase 2: 并行分析（Parallel Analysis）**
- 各 Agent 独立工作，输出 Analysis 报告
- 关键规则：
  - 每个 Agent 必须包含"竞对视角"段落
  - 必须给出 Confidence Score
  - 必须在 Deadline 前提交

**Phase 3: 共识决策（Consensus Decision）**
- 共识引擎计算初步结果
- 若分歧率 < 20%：自动生成 CON 消息，进入执行
- 若分歧率 20%-40%：进入 Deliberation 子流程
- 若分歧率 > 40%：CEO 强制进入 Arbitration

---

### 2.2 模式二：深度审议流程 (Deep Deliberation)

适用于高争议性、高风险或战略级决策。

```
┌─────────┐
│ 分歧触发 │
└────┬────┘
     ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│ Round 1     │───▶│ Round 2     │───▶│ Round 3     │
│ 观点陈述     │     │ 交叉质询     │     │ 修正提案     │
│ (Opening)   │     │ (Cross-Ex)  │     │ (Revision)  │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                          ┌────────────────────┘
                          ▼
                   ┌─────────────┐
                   │ CEO 最终   │
                   │ Arbitration │
                   └─────────────┘
```

**Round 1: 观点陈述**
- 各 Agent 用 3 分钟（模拟）陈述核心观点
- 必须包含：建议方案 + 关键论据 + 风险清单

**Round 2: 交叉质询**
- Agent 间直接对话（Mesh 模式）
- 可发送 OBJECTION 消息，被质询方必须回应
- CEO 旁听，记录关键争议点

**Round 3: 修正提案**
- 各 Agent 基于质询反馈，修正初始提案
- 输出 Final Proposal

**CEO Arbitration**
- CEO 综合全部信息，输出 ARB 消息
- 必须包含：决策结论 + 关键权衡理由 + 风险兜底措施

---

### 2.3 模式三：紧急响应流程 (Emergency Response)

适用于安全事件、竞对重大发布、技术故障等紧急场景。

```
┌─────────┐
│ 紧急事件 │
└────┬────┘
     ▼
┌─────────────┐
│ CEO 激活    │
│ 战时模式    │
└──────┬──────┘
       ▼
┌─────────────────────────────────────┐
│ 并行紧急评估（所有 Agent 同步在线）    │
│                                     │
│  CTO: 技术影响      CPO: 产品影响     │
│  CDO: 数据/AI 影响   CISO: 安全影响   │
│  CMO: 市场影响                       │
└─────────────────────────────────────┘
       │
       ▼
┌─────────────┐
│ CEO 30分钟  │
│ 内最终决策   │
└─────────────┘
```

---

## 三、共识引擎算法

### 3.1 基础共识计算

```python
def compute_consensus(proposals: List[Proposal]) -> ConsensusResult:
    """
    加权共识计算
    """
    # 1. 提取所有 Agent 的投票
    votes = {p.agent_id: p.vote for p in proposals}
    
    # 2. 动态权重（基于历史准确率）
    weights = {agent_id: get_historical_accuracy(agent_id) 
               for agent_id in votes.keys()}
    
    # 3. 加权得分
    weighted_scores = {}
    for option in all_options:
        score = sum(
            weights[agent] * votes[agent].get(option, 0)
            for agent in votes.keys()
        )
        weighted_scores[option] = score
    
    # 4. 分歧率计算
    disagreement_rate = 1 - (max(weighted_scores.values()) / sum(weighted_scores.values()))
    
    # 5. 置信度聚合
    aggregated_confidence = geometric_mean([p.confidence for p in proposals])
    
    return ConsensusResult(
        winner=max(weighted_scores, key=weighted_scores.get),
        scores=weighted_scores,
        disagreement_rate=disagreement_rate,
        confidence=aggregated_confidence
    )
```

### 3.2 升级规则

| 分歧率 | 置信度 | 处理方式 |
|--------|--------|----------|
| < 20% | > 0.8 | 自动共识，CEO 备案 |
| < 20% | ≤ 0.8 | 弱共识，CEO 快速确认 |
| 20%-40% | Any | 进入 Deliberation |
| > 40% | Any | CEO 强制 Arbitration |

---

## 四、竞对感知机制

每个 Agent 在输出分析时，必须回答以下问题：

```yaml
competitive_intelligence:
  direct_competitor: "直接竞争对手名称"
  their_likely_approach: "对手最可能采用的技术/产品路径"
  our_differentiation: "我们的差异化优势（必须存在）"
  moat_building: "此决策如何加深护城河"
  window_of_opportunity: "市场窗口期（月）"
  if_we_dont: "如果我们不做这个决策，6 个月后会怎样"
```

CEO Agent 会专门评估"竞对视角"段落的质量，若缺失或薄弱，退回要求补充。

---

## 五、执行与反馈闭环

### 5.1 决策 → 执行链路

```
Decision (CEO)
    │
    ▼
Action Items (自动提取)
    │
    ├──▶ 技术任务  →  CTO Agent 跟踪
    ├──▶ 产品任务  →  CPO Agent 跟踪
    ├──▶ 数据任务  →  CDO Agent 跟踪
    ├──▶ 安全任务  →  CISO Agent 跟踪
    └──▶ 市场任务  →  CMO Agent 跟踪
    │
    ▼
Progress Sync (每周)
    │
    ▼
Outcome Review (每月)
    │
    ▼
Lessons Learned → 更新长期记忆 → 调整 Agent 权重
```

### 5.2 反馈闭环

- **短期反馈**：任务完成质量评分（1-5）
- **中期反馈**：架构决策 3 个月后的实际效果
- **长期反馈**：产品上线 6-12 个月后的市场表现

这些反馈用于：
1. 更新 Agent 的历史准确率
2. 调优共识引擎的权重
3. 丰富长期记忆中的"成功/失败模式"

---

*"Process is the architecture of decision-making."*
