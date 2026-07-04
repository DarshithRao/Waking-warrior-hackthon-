import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Import state model
from state.state import GrowthState, BusinessProfile, GrowthStrategy, CampaignRecommendation, KPIMetrics

load_dotenv()

# Supabase Configurations
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase_client = None

if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client, Client
        supabase_client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Database Service: Supabase client initialized.")
    except Exception as e:
        print(f"Database Service: Failed to import/initialize Supabase client: {e}")
else:
    print("Database Service: Running in standalone In-Memory Mock DB mode.")

# In-Memory Store for fallback
IN_MEMORY_STATE_STORE: Dict[str, Dict[str, Any]] = {}
IN_MEMORY_BUSINESS_STORE: Dict[str, Dict[str, Any]] = {}

class DatabaseService:
    """Service class for persisting and loading GrowthState to/from Supabase or In-Memory fallback."""

    @staticmethod
    async def create_business(profile: BusinessProfile) -> str:
        """Initializes a business profile and returns the unique business_id."""
        if supabase_client is not None:
            try:
                res = supabase_client.table("businesses").insert({
                    "name": profile.name,
                    "industry": profile.industry,
                    "target_audience": profile.target_audience,
                    "annual_revenue_target": profile.revenue_target
                }).execute()
                
                if res.data:
                    return res.data[0]["id"]
                raise Exception("No data returned from business creation.")
            except Exception as e:
                print(f"Supabase create_business error: {e}. Falling back to In-Memory.")
        
        # Fallback to In-Memory
        import uuid
        business_id = f"biz-{uuid.uuid4()}"
        IN_MEMORY_BUSINESS_STORE[business_id] = profile.dict()
        return business_id

    @staticmethod
    async def save_state(state: GrowthState) -> bool:
        """Saves/Appends the current GrowthState as a new business_state entry (for historical tracking)."""
        if not state.business_id:
            raise ValueError("Cannot save state without a valid business_id.")

        # Serialize Pydantic submodels to dicts or JSON-compatible types
        serialized_strategy = state.growth_strategy.dict() if state.growth_strategy else {}
        serialized_campaigns = [campaign.dict() for campaign in state.campaign_recommendations]
        
        # Build payload for the DB columns mapping
        db_payload = {
            "business_id": state.business_id,
            "business_health_score": state.kpi_metrics.business_health_score,
            "growth_score": state.kpi_metrics.growth_score,
            "revenue_opportunity": state.kpi_metrics.revenue_opportunity,
            "lead_score": state.kpi_metrics.lead_score,
            "customer_health": state.kpi_metrics.customer_health,
            "market_readiness": state.kpi_metrics.market_readiness,
            
            # Combine Pydantic items into JSONB fields
            "ai_recommendations": {
                "recommendations": state.kpi_metrics.ai_recommendations,
                "strategy": serialized_strategy,
                "campaigns": serialized_campaigns
            },
            "risk_alerts": state.kpi_metrics.risk_alerts,
            "executive_summary": state.kpi_metrics.executive_summary,
            "current_phase": state.execution_status,
            "active_agent": "CEO"  # Default orchestrator
        }

        if supabase_client is not None:
            try:
                res = supabase_client.table("business_state").insert(db_payload).execute()
                return len(res.data) > 0
            except Exception as e:
                print(f"Supabase save_state error: {e}. Falling back to In-Memory.")

        # Fallback to In-Memory
        IN_MEMORY_STATE_STORE[state.business_id] = state.dict()
        return True

    @staticmethod
    async def load_state(business_id: str) -> Optional[GrowthState]:
        """Retrieves the latest state of a business and reconstructs the GrowthState object."""
        # 1. First retrieve business details
        business_profile_dict = None
        
        if supabase_client is not None:
            try:
                biz_res = supabase_client.table("businesses").select("*").eq("id", business_id).limit(1).execute()
                if biz_res.data:
                    biz_data = biz_res.data[0]
                    business_profile_dict = {
                        "name": biz_data["name"],
                        "industry": biz_data["industry"],
                        "target_audience": biz_data["target_audience"],
                        "revenue_target": float(biz_data["annual_revenue_target"]),
                        "current_revenue": 0.0  # Optional default
                    }
            except Exception as e:
                print(f"Supabase load business error: {e}. Checking In-Memory.")

        if not business_profile_dict:
            # Check In-Memory
            if business_id in IN_MEMORY_BUSINESS_STORE:
                business_profile_dict = IN_MEMORY_BUSINESS_STORE[business_id]
            else:
                return None

        # Reconstruct profile
        profile = BusinessProfile(**business_profile_dict)

        # 2. Retrieve latest state history entry
        if supabase_client is not None:
            try:
                state_res = (
                    supabase_client.table("business_state")
                    .select("*")
                    .eq("business_id", business_id)
                    .order("created_at", desc=True)
                    .limit(1)
                    .execute()
                )
                if state_res.data:
                    state_data = state_res.data[0]
                    
                    # Unpack combined JSONB recommendations
                    ai_rec_data = state_data.get("ai_recommendations", {})
                    if not isinstance(ai_rec_data, dict):
                        ai_rec_data = {}
                        
                    narrative_recs = ai_rec_data.get("recommendations", [])
                    strategy_dict = ai_rec_data.get("strategy", None)
                    campaigns_list = ai_rec_data.get("campaigns", [])
                    
                    # Reconstruct strategy
                    strategy = GrowthStrategy(**strategy_dict) if strategy_dict else None
                    
                    # Reconstruct campaigns
                    campaigns = [CampaignRecommendation(**camp) for camp in campaigns_list]
                    
                    # Reconstruct KPIs
                    kpis = KPIMetrics(
                        business_health_score=float(state_data["business_health_score"]),
                        growth_score=float(state_data["growth_score"]),
                        revenue_opportunity=float(state_data["revenue_opportunity"]),
                        lead_score=float(state_data["lead_score"]),
                        customer_health=float(state_data["customer_health"]),
                        market_readiness=float(state_data["market_readiness"]),
                        ai_recommendations=narrative_recs,
                        risk_alerts=state_data.get("risk_alerts", []),
                        executive_summary=state_data["executive_summary"]
                    )
                    
                    return GrowthState(
                        business_id=business_id,
                        business_profile=profile,
                        growth_strategy=strategy,
                        campaign_recommendations=campaigns,
                        kpi_metrics=kpis,
                        execution_status=state_data["current_phase"]
                    )
            except Exception as e:
                print(f"Supabase load state error: {e}. Checking In-Memory.")

        # Fallback to In-Memory
        if business_id in IN_MEMORY_STATE_STORE:
            state_dict = IN_MEMORY_STATE_STORE[business_id]
            return GrowthState(**state_dict)
            
        # Reconstruct default state if business exists but no state runs yet
        return GrowthState(
            business_id=business_id,
            business_profile=profile,
            kpi_metrics=KPIMetrics(executive_summary="System initialized. Onboarding completed."),
            execution_status="Discover"
        )

    @staticmethod
    async def log_execution(business_id: str, phase: str, agent: str, logs: str) -> None:
        """Logs an agent's execution details to database audit logs."""
        if supabase_client is not None:
            try:
                supabase_client.table("agent_execution_logs").insert({
                    "business_id": business_id,
                    "phase": phase,
                    "agent_name": agent,
                    "input_state": {},
                    "output_state": {"log": logs}
                }).execute()
            except Exception as e:
                print(f"Failed to log execution: {e}")
