import json


from app.core.llm import chat_text_stream, json_schema_format, parse_model
from app.core.prompt_loader import render_prompt
from app.graph.constants import PLANNER_NODE
from app.graph.state import AgentState
from app.graph.streaming import emit_node_stream
from app.schemas.plan import Plan
from app.schemas.schema_context import build_schema_prompt

async def planner_node(state: AgentState) -> AgentState:
    feedback = state.get("confirmation_feedback", "")
    prompt = render_prompt(
        "planner.md",
        {
            "user_question": state.get("rewrite_query", state.get("input", "")),
            "schema": build_schema_prompt(state.get("schema_context"), state.get("database_id", "")),
            "evidence": state.get("evidence", ""),
            "semantic_model": "",
            "plan_validation_error": feedback,
            "format": json.dumps(Plan.model_json_schema(), ensure_ascii=False, indent=2),
        },
    )
    chunks: list[str] = []
    async for chunk in chat_text_stream(prompt, response_format=json_schema_format(Plan)):
        chunks.append(chunk)
        await emit_node_stream(PLANNER_NODE, chunk)
    response = "".join(chunks)
    plan = parse_model(response, Plan).model_dump(exclude_none=True)
    return {
        "plan": plan,
        "current_step": 1,
        "execution_outputs": {},
        "confirmation_approved": None,
        "confirmation_feedback": "",
        "human_next_node": "",
    }