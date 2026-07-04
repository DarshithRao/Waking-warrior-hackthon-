import os
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Import state, db service and agent nodes
from state.state import GrowthState, BusinessProfile, KPIMetrics, GrowthStrategy, CampaignRecommendation
from db.service import DatabaseService
from agents.ceo.node import run_ceo_node
from agents.marketing.node import run_marketing_node
from agents.sales.node import run_sales_node
from agents.finance.node import run_finance_node
from agents.data_analyst.node import run_data_analyst_node

load_dotenv()

app = FastAPI(
    title="GrowthOS: 5D Business Growth API",
    description="Production-grade API implementing the 5D Framework (Discover, Design, Deliver, Develop, Dominate) with LangGraph-style agent nodes and Supabase.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request bodies
class BusinessOnboardRequest(BaseModel):
    name: str
    industry: str
    target_audience: str
    revenue_target: float
    current_revenue: float = 0.0

class PhaseRunRequest(BaseModel):
    business_id: str


@app.get("/")
async def root():
    """Service status and meta-information."""
    return {
        "status": "active",
        "system": "GrowthOS",
        "framework": "5D Business Growth",
        "endpoints": {
            "POST /discover": "Onboards business profile & sets baseline metrics.",
            "POST /design": "Invokes Data Analyst and CEO agents to formulate strategies.",
            "POST /deliver": "Invokes Marketing and Sales agents to build campaign execution maps.",
            "GET /dominate": "Retrieves current dashboard KPIs and narrative summary."
        }
    }


@app.post("/discover", response_model=GrowthState, status_code=status.HTTP_201_CREATED)
async def discover_stage(payload: BusinessOnboardRequest):
    """
    1. Discover Stage: Onboarding & Ingestion
    Accepts business profile parameters, creates the record in the database,
    calculates baseline metrics, and returns the initialized GrowthState.
    """
    profile = BusinessProfile(
        name=payload.name,
        industry=payload.industry,
        target_audience=payload.target_audience,
        revenue_target=payload.revenue_target,
        current_revenue=payload.current_revenue
    )

    # Persist business profile
    business_id = await DatabaseService.create_business(profile)

    # Create initial state with default KPIs
    initial_kpis = KPIMetrics(
        business_health_score=50.0,
        growth_score=50.0,
        revenue_opportunity=0.0,
        lead_score=50.0,
        customer_health=50.0,
        market_readiness=50.0,
        ai_recommendations=["Discover: Business onboarded successfully. Awaiting Design analysis."],
        risk_alerts=[],
        executive_summary=f"Discovery completed. Baseline onboarding telemetry stored for {profile.name}."
    )

    initial_state = GrowthState(
        business_id=business_id,
        business_profile=profile,
        kpi_metrics=initial_kpis,
        execution_status="Discover"
    )

    # Save initial state in the DB
    await DatabaseService.save_state(initial_state)
    await DatabaseService.log_execution(
        business_id=business_id,
        phase="Discover",
        agent="Data Analyst",
        logs=initial_state.kpi_metrics.executive_summary
    )

    return initial_state


@app.post("/design", response_model=GrowthState)
async def design_stage(payload: PhaseRunRequest):
    """
    2. Design Stage: Strategy Generation Engine
    Retrieves latest state, runs Data Analyst & CEO agents in sequence,
    updates state metrics & generates the Growth Strategy.
    """
    # Load current state
    state = await DatabaseService.load_state(payload.business_id)
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Business profile with ID '{payload.business_id}' not found."
        )

    # 1. Run Data Analyst Agent Node
    data_analyst_updates = run_data_analyst_node(state)
    await apply_updates_to_state(state, data_analyst_updates)
    await DatabaseService.log_execution(
        business_id=payload.business_id,
        phase="Design",
        agent="Data Analyst",
        logs=data_analyst_updates.get("kpi_metrics", {}).get("executive_summary", "")
    )

    # 2. Run CEO Agent Node
    ceo_updates = run_ceo_node(state)
    await apply_updates_to_state(state, ceo_updates)
    await DatabaseService.log_execution(
        business_id=payload.business_id,
        phase="Design",
        agent="CEO",
        logs=ceo_updates.get("kpi_metrics", {}).get("executive_summary", "")
    )

    # Update execution stage
    state.execution_status = "Design"

    # Persist updated state
    await DatabaseService.save_state(state)

    return state


@app.post("/deliver", response_model=GrowthState)
async def deliver_stage(payload: PhaseRunRequest):
    """
    3. Deliver Stage: Campaign & Sales Execution
    Retrieves latest state, runs Marketing (CMO) and Sales (VP Sales) agents
    to generate active campaign recommendations.
    """
    # Load current state
    state = await DatabaseService.load_state(payload.business_id)
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Business profile with ID '{payload.business_id}' not found."
        )

    # 1. Run Marketing Agent Node
    marketing_updates = run_marketing_node(state)
    await apply_updates_to_state(state, marketing_updates)
    await DatabaseService.log_execution(
        business_id=payload.business_id,
        phase="Deliver",
        agent="Marketing",
        logs=marketing_updates.get("kpi_metrics", {}).get("executive_summary", "")
    )

    # 2. Run Sales Agent Node
    sales_updates = run_sales_node(state)
    await apply_updates_to_state(state, sales_updates)
    await DatabaseService.log_execution(
        business_id=payload.business_id,
        phase="Deliver",
        agent="Sales",
        logs=sales_updates.get("kpi_metrics", {}).get("executive_summary", "")
    )

    # Update execution stage
    state.execution_status = "Deliver"

    # Persist updated state
    await DatabaseService.save_state(state)

    return state


@app.get("/dominate", response_model=KPIMetrics)
async def dominate_stage(business_id: str = Query(..., description="Unique identifier of the business.")):
    """
    5. Dominate Stage: KPI Dashboard Visibility
    Loads and returns the latest business performance KPIs, recommendations, and summaries.
    """
    state = await DatabaseService.load_state(business_id)
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Business state for ID '{business_id}' not found."
        )

    # The Dominate stage provides visibility of the computed metrics
    return state.kpi_metrics


# Helper function to apply LLM/Mock updates to GrowthState Pydantic models
async def apply_updates_to_state(state: GrowthState, updates: Dict[str, Any]) -> None:
    """Safely updates sub-objects within the GrowthState Pydantic model."""
    if "kpi_metrics" in updates:
        kpi_data = updates["kpi_metrics"]
        for key, val in kpi_data.items():
            if hasattr(state.kpi_metrics, key):
                setattr(state.kpi_metrics, key, val)

    if "growth_strategy" in updates:
        strategy_data = updates["growth_strategy"]
        state.growth_strategy = GrowthStrategy(**strategy_data)

    if "campaign_recommendations" in updates:
        campaigns_data = updates["campaign_recommendations"]
        # Extend or replace campaigns list
        for camp_item in campaigns_data:
            state.campaign_recommendations.append(CampaignRecommendation(**camp_item))
            
    if "execution_status" in updates:
        state.execution_status = updates["execution_status"]
