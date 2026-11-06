
from app.graph.constants import (
    END_NODE,
    PLAN_EXECUTE_NODE,
    PLANNER_NODE,
    PYTHON_GENERATE_NODE,
    REPORT_GENERATOR_NODE,
    SQL_GENERATE_NODE,
)
from app.graph.state import AgentState



def route_after_feasibility(state: AgentState) -> str:
    if state.get("feasibility", {}).get("answerable", False):
        return PLANNER_NODE
    return END_NODE

def route_after_human_feedback(state: AgentState) -> str:
    return state.get("human_feedback", {}).get("next_node", END_NODE)


def route_after_plan_execution(state:AgentState) -> str:
    return state.get("next_node", END_NODE)

PLAN_EXECUTION_ROUTE_MAP = {
    SQL_GENERATE_NODE: SQL_GENERATE_NODE,
    PYTHON_GENERATE_NODE: PYTHON_GENERATE_NODE,
    REPORT_GENERATOR_NODE: REPORT_GENERATOR_NODE,
    END_NODE: END_NODE,
}

HUMAN_ROUTE_MAP = {
    PLAN_EXECUTE_NODE: PLAN_EXECUTE_NODE,
    PLANNER_NODE: PLANNER_NODE,
    END_NODE: END_NODE,
    "input_required": END_NODE,
}