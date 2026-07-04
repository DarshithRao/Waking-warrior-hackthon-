# GrowthOS: Autonomous Business Growth Operating System

## Executive Summary
Scaling a business is a multi-dimensional challenge. Today's founders and executives face a fragmented landscape of siloed departments, disjointed software tools, and lagging feedback loops. Valuable growth opportunities are lost in the gap between high-level strategic decisions, marketing campaign execution, sales pipeline velocity, and unit economics constraints.

**GrowthOS** solves this by providing an autonomous, unified operating system modeled after the **5D Framework (Discover, Design, Deliver, Develop, Dominate)**. By establishing a collaborative, multi-agent orchestrator, GrowthOS bridges the divide between departmental functions:
- **Finance (CFO)** guarantees capital efficiency, gross margins, and unit economic health.
- **Marketing (CMO)** drives market acquisition strategies and audience qualification.
- **Sales (VP Sales)** maximizes pipeline velocity and customer retention.
- **Data Analyst** computes quantitative signals from telemetry databases.
- **CEO** acts as the strategic orchestrator, unifying recommendations to optimize overall health.

GrowthOS turns static databases into a living feedback loop. It computes **9 Core KPIs** (Business Health, Growth Score, Revenue Opportunity, Lead Score, Customer Health, Market Readiness, AI Recommendations, Risk Alerts, Executive Summary) to automate strategic analysis, identify operational risks before they become critical bottlenecks, and unlock hidden revenue vectors.

---

## Originality Statement
This project was architected, designed, and developed by Darshith Rao, the sole participant in this hackathon. AI-assisted development tools were used to streamline the coding process, but the core business logic, the 5D Framework, and the agentic workflow orchestration were conceptualized and structured entirely by the participant to solve specific market growth challenges.

---

## The 5D Framework Methodology
GrowthOS structures business execution into five sequential, highly specialized operational phases:
1. **Discover**: Performs deep structural audits of historical data, customer signups, and financial ledgers to map current baseline KPIs and identify immediate operational leaks.
2. **Design**: Establishes custom growth campaign blueprints, calculates pricing elasticity, and defines precise customer persona mapping aligned with product-market fit.
3. **Deliver**: Coordinates outbound execution, accelerates sales pipeline conversion velocity, and streamlines customer onboarding pathways.
4. **Develop**: Audits unit economics (LTV:CAC, gross margins) to optimize operational efficiency, prune low-yield channels, and automate retention cycles.
5. **Dominate**: Deploys viral marketing loops, scales organic distribution networks, and plans high-impact competitive market-share takeovers.

---

## Human-in-the-Loop (HITL) Guardrails
While GrowthOS utilizes autonomous agentic logic to synthesize, analyze, and propose strategies, **human oversight remains a core architectural requirement**. The system does not execute financial transactions, adjust live ad spend, modify pricing plans, or deploy external marketing campaigns without explicit executive authorization.

This human-in-the-loop design is vital for business safety:
- **Risk Mitigation**: Prevents cascading AI errors or rogue optimization feedback loops (e.g., over-discounting to boost sales volume at the cost of gross margin).
- **Compliance & Brand Guardrails**: Ensures marketing copy, outbound messaging, and expansion plans conform to brand standards, local regulations, and corporate policies.
- **Strategic Direction**: Humans provide the qualitative context (e.g., changing market conditions, investor requirements) that numbers alone cannot represent.

All agent recommendations are presented in the platform's action dashboard as pending directives, requiring the CEO (Human) to approve, modify, or reject them before final database write-backs or API execution.

---

