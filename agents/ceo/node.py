from typing import Dict, Any
from state.state import GrowthState
from agents.runner import AgentRunner

def run_ceo_node(state: GrowthState) -> Dict[str, Any]:
    """Executes the CEO agent node logic."""
    runner = AgentRunner("ceo")
    return runner.invoke(state)
