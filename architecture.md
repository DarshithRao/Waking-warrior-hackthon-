# GrowthOS System Architecture

This document describes the high-level system architecture and flow of the Business Growth Operating System (BGOS), mapping the 5D Framework across a modular multi-agent workflow.

## Flow Diagram

The following Mermaid diagram maps the flow of user actions and automated routines from the Frontend user interface through the FastAPI server, into the multi-agent LangGraph orchestrator, and finally storing results and fetching configuration from Supabase.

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

## Architectural Components

### 1. Frontend Clients
- **Dashboard**: Renders real-time telemetry representing the **9 core KPIs**.
- **Action Control**: Triggers sequential phases of the 5D Framework (`Discover`, `Design`, `Deliver`, `Develop`, `Dominate`).

### 2. API Gateway (FastAPI)
- Acts as a high-performance HTTP service.
- Provides token-based authentication and CORS controls.
- Serves as the gateway controller mapping requests to the LangGraph Multi-Agent environment.

### 3. Multi-Agent Orchestration (LangGraph)
- Uses state-based message routing via a shared `BGOSState`.
- Sequentially activates agent nodes based on the target phase:
  - **Discover**: Data Analyst $\rightarrow$ Finance $\rightarrow$ CEO
  - **Design**: Marketing $\rightarrow$ Finance $\rightarrow$ CEO
  - **Deliver**: Sales $\rightarrow$ Marketing $\rightarrow$ CEO
  - **Develop**: Finance $\rightarrow$ Sales $\rightarrow$ CEO
  - **Dominate**: Data Analyst $\rightarrow$ Marketing $\rightarrow$ CEO

### 4. Database Layer (Supabase / PostgreSQL)
- **RLS Policies**: Secure data isolation between tenant businesses.
- **State History**: Records historical logs of state calculations to power time-series trend analysis.
- **Audit Trails**: Logs agent message exchanges and operational decisions.
