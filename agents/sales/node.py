from typing import Dict, Any
from state.state import GrowthState
from agents.runner import AgentRunner

def run_sales_node(state: GrowthState) -> Dict[str, Any]:
    """Executes the Sales agent node logic."""
    runner = AgentRunner("sales")
    return runner.invoke(state)
