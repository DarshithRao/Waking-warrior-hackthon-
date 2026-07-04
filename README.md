# GrowthOS: Autonomous Business Growth Operating System

An autonomous, multi-agent enterprise operating system that automates growth planning, financial auditing, and pipeline scaling. Powered by **FastAPI**, **LangGraph**, and **Supabase**, GrowthOS strictly executes the **5D Framework** to guide businesses from initial discovery to absolute market dominance.

> **HACKATHON DISCLAIMER**: This project is developed exclusively for hackathon evaluation and demonstration purposes. All agent decisions, financial optimization simulations, and recommendations are computed autonomously by AI workflows. This is not financial, legal, or investment advice.

---

## 🚀 System Overview

GrowthOS replaces disjointed business tools with an integrated squad of specialized AI agents working in a shared state machine (`BGOSState`). As a business progresses through the 5D stages, agents collaborate to calculate, optimize, and report on **9 Core KPIs**.

---

## 📐 The 5D Framework

GrowthOS executes business growth using a structured five-stage methodology:

1. **Discover**: Ingests company profile, ledger details, and campaign parameters. The *Data Analyst* and *Finance* agents audit operational baselines and identify leakages.
2. **Design**: Formulates growth campaigns and product-market positioning. The *Marketing* and *Finance* agents build the unit economic models and acquisition plans.
3. **Deliver**: Activates sales pipelines and executes campaigns. The *Sales* and *Marketing* agents drive conversion acceleration and customer onboarding optimization.
4. **Develop**: Scales processes, reduces CAC, and optimizes operations. *Finance* and *Sales* agents coordinate to expand customer lifetime value (LTV) and automate retention.
5. **Dominate**: Deploys viral loops, competitive market expansion, and brand takeovers. *Data Analyst* and *Marketing* agents execute quantitative scaling and market takeover plays.

---

## 👥 The Agent Matrix

| Agent ID | Role | Key KPI Responsibility | Primary Deliverable |
| :--- | :--- | :--- | :--- |
| **CEO** | Strategic Orchestrator | `Business Health Score`, `Growth Score`, `Executive Summary` | Finalized strategy directives, stakeholder status reports |
| **Marketing** | CMO / Acquisition | `Lead Score`, `Market Readiness` | Acquisition blueprints, channel ad spend models |
| **Sales** | VP Sales / Conversion | `Customer Health` | Conversion scripts, pipeline velocity playbooks |
| **Finance** | CFO / Fiscal Allocator | `Revenue Opportunity` | Runway modeling, unit economics auditing, budget caps |
| **Data Analyst** | Chief Analyst / Telemetry | Database health, Log analysis | Cohort SQL reports, anomaly detection alerts |

---

## 🛠️ Tech Stack

- **Core Logic & State Management**: Python 3.10+, [LangGraph](https://github.com/langchain-ai/langgraph) (for cyclical state transitions)
- **API Engine**: [FastAPI](https://fastapi.tiangolo.com/) (REST routing & Uvicorn dev-server)
- **Database & Row-Level Security**: [Supabase](https://supabase.com/) (PostgreSQL backend with schema schemas & RLS policies)
- **Validation**: [Pydantic v2](https://docs.pydantic.dev/) & Python `TypedDict`
- **Visualization (Architecture)**: Mermaid.js

---

## ⚙️ Installation & API Startup

### 1. Install Dependencies
Ensure Python 3.9+ is installed, then run:
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```env
SUPABASE_URL=https://your-supabase-project.supabase.co
SUPABASE_KEY=your-supabase-service-role-key
```
*(If left blank, the API automatically falls back to a standalone local memory database).*

### 3. Run the Backend API
Start the FastAPI application:
```bash
uvicorn api.main:app --reload
```

Interactive API documentation will be available at:
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
