# Agentic BSS Platform v0.2-alpha

**Network-Aware Agentic BSS Platform for Global Telecom Operators**

A full-stack, runnable simulation of an Agentic Business Support System (BSS) converging network intelligence with BSS intelligence. Built as a strategic response to Amdocs aOS, Totogi BSS Magic, and Salesforce Agentforce.

---

## Architecture Overview

```
+------------------+     +------------------+     +------------------+
|   Frontend SPA   |<--->|  FastAPI Backend |<--->|   SQLite DB      |
|  (HTML/JS/CSS)   |     |  (Python 3.14)   |     |  agenticbss.db   |
+------------------+     +------------------+     +------------------+
         |                        |
         |            +-----------+-----------+
         |            |                       |
   REST API    Agent System          BPM Engine
   /api/chat    (ReAct loop)         (State machine)
   /api/offers  - OfferAgent         - OfferCreation WF
   /api/anom.   - AssuranceAgent     - AnomalyRemediation WF
   /api/strat.  - StrategyAgent
   /api/wfs     - GuardianAgent
```

---

## Tech Stack

| Layer        | Technology                           |
|--------------|--------------------------------------|
| Backend      | Python 3.14, FastAPI, Pydantic v2    |
| Database     | SQLite3 (stdlib, zero-config)        |
| BPM/Workflow | Custom state-machine engine          |
| Agents       | ReAct pattern, observable reasoning  |
| Frontend     | Single-file SPA (HTML5/CSS3/JS)      |
| Transport    | REST API + CORS                      |

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the platform
python run.py

# 3. Open browser
http://localhost:8000
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Service health check |
| POST | `/api/chat/send` | Natural language gateway |
| GET | `/api/offers` | List all offers |
| POST | `/api/offers` | Create offer + start BPM workflow |
| GET | `/api/anomalies` | List detected anomalies |
| POST | `/api/anomalies/{id}/approve` | Guardian approval gate |
| GET | `/api/strategies` | List competitive strategies |
| GET | `/api/workflows` | List BPM instances |
| POST | `/api/workflows/start` | Start a workflow |
| POST | `/api/workflows/{id}/action` | Transition workflow |
| POST | `/api/workflows/{id}/approve` | Approve/Reject workflow |
| GET | `/api/agents` | Agent status & health |
| GET | `/api/agents/logs` | Audit trail |

---

## Agent System

### ReAct Reasoning Loop
Every agent exposes an observable chain:
1. **UNDERSTAND** -- Parse user intent
2. **PLAN** -- Decompose into sub-tasks
3. **RETRIEVE** -- Query ODA-aligned data sources
4. **ANALYZE** -- Domain-specific computation
5. **VERIFY** -- Policy / validation checks
6. **DECIDE** -- Commit to action
7. **EXECUTE** -- Persist & trigger side effects

### Specialist Agents

| Agent | Role | ODA Component |
|-------|------|---------------|
| **OfferAgent** | Product Catalog & Offer Lifecycle | PC / CM |
| **AssuranceAgent** | Anomaly Detection & Remediation | SI / AS |
| **StrategyAgent** | Market Intelligence & Pricing | MI / PC |
| **GuardianAgent** | Policy Enforcement & Audit | Security |

---

## BPM Engine

Two pre-defined BSS process templates:

### OfferCreation
```
INTENT_CAPTURED -> VALIDATING -> SIMULATING -> PENDING_APPROVAL -> PUBLISHED
                                    |                |
                                  REJECTED       ROLLED_BACK
```

### AnomalyRemediation
```
DETECTED -> ANALYZING -> FIX_GENERATED -> PENDING_APPROVAL -> EXECUTED -> CLOSED
                                                  |
                                             ESCALATED
```

Features:
- State-machine transitions with guard conditions
- Human approval gates (GuardianAgent)
- Full audit history persistence
- REST API control surface

---

## Database Schema

### Tables
- `offers` -- Offer catalog with simulation projections
- `anomalies` -- Detected billing anomalies & fix scripts
- `strategies` -- Competitive strategy sets
- `workflows` -- BPM instance state
- `workflow_history` -- Transition audit trail
- `audit_logs` -- System-wide agent activity log
- `conversations` -- Chat session persistence

---

## Scenarios

### 1. Offer Creation
**Input:** *"Create a premium 5G plan with 100GB data, $79.99 monthly, 12 month contract"*
**Output:** Offer OFF_8742 created, Monte Carlo simulation run (ARPU $83.4, churn 2.1%), validation passed.

### 2. Anomaly Detection
**Input:** *"Billing anomalies in March cycle, duplicate charges reported"*
**Output:** HIGH severity DuplicateCharge cluster detected (1,247 users, $43,820 impact). Auto-fix SQL generated. **Guardian approval required** before execution.

### 3. Competitive Response
**Input:** *"Competitor X launched 120GB at $69.99"*
**Output:** 3 counter-strategies generated. Recommended: Match+ Bundle (+$1.8M/q projected).

---

## Strategic Context

This prototype supports the **VAC-2026-0423-ALPHA** CEO emergency order:
- **Day 7:** Working backend with real API surface
- **Day 14:** Browser-based interactive demo (this deliverable)
- **Day 45:** Full MVP with live LLM integration

Competitive positioning:
- **Amdocs aOS:** 40% marketing gloss; we match the orchestration layer
- **Totogi BSS Magic:** Real ontology + config generation; we add network layer + China market readiness
- **Salesforce Agentforce:** Mature reasoning; we add telecom depth + sustainable pricing model
- **Whale Cloud:** Traditional + AI packaging; we lead with ODA-native Agentic architecture

---

## License

Proprietary -- Huawei Agentic BSS Strategic Initiative.
