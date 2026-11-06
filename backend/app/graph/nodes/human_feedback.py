from app.graph.constants import END_NODE, PLAN_EXECUTE_NODE, PLANNER_NODE
from app.graph.state import AgentState


async def human_feedback_node(state: AgentState) -> AgentState:
    approved = state.get("confirmation_approved")
    if approved is None:
        return {"human_next_node": "input_required"}
    repair_count = state.get("repair_count", 1)
    if repair_count >= 3:
        return {"human_next_node": END_NODE}
    if approved:
        return {"human_next_node": PLAN_EXECUTE_NODE}
    next_feedback = state.get("confirmation_feedback") or "Plan rejected by user"
    return {
        "confirmation_feedback": next_feedback,
        "human_next_node": PLANNER_NODE,
        "repair_count": repair_count + 1,
    }
