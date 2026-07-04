from typing import Dict, Any
from state.state import GrowthState
from agents.runner import AgentRunner

def run_marketing_node(state: GrowthState) -> Dict[str, Any]:
    """Executes the Marketing agent node logic."""
    runner = AgentRunner("marketing")
    return runner.invoke(state)
