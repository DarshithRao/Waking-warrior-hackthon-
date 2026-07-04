import os
import json
from typing import Dict, Any, List
from dotenv import load_dotenv

# Import state
from state.state import GrowthState

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
openai_client = None

if OPENAI_API_KEY:
    try:
        from openai import OpenAI
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
        print("Agent Runner: OpenAI client initialized.")
    except Exception as e:
        print(f"Agent Runner: Failed to initialize OpenAI client: {e}")
else:
    print("Agent Runner: OpenAI API Key missing. Running in standalone Mock LLM Mode.")


class AgentRunner:
    """Orchestrates agent system prompt loading and execution via OpenAI or mock feedback loops."""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id.lower()
        self.prompt_path = os.path.join("agents", self.agent_id, "system_prompt.txt")
        self.system_prompt = self._load_prompt()

    def _load_prompt(self) -> str:
        """Reads system_prompt.txt for the specific agent."""
        if not os.path.exists(self.prompt_path):
            # Fallback path if run from a different CWD
            alternative_path = os.path.join(os.path.dirname(__file__), self.agent_id, "system_prompt.txt")
            if os.path.exists(alternative_path):
                self.prompt_path = alternative_path
            else:
                raise FileNotFoundError(f"Could not find system prompt file at: {self.prompt_path}")
        
        with open(self.prompt_path, "r", encoding="utf-8") as f:
            return f.read().strip()

    def invoke(self, state: GrowthState) -> Dict[str, Any]:
        """Queries OpenAI (with system prompt) or simulates responses if offline."""
        state_json = json.dumps(state.dict(), indent=2)
        
        if openai_client is not None:
            try:
                # Call OpenAI chat completion with JSON mode
                response = openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": f"{self.system_prompt}\n\nYou must output valid JSON containing state updates to apply to the GrowthState. Focus on your specific departmental metrics. Always return JSON containing keys that align with GrowthState (e.g. 'kpi_metrics', 'growth_strategy', 'campaign_recommendations', etc.)."},
                        {"role": "user", "content": f"Current State:\n{state_json}\n\nExecute your department analysis and output JSON state updates."}
                    ],
                    temperature=0.2
                )
                raw_content = response.choices[0].message.content
                return json.loads(raw_content)
            except Exception as e:
                print(f"Agent Runner: OpenAI API error for '{self.agent_id}': {e}. Falling back to mock execution.")

        # Standalone Heuristic Mock logic for Hackathon execution
        return self._execute_mock_agent(state)

    def _execute_mock_agent(self, state: GrowthState) -> Dict[str, Any]:
        """Provides simulated structured decisions matching the department prompts."""
        profile = state.business_profile
        kpis = state.kpi_metrics

        if self.agent_id == "data_analyst":
            # Audits data, checks anomalies, improves readiness
            return {
                "kpi_metrics": {
                    "market_readiness": min(100.0, kpis.market_readiness + 8.0),
                    "business_health_score": min(100.0, kpis.business_health_score + 2.0),
                    "executive_summary": f"Data Analyst: Audited metrics for {profile.name} in {profile.industry}. Schema verified. Conversion patterns indicate healthy user interest.",
                    "ai_recommendations": kpis.ai_recommendations + [
                        "Data Analyst: Set up clickstream event tracking on primary CTA pages."
                    ]
                }
            }

        elif self.agent_id == "finance":
            # CFO analyzes economics, updates revenue opportunity
            opportunity = (profile.revenue_target - profile.current_revenue) * 0.15
            return {
                "kpi_metrics": {
                    "revenue_opportunity": max(0.0, opportunity),
                    "business_health_score": min(100.0, kpis.business_health_score + 4.0),
                    "executive_summary": f"Finance (CFO): Reviewed pricing plans. Discovered pricing inelasticity. Recommend adjusting base pricing tiers.",
                    "ai_recommendations": kpis.ai_recommendations + [
                        f"Finance: Target secondary market pricing packages to capture {opportunity:,.0f} USD."
                    ]
                }
            }

        elif self.agent_id == "marketing":
            # CMO defines campaigns and improves lead scores
            return {
                "kpi_metrics": {
                    "lead_score": min(100.0, kpis.lead_score + 10.0),
                    "growth_score": min(100.0, kpis.growth_score + 5.0),
                    "executive_summary": "Marketing (CMO): Identified primary user acquisition channels. Initial ad placement campaigns defined.",
                },
                "campaign_recommendations": [
                    {
                        "channel": "SEO & Content Marketing",
                        "action_item": f"Create targeted blog landing pages for the {profile.industry} sector.",
                        "priority": "High",
                        "metric_impact": "Increase Lead Score by 8%",
                        "estimated_cost": 500.0
                    },
                    {
                        "channel": "LinkedIn Outbound Ads",
                        "action_item": f"Deploy message ads targeting {profile.target_audience}.",
                        "priority": "Medium",
                        "metric_impact": "Increase Lead Score by 5%",
                        "estimated_cost": 1500.0
                    }
                ]
            }

        elif self.agent_id == "sales":
            # VP Sales manages conversions, improves Customer Health
            return {
                "kpi_metrics": {
                    "customer_health": min(100.0, kpis.customer_health + 7.0),
                    "business_health_score": min(100.0, kpis.business_health_score + 3.0),
                    "executive_summary": f"Sales: Automated onboarding walkthrough modules. Retention rates optimized.",
                },
                "campaign_recommendations": [
                    {
                        "channel": "Customer Referral Loops",
                        "action_item": "Provide 15% discount for users who refer active business clients.",
                        "priority": "High",
                        "metric_impact": "Increase Growth Score by 4%",
                        "estimated_cost": 200.0
                    }
                ]
            }

        elif self.agent_id == "ceo":
            # CEO coordinates all plans and generates final GrowthStrategy
            strategic_actions = [
                f"Approve SEO Content Marketing target campaign.",
                f"Approve price tier adjustments to capture untapped revenue."
            ]
            return {
                "kpi_metrics": {
                    "business_health_score": min(100.0, (kpis.business_health_score + kpis.growth_score + kpis.customer_health) / 3.0 + 5.0),
                    "executive_summary": f"CEO: Formulated final strategy roadmap for {profile.name}. Growth operations approved.",
                    "risk_alerts": kpis.risk_alerts + [
                        "CEO: Monitor LinkedIn ad budget efficiency closely."
                    ] if kpis.lead_score < 60 else kpis.risk_alerts
                },
                "growth_strategy": {
                    "focus_areas": ["SEO expansion", "Pricing tier optimization"],
                    "positioning": f"Premium tailored scaling solutions for {profile.target_audience}",
                    "strategic_actions": strategic_actions,
                    "financial_feasibility": "CFO approved. Runway target is 18 months."
                }
            }

        return {}
