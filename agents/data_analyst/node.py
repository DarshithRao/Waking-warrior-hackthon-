from typing import Dict, Any
from state.state import GrowthState
from agents.runner import AgentRunner

def run_data_analyst_node(state: GrowthState) -> Dict[str, Any]:
    """Executes the Data Analyst agent node logic."""
    runner = AgentRunner("data_analyst")
    return runner.invoke(state)