## GrowthOS Proprietary Agentic Orchestration Flow
```mermaid
graph TD
    %% Define User Interface
    subgraph Frontend ["Frontend Clients (Web/Mobile)"]
        UI["React / Next.js SPA"]
        Dash["KPI Dashboard"]
        Controls["5D Action Controller"]
    end

    %% Define API Layer
    subgraph APILayer ["API Routing & Service Layer (FastAPI)"]
        API["FastAPI Gateway"]
        Auth["Supabase JWT Auth Middleware"]
        CORS["CORS Middleware"]
    end

    %% Define Multi-Agent Core
    subgraph MultiAgentCore ["Autonomous Agent Core (LangGraph)"]
        LG["LangGraph Agent Router"]
        State["BGOSState (TypedDict / Pydantic)"]
        
        %% Agents
        CEO["CEO Agent (Strategic Orchestrator)"]
        MKT["Marketing Agent (CMO)"]
        SAL["Sales Agent (VP Sales)"]
        FIN["Finance Agent (CFO)"]
        DA["Data Analyst Agent (Chief Analyst)"]
    end

    %% Define Database Layer
    subgraph DatabaseLayer ["Database Layer (Supabase)"]
        DB[("PostgreSQL Database")]
        RLS["Row-Level Security (RLS)"]
        
        T_Biz["businesses Table"]
        T_State["business_state Table"]
        T_Logs["agent_execution_logs Table"]
    end

    %% Flow Connections
    UI -->|1. REST Requests / JWT Auth| API
    API -->|2. Runs Node Workflows| LG
    LG -->|3. Updates State| State
    
    %% Multi-agent routing loop depending on 5D phase
    State -->|4. Input State| CEO
    State -->|4. Input State| MKT
    State -->|4. Input State| SAL
    State -->|4. Input State| FIN
    State -->|4. Input State| DA
    
    CEO -->|5. Strategic Output| State
    MKT -->|5. Lead Metrics| State
    SAL -->|5. Customer Health| State
    FIN -->|5. Financial Metrics| State
    DA -->|5. Schema & Queries| State

    %% DB Storage and retrieval
    API <-->|6. Write State & Telemetry| DB
    DB --> RLS
    RLS --> T_Biz
    RLS --> T_State
    RLS --> T_Logs
    
    %% Class Styles
    style Frontend fill:#1E293B,stroke:#38BDF8,stroke-width:2px,color:#fff
    style APILayer fill:#0F172A,stroke:#F43F5E,stroke-width:2px,color:#fff
    style MultiAgentCore fill:#1E1B4B,stroke:#818CF8,stroke-width:2px,color:#fff
    style DatabaseLayer fill:#064E3B,stroke:#34D399,stroke-width:2px,color:#fff
```

---

## The Agent Matrix

| Agent ID | Role | Key KPI Responsibility | Primary Deliverable |
| :--- | :--- | :--- | :--- |
| **CEO** | Strategic Orchestrator | `Business Health Score`, `Growth Score`, `Executive Summary` | Unified strategy, stakeholder digests, final approvals |
| **Marketing** | CMO / Acquisition | `Lead Score`, `Market Readiness` | Acquisition channel allocation, ad spend modeling |
| **Sales** | VP Sales / Conversion | `Customer Health` | Conversion scripts, pipeline velocity playbooks |
| **Finance** | CFO / Fiscal Allocator | `Revenue Opportunity` | Runway modeling, unit economics audit, budget caps |
| **Data Analyst** | Chief Analyst / Telemetry | Database health, Log analysis | SQL cohort analysis, anomaly reports |

---

## Tech Stack
- **State Machine Engine**: Python 3.10+, [LangGraph](https://github.com/langchain-ai/langgraph)
- **API Gateway**: [FastAPI](https://fastapi.tiangolo.com/) (REST routes & Uvicorn server)
- **Cloud Database & Auth**: [Supabase](https://supabase.com/) (PostgreSQL with RLS and schema enforcement)
- **Data Validation**: [Pydantic v2](https://docs.pydantic.dev/) & Python `TypedDict`

---

## Installation & API Startup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```env
SUPABASE_URL=https://your-supabase-project.supabase.co
SUPABASE_KEY=your-supabase-service-role-key
```
*(If left blank, the API runs in a standalone local mock database configuration).*

### 3. Run the Backend API
Start the FastAPI server:
```bash
uvicorn api.main:app --reload
```

---

## Mandatory Sponsor Disclaimer
This project is built for the Waking Warrior Hackathon. All trademarks, copyrights, and intellectual property associated with the challenge rules, sponsor platforms, and APIs remain the sole property of their respective owners. No code duplication or plagiarism has been committed. All systems, code architecture, and database schematics are original intellectual property created specifically for this submission.
