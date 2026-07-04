import os
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Import state and agent modules
from state import BGOSState, BusinessKPIs, RecommendationItem, RiskAlertItem
from agents import get_agent_node, AGENT_REGISTRY

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Business Growth Operating System (BGOS) API",
    description="Autonomous FastAPI backend powering the 5D Framework (Discover, Design, Deliver, Develop, Dominate) using LangGraph and Supabase.",
    version="1.0.0",
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock database for hackathon purposes in case Supabase credentials are not supplied
MOCK_BUSINESS_DB: Dict[str, Dict[str, Any]] = {
    "demo-business-123": {
        "id": "demo-business-123",
        "name": "Acme Scaling Corp",
        "industry": "SaaS / B2B",
        "current_phase": "Discover",
        "state": {
            "business_health_score": 72.0,
            "growth_score": 65.0,
            "revenue_opportunity": 25000.0,
            "lead_score": 58.0,
            "customer_health": 80.0,
            "market_readiness": 60.0,
            "ai_recommendations": [
                {"text": "Optimize Google Ads campaign keywords to lower CAC.", "priority": "High", "impact": "Medium"},
                {"text": "Implement self-serve product trials to increase leads.", "priority": "Medium", "impact": "High"}
            ],
            "risk_alerts": [
                {"text": "High churn rate in cohort month 2.", "severity": "Warning", "mitigation": "Launch email reactivation campaign."}
            ],
            "executive_summary": "Initial discovery phase completed. System metrics analyzed.",
        },
        "execution_logs": ["System initialized by Lead Architect."]
    }
}

# Supabase Initialization
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase = None

if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client, Client
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Supabase client initialized successfully.")
    except Exception as e:
        print(f"Failed to initialize Supabase client: {e}")
else:
    print("Supabase URL or Key missing. Running in mock/standalone mode.")


# Request/Response validation schemas
class BusinessCreate(BaseModel):
    name: str
    industry: str
    target_audience: str
    annual_revenue_target: float

class RunPhaseRequest(BaseModel):
    business_id: str
    phase: str  # Discover, Design, Deliver, Develop, Dominate

@app.get("/")
def get_root():
    """Retrieve service metadata, available agents, and framework info."""
    return {
        "status": "online",
        "framework": "5D Framework (Discover, Design, Deliver, Develop, Dominate)",
        "agents": {name: config.role for name, config in AGENT_REGISTRY.items()},
        "supabase_connected": supabase is not None
    }

@app.get("/api/db-status")
def get_db_status():
    """Check database status and verify tables."""
    if supabase is not None:
        try:
            # Quick check query to Supabase
            res = supabase.table("businesses").select("count", count="exact").limit(1).execute()
            return {
                "status": "healthy",
                "database": "Supabase PostgreSQL",
                "connection": "connected",
                "metadata": {"business_count": res.count}
            }
        except Exception as e:
            return {
                "status": "degraded",
                "database": "Supabase PostgreSQL",
                "connection": "failed",
                "error": str(e)
            }
    else:
        return {
            "status": "healthy",
            "database": "Memory Mock DB",
            "connection": "mocked",
            "metadata": {"business_count": len(MOCK_BUSINESS_DB)}
        }

