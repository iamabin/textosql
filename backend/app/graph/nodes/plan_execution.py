from app.graph.constants import (
    END_NODE,
    PYTHON_GENERATE_NODE,
    REPORT_GENERATOR_NODE,
    SQL_GENERATE_NODE,
)
from app.graph.state import AgentState



async def plan_execution_node(state: AgentState) -> AgentState:
    plan = state["plan"]
    current_step = state.get("current_step", 1)
    steps = plan["execution_plan"]

    if current_step > len(steps):
        return {
            "current_step": 1,
            "next_node": END_NODE,
        }


    actual_step = steps[current_step - 1]
    tool = actual_step["tool_to_use"]


    return {
        "next_node": tool,
    }