from app.graph.constants import END_NODE
from app.graph.state import AgentState

ANSWERABLE_ROUTE = "answerable"


def route_after_feasibility(state: AgentState) -> str:
    # TODO
    if state.get("feasibility", {}).get("answerable", False):
        return ANSWERABLE_ROUTE
    return END_NODE