@app.post("/api/business", status_code=status.HTTP_201_CREATED)
def create_business(payload: BusinessCreate):
    """Initialize a business profile and set initial default states."""
    initial_kpis = {
        "business_health_score": 50.0,
        "growth_score": 50.0,
        "revenue_opportunity": 0.0,
        "lead_score": 50.0,
        "customer_health": 50.0,
        "market_readiness": 50.0,
        "ai_recommendations": [],
        "risk_alerts": [],
        "executive_summary": "System initialized. Growth OS awaits discovery run."
    }

    if supabase is not None:
        try:
            # 1. Insert Business Profile
            biz_res = supabase.table("businesses").insert({
                "name": payload.name,
                "industry": payload.industry,
                "target_audience": payload.target_audience,
                "annual_revenue_target": payload.annual_revenue_target
            }).execute()
            
            business_id = biz_res.data[0]["id"]
            
            # 2. Insert Initial State
            supabase.table("business_state").insert({
                "business_id": business_id,
                "current_phase": "Discover",
                "active_agent": "CEO",
                **initial_kpis
            }).execute()

            return {"business_id": business_id, "status": "created", "backend": "supabase"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Database transaction failed: {str(e)}")
    else:
        # Mock creation
        import uuid
        business_id = f"mock-{uuid.uuid4()}"
        MOCK_BUSINESS_DB[business_id] = {
            "id": business_id,
            "name": payload.name,
            "industry": payload.industry,
            "current_phase": "Discover",
            "state": initial_kpis,
            "execution_logs": ["Initial mock business created."]
        }
        return {"business_id": business_id, "status": "created", "backend": "mock"}

@app.post("/api/run-phase")
def run_framework_phase(payload: RunPhaseRequest):
    """
    Executes a phase in the 5D Framework.
    Triggers a sequence of agent nodes using a simulated LangGraph routing.
    In Discover: Data Analyst -> Finance -> CEO.
    In Design: Marketing -> Finance -> CEO.
    In Deliver: Sales -> Marketing -> CEO.
    In Develop: Finance -> Sales -> CEO.
    In Dominate: Data Analyst -> Marketing -> CEO.
    """
    valid_phases = ["Discover", "Design", "Deliver", "Develop", "Dominate"]
    if payload.phase not in valid_phases:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid phase. Must be one of: {', '.join(valid_phases)}"
        )

    # 1. Fetch current state
    current_state = None
    db_business_data = None
    
    if supabase is not None:
        try:
            # Get latest state
            state_res = (
                supabase.table("business_state")
                .select("*")
                .eq("business_id", payload.business_id)
                .order("created_at", desc=True)
                .limit(1)
                .execute()
            )
            if not state_res.data:
                raise HTTPException(status_code=404, detail="Business state history not found.")
            current_state = state_res.data[0]
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to query database: {str(e)}")
    else:
        if payload.business_id not in MOCK_BUSINESS_DB:
            raise HTTPException(status_code=404, detail="Business profile not found in mock store.")
        db_business_data = MOCK_BUSINESS_DB[payload.business_id]
        current_state = db_business_data["state"]
        current_state["current_phase"] = db_business_data["current_phase"]

    # 2. Map routing path for the requested phase
    # In LangGraph, nodes execute in paths depending on current state parameters.
    phase_routing: Dict[str, List[str]] = {
        "Discover": ["data_analyst", "finance", "ceo"],
        "Design": ["marketing", "finance", "ceo"],
        "Deliver": ["sales", "marketing", "ceo"],
        "Develop": ["finance", "sales", "ceo"],
        "Dominate": ["data_analyst", "marketing", "ceo"]
    }

    routing_path = phase_routing[payload.phase]
    
    # Initialize working state for the LangGraph sequence
    working_state: BGOSState = {
        "business_health_score": float(current_state["business_health_score"]),
        "growth_score": float(current_state["growth_score"]),
        "revenue_opportunity": float(current_state["revenue_opportunity"]),
        "lead_score": float(current_state["lead_score"]),
        "customer_health": float(current_state["customer_health"]),
        "market_readiness": float(current_state["market_readiness"]),
        "ai_recommendations": [RecommendationItem(**item) if isinstance(item, dict) else item for item in current_state["ai_recommendations"]],
        "risk_alerts": [RiskAlertItem(**item) if isinstance(item, dict) else item for item in current_state["risk_alerts"]],
        "executive_summary": current_state["executive_summary"],
        "current_phase": payload.phase,
        "active_agent": current_state.get("active_agent", "CEO"),
        "execution_logs": db_business_data["execution_logs"] if db_business_data else [f"Started phase run: {payload.phase}"],
        "messages": []
    }

    # 3. Simulate LangGraph execution sequence
    for agent_id in routing_path:
        node_executor = get_agent_node(agent_id)
        updates = node_executor(working_state)
        # Apply updates to working state
        for key, val in updates.items():
            working_state[key] = val

    # 4. Save and return state
    save_kpis = {
        "business_health_score": working_state["business_health_score"],
        "growth_score": working_state["growth_score"],
        "revenue_opportunity": working_state["revenue_opportunity"],
        "lead_score": working_state["lead_score"],
        "customer_health": working_state["customer_health"],
        "market_readiness": working_state["market_readiness"],
        "ai_recommendations": [item.dict() for item in working_state["ai_recommendations"]],
        "risk_alerts": [item.dict() for item in working_state["risk_alerts"]],
        "executive_summary": working_state["executive_summary"]
    }

    if supabase is not None:
        try:
            # Insert the new updated state
            supabase.table("business_state").insert({
                "business_id": payload.business_id,
                "current_phase": payload.phase,
                "active_agent": working_state["active_agent"],
                **save_kpis
            }).execute()

            # Insert execution log summary
            for log in working_state["execution_logs"]:
                supabase.table("agent_execution_logs").insert({
                    "business_id": payload.business_id,
                    "phase": payload.phase,
                    "agent_name": working_state["active_agent"],
                    "input_state": {},
                    "output_state": {"log": log}
                }).execute()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to record execution to database: {str(e)}")
    else:
        # Save mock data
        db_business_data["state"] = save_kpis
        db_business_data["current_phase"] = payload.phase
        db_business_data["execution_logs"] = working_state["execution_logs"]

    return {
        "business_id": payload.business_id,
        "current_phase": payload.phase,
        "active_agent": working_state["active_agent"],
        "state": save_kpis,
        "logs": working_state["execution_logs"]
    }

@app.get("/api/state/{business_id}")
def get_business_state(business_id: str):
    """Retrieve the latest metrics and state of a business."""
    if supabase is not None:
        try:
            res = (
                supabase.table("business_state")
                .select("*")
                .eq("business_id", business_id)
                .order("created_at", desc=True)
                .limit(1)
                .execute()
            )
            if not res.data:
                raise HTTPException(status_code=404, detail="Business state not found.")
            return res.data[0]
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        if business_id not in MOCK_BUSINESS_DB:
            raise HTTPException(status_code=404, detail="Business not found in mock store.")
        return MOCK_BUSINESS_DB[business_id]
