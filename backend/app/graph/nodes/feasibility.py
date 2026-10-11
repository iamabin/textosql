from app.core.llm import chat_text
from app.core.prompt_loader import render_prompt
from app.graph.state import AgentState
from app.schemas.schema_context import build_schema_prompt


async def feasibility_node(state: AgentState) -> AgentState:

    text = state.get("input","").strip()
    prompt = render_prompt(
        "feasibility_assessment.md",
        {
            "recalled_schema": build_schema_prompt(
                state.get("schema_context"),
                state.get("database_id", ""),
            ),
            "evidence": state.get("evidence", ""),
            "canonical_query": state.get("rewrite_query", text),
            "multi_turn": state.get("multi_turn_context", "(None)"),
        },
    )
    response = await chat_text(prompt)
    answerable = "[Request Type]: <Data Analysis>" in response or "data analysis" in response
    reason = response
    request_type = "data_question" if answerable else "unsupported"
    return {
        "feasibility": {
            "answerable": answerable,
            "reason": reason,
            "request_type": request_type,
        }
    }
