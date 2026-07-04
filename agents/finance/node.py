from typing import Dict, Any
from state.state import GrowthState
from agents.runner import AgentRunner

def run_finance_node(state: GrowthState) -> Dict[str, Any]:
    """Executes the Finance agent node logic."""
    runner = AgentRunner("finance")
    return runner.invoke(state)
