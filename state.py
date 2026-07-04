from typing import List, TypedDict, Optional
from pydantic import BaseModel, Field

class RecommendationItem(BaseModel):
    """Represents a structured AI recommendation."""
    text: str = Field(..., description="The recommended action or strategy.")
    priority: str = Field(..., description="Priority level: High, Medium, Low.")
    impact: str = Field(..., description="Estimated impact on growth or revenue.")

class RiskAlertItem(BaseModel):
    """Represents a structured risk alert."""
    text: str = Field(..., description="Description of the identified risk.")
    severity: str = Field(..., description="Severity level: Critical, High, Warning.")
    mitigation: str = Field(..., description="Suggested mitigation plan.")

class BusinessKPIs(BaseModel):
    """Pydantic model containing the 9 mandatory growth and performance metrics."""
    business_health_score: float = Field(
        ..., 
        ge=0, 
        le=100, 
        description="Overall business health index (0 to 100).",
        alias="Business Health Score"
    )
    growth_score: float = Field(
        ..., 
        ge=0, 
        le=100, 
        description="Growth velocity and scaling metric (0 to 100).",
        alias="Growth Score"
    )
    revenue_opportunity: float = Field(
        ..., 
        ge=0, 
        description="Estimated value of untapped revenue streams in USD.",
        alias="Revenue Opportunity"
    )
    lead_score: float = Field(
        ..., 
        ge=0, 
        le=100, 
        description="Marketing and sales lead quality score (0 to 100).",
        alias="Lead Score"
    )
    customer_health: float = Field(
        ..., 
        ge=0, 
        le=100, 
        description="Customer satisfaction and churn risk metric (0 to 100).",
        alias="Customer Health"
    )
    market_readiness: float = Field(
        ..., 
        ge=0, 
        le=100, 
        description="Product-market fit and competitiveness score (0 to 100).",
        alias="Market Readiness"
    )
    ai_recommendations: List[RecommendationItem] = Field(
        default_factory=list, 
        description="AI-generated growth recommendations.",
        alias="AI Recommendations"
    )
    risk_alerts: List[RiskAlertItem] = Field(
        default_factory=list, 
        description="Active risks and operational warnings.",
        alias="Risk Alerts"
    )
    executive_summary: str = Field(
        ..., 
        description="High-level narrative summarizing current performance.",
        alias="Executive Summary"
    )

    class Config:
        populate_by_name = True


class BGOSState(TypedDict):
    """
    LangGraph state schema for the Business Growth Operating System.
    Tracks current KPIs, agent workflow context, execution logs, and message history.
    """
    # Core KPIs
    business_health_score: float
    growth_score: float
    revenue_opportunity: float
    lead_score: float
    customer_health: float
    market_readiness: float
    ai_recommendations: List[RecommendationItem]
    risk_alerts: List[RiskAlertItem]
    executive_summary: str

    # LangGraph Routing and Execution Metadata
    current_phase: str  # One of: Discover, Design, Deliver, Develop, Dominate
    active_agent: str   # One of: CEO, Marketing, Sales, Finance, Data Analyst
    execution_logs: List[str]
    messages: List[dict]  # Chat/communication history between agents
