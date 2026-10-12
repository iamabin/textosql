
from app.core.llm import chat_text_stream, strip_markdown_code
from app.core.prompt_loader import render_prompt
from app.graph.constants import SQL_GENERATE_NODE
from app.graph.state import AgentState
from app.graph.streaming import emit_node_stream
from app.schemas.schema_context import build_schema_prompt

async def sql_generation_node(state: AgentState) -> AgentState:
    plan = state.get("plan", {})
    step = plan.get("steps",[])[state.get("current_step",1)-1]
    instruction = step.get("instruction") or step.get("parameters", {}).get("instruction") or ""
    prompt = render_prompt(
        "sql_generate.md",
        {
            "dialect": "SQLite",
            "question": state.get("rewrite_query", state.get("input", "")),
            "schema_info": build_schema_prompt(state.get("schema_context"), state.get("database_id", "")),
            "evidence": state.get("evidence", ""),
            "execution_description": instruction,
        },
    )
    chunks: list[str] = []

    ## TODO  need review
    async for chunk in chat_text_stream(prompt):
        chunks.append(chunk)
        await emit_node_stream(SQL_GENERATE_NODE, chunk)
    response = "".join(chunks)

    sql = strip_markdown_code(response)

    return {
        "sql_generation_result": {
            "sql": sql,
            "explanation": f"Generate SQL based on the current step：{instruction}",
        }
    }