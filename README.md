# GrowthOS: Autonomous Business Growth Operating System

## Executive Summary
GrowthOS is a complete, modular, and autonomous implementation of the **5D Framework (Discover, Design, Deliver, Develop, Dominate)**. Architected as a multi-agent system, GrowthOS addresses the structural barriers of business growth by integrating departments, calculating core metrics, and providing predictive analytics to help small-to-medium enterprises scale efficiently. 

By leveraging **FastAPI** for API routing, **LangGraph** for cycle state management, and **Supabase** for secure PostgreSQL telemetry, GrowthOS coordinates five specialized AI agents—the CEO, CMO (Marketing), VP of Sales, CFO (Finance), and Chief Data Analyst. The operating system continuously processes business data, calculates **9 Core KPIs**, and translates strategic advice into actionable checklists.

---

## Originality Statement
This project was architected, designed, and developed by Darshith Rao, the sole participant in this hackathon. AI-assisted development tools were used to streamline the coding process, but the core business logic, the 5D Framework, and the agentic workflow orchestration were conceptualized and structured entirely by the participant to solve specific market growth challenges.

---

## 5D Framework Implementation

GrowthOS structures its business scaling pipeline into five distinct modules, mapping the entire business journey from initial onboarding to market leadership.

### Discover: Data Ingestion & Onboarding
The **Discover** module acts as the entrypoint for business telemetry. It facilitates onboarding through a structured FastAPI endpoint (`POST /api/business`), capturing parameters such as industry category, description, target audience, and annual revenue goals. Upon ingestion, the **Data Analyst Agent** audits the initial schema, while the **Finance Agent** establishes baseline revenue metrics. This data is written to Supabase to calculate a starting **Business Health Score** and highlight operational leakages before strategy formulation begins.

### Design: Strategy Generation Engine
The **Design** module represents the strategic engine of GrowthOS. During this phase, the **Marketing Agent** maps competitor footprints and defines optimal target buyer personas, while the **Finance Agent** calculates pricing elasticities and checks unit economics feasibility. The output is a collection of structured, priority-ranked **AI Recommendations** indicating the most efficient acquisition channels (e.g., SEO, paid media, organic growth loops).

### Deliver: Workflow Execution
The **Deliver** module turns strategies into execution. Focused on active pipeline acceleration, the **Sales Agent** optimizes conversion sequences (outbound cadences, call playbooks) and computes onboarding metrics, while the **Marketing Agent** schedules campaign recommendations. These recommendations are delivered as actionable tasks, providing the business owner with step-by-step guidance for pipeline conversions.

### Develop: Measurement & Feedback Loop
The **Develop** module implements a continuous improvement feedback loop. GrowthOS measures post-execution performance metrics written to the database. The **Finance Agent** audits actual Customer Acquisition Cost (CAC) against Lifetime Value (LTV), while the **Data Analyst Agent** conducts cohort churn analyses. If a metric degrades (e.g., Customer Health drops below threshold), the system automatically triggers a **Risk Alert** with specific mitigation tasks, ensuring the growth model remains capital-efficient.

### Dominate: Owner KPI Dashboard Visibility
The **Dominate** module synthesizes system outputs for the business owner. All metrics, logs, and historical trends are structured in a central dashboard showing the 9 core business KPIs:
- **Business Health Score**: Consolidated index of overall operational health.
- **Growth Score**: Speed and scaling velocity indicator.
- **Revenue Opportunity**: Estimated untapped revenue streams.
- **Lead Score**: Lead conversion quality score.
- **Customer Health**: Retention and satisfaction index.
- **Market Readiness**: Product-market fit score.
- **AI Recommendations**: Structured list of priorities.
- **Risk Alerts**: Warning indicators with mitigations.
- **Executive Summary**: High-level narrative summary of the current stage.

---

## Human-in-the-Loop (HITL) Gating
While GrowthOS relies on autonomous agentic execution to ingest data, calculate KPIs, and map out growth actions, **all strategic executions across the 5D stages are gated by human approval**. The platform requires explicit authorization from the business owner (acting as the Human CEO) before modifying pricing structures, allocating live marketing budgets, or sending customer outreach campaigns. This safeguard guarantees operational safety, ensures brand compliance, and grounds AI decisions with real-world context.

---

## GrowthOS Proprietary Agentic Orchestration Flow
The following diagram illustrates how the 5D Cycle is managed and coordinated by the Multi-Agent Core and the underlying infrastructure:

```mermaid
flowchart TD
    subgraph Cycle ["5D Business Growth Cycle"]
        Discover["1. Discover (Data Onboarding)"]
        Design["2. Design (Strategy Engine)"]
        Deliver["3. Deliver (Workflow Execution)"]
        Develop["4. Develop (Feedback Loop)"]
        Dominate["5. Dominate (KPI Dashboard)"]
        
        Discover --> Design
        Design --> Deliver
        Deliver --> Develop
        Develop --> Dominate
        Dominate -->|Iterative Optimization| Discover
    end

    subgraph Agents ["Autonomous Agent Core (LangGraph)"]
        CEO["CEO Agent (Strategic Orchestrator)"]
        MKT["CMO Agent (Acquisition)"]
        SAL["VP Sales Agent (Conversion)"]
        FIN["CFO Agent (Unit Economics)"]
        DA["Data Analyst Agent (Insights)"]
    end

    subgraph Infra ["System Infrastructure"]
        Gate["Owner Approval (HITL Gateway)"]
        FastAPI["FastAPI Backend"]
        DB[("Supabase DB")]
    end

    %% Phase execution agent connections
    Discover -->|1. Run Audit| DA
    Design -->|2. Formulate Strategy| MKT & FIN
    Deliver -->|3. Accelerate Pipeline| SAL & MKT
    Develop -->|4. Measure Metrics| FIN & DA
    Dominate -->|5. Synthesize Summary| CEO

    %% Infrastructure routing
    FastAPI -->|Trigger Phase| Cycle
    Cycle <-->|Read / Write State| DB
    CEO -->|Drafts Strategy| Gate
    Gate -->|Approved Actions| DB
    
    style Cycle fill:#1E293B,stroke:#38BDF8,stroke-width:2px,color:#fff
    style Agents fill:#1E1B4B,stroke:#818CF8,stroke-width:2px,color:#fff
    style Infra fill:#064E3B,stroke:#34D399,stroke-width:2px,color:#fff
```

---

## Tech Stack
- **State Machine Core**: Python 3.10+, [LangGraph](https://github.com/langchain-ai/langgraph)
- **API Routing Gateway**: [FastAPI](https://fastapi.tiangolo.com/) (REST Gateway)
- **Database & Row-Level Security**: [Supabase](https://supabase.com/) (PostgreSQL backend)
- **Data Validation**: [Pydantic v2](https://docs.pydantic.dev/) and Python `TypedDict`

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
*(If left blank, the API runs in a standalone local memory database).*

### 3. Run the Backend API
Start the FastAPI server:
```bash
uvicorn api.main:app --reload
```

---

## Mandatory Sponsor Disclaimer
This project is built for the Waking Warrior Hackathon. All trademarks, copyrights, and intellectual property associated with the challenge rules, sponsor platforms, and APIs remain the sole property of their respective owners. No code duplication or plagiarism has been committed. All systems, code architecture, and database schematics are original intellectual property created specifically for this submission.
