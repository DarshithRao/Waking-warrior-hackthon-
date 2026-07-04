import os
from typing import Dict, Any, Callable
from pydantic import BaseModel, Field
from state import BGOSState

class AgentConfig(BaseModel):
    """Configuration model for an individual BGOS Agent."""
    name: str = Field(..., description="Name of the agent (e.g. CEO, Marketing).")
    role: str = Field(..., description="Role description.")
    prompt_path: str = Field(..., description="Path to the agent's system prompt text file.")
    temperature: float = Field(default=0.2, description="LLM temperature setting.")

    def load_system_prompt(self) -> str:
        """Dynamically load the system prompt from its txt file."""
        if not os.path.exists(self.prompt_path):
            raise FileNotFoundError(f"System prompt file not found: {self.prompt_path}")
        with open(self.prompt_path, "r", encoding="utf-8") as f:
            return f.read().strip()


# Define configurations for the 5 agents
AGENT_REGISTRY: Dict[str, AgentConfig] = {
    "ceo": AgentConfig(
        name="CEO",
        role="Strategic Orchestrator",
        prompt_path=os.path.join("agents", "ceo", "system_prompt.txt"),
        temperature=0.3
    ),
    "marketing": AgentConfig(
        name="Marketing",
        role="Growth & Acquisition Strategist",
        prompt_path=os.path.join("agents", "marketing", "system_prompt.txt"),
        temperature=0.5
    ),
    "sales": AgentConfig(
        name="Sales",
        role="Conversion & Retention Engine",
        prompt_path=os.path.join("agents", "sales", "system_prompt.txt"),
        temperature=0.4
    ),
    "finance": AgentConfig(
        name="Finance",
        role="Fiscal Guard & Resource Allocator",
        prompt_path=os.path.join("agents", "finance", "system_prompt.txt"),
        temperature=0.1
    ),
    "data_analyst": AgentConfig(
        name="Data Analyst",
        role="Insights & Telemetry Engine",
        prompt_path=os.path.join("agents", "data_analyst", "system_prompt.txt"),
        temperature=0.0
    )
}


class BGOSAgentNode:
    """
    Wraps an agent's execution logic as a LangGraph node.
    """
    def __init__(self, agent_id: str):
        if agent_id not in AGENT_REGISTRY:
            raise ValueError(f"Unknown agent ID: {agent_id}")
        self.config = AGENT_REGISTRY[agent_id]
        self.agent_id = agent_id

    def execute(self, state: BGOSState) -> Dict[str, Any]:
        """
        Executes the agent logic.
        In a production system, this invokes the LLM using the system prompt and the current state.
        For initialization/hackathon purposes, this provides structured state transitions.
        """
        system_prompt = self.config.load_system_prompt()
        log_message = f"[{self.config.name}] Executing phase: {state.get('current_phase', 'Discover')}."
        
        # Append node execution logs
        execution_logs = state.get("execution_logs", []) + [log_message]
        
        # Modify the state according to agent identity (Simulated logic for hackathon)
        updates: Dict[str, Any] = {
            "active_agent": self.config.name,
            "execution_logs": execution_logs
        }
        
        # Simple simulated behavior depending on the agent
        if self.agent_id == "data_analyst":
            updates["market_readiness"] = min(100.0, state.get("market_readiness", 50.0) + 2.0)
            updates["business_health_score"] = min(100.0, state.get("business_health_score", 50.0) + 1.0)
        elif self.agent_id == "marketing":
            updates["lead_score"] = min(100.0, state.get("lead_score", 50.0) + 5.0)
            updates["growth_score"] = min(100.0, state.get("growth_score", 50.0) + 3.0)
        elif self.agent_id == "sales":
            updates["customer_health"] = min(100.0, state.get("customer_health", 50.0) + 4.0)
        elif self.agent_id == "finance":
            updates["revenue_opportunity"] = state.get("revenue_opportunity", 10000.0) + 1500.0
        elif self.agent_id == "ceo":
            updates["executive_summary"] = (
                f"Business Growth OS run in phase {state.get('current_phase')}. "
                f"All department reports synthesized. Overall Health Score: {state.get('business_health_score')}%."
            )
            
        return updates


def get_agent_node(agent_id: str) -> Callable[[BGOSState], Dict[str, Any]]:
    """Returns a callable node function for LangGraph."""
    node_instance = BGOSAgentNode(agent_id)
    return node_instance.execute
