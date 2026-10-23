from app.graph.constants import (
    END_NODE,
    PYTHON_GENERATE_NODE,
    REPORT_GENERATOR_NODE,
    SQL_GENERATE_NODE,
)
from app.graph.state import AgentState



async def plan_execution_node(state: AgentState) -> AgentState:
    plan = state.get("plan", {})

    steps = plan.get("steps", [])
    current_step = state.get("current_step", 1)
    if current_step > len(steps):
        return {"next_node": END_NODE, "current_step":1}
    step = steps[current_step - 1]

    tool = step.get("tool")
    if tool in {"sql", SQL_GENERATE_NODE}:
        next_node = SQL_GENERATE_NODE
    elif tool in {"python", PYTHON_GENERATE_NODE}:
        next_node = PYTHON_GENERATE_NODE
    elif tool in {"report", REPORT_GENERATOR_NODE}:
        next_node = REPORT_GENERATOR_NODE
    else:
        next_node = END_NODE
    return {"next_node": next_node, "current_step": current_step}
