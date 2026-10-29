from app.graph.constants import END_NODE, PLAN_EXECUTE_NODE, PLANNER_NODE
from app.graph.state import AgentState, HumanFeedbackState


async def human_feedback_node(state: AgentState) -> AgentState:
    feedback = HumanFeedbackState()
    feedback.update(state.get("human_feedback", {}))
    approved = feedback.get("approved")

    if approved is None:
        return {
            "human_feedback": {
                "next_node": "input_required",
            }
        }

    repair_count = state.get("repair_count", 1)

    if repair_count >= 3:
        feedback["next_node"] = END_NODE
        return {"human_feedback": feedback}

    if approved:
        feedback["next_node"] = PLAN_EXECUTE_NODE
        return {"human_feedback": feedback}

    feedback["feedback"] = feedback.get("feedback") or "Plan rejected by user"
    feedback["next_node"] = PLANNER_NODE

    return {
        "human_feedback": feedback,
        "repair_count": repair_count + 1,
    }