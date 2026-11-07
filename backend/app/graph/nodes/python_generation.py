import json
from app.core.llm import chat_text_stream, strip_markdown_code
from app.core.prompt_loader import render_prompt
from app.graph.constants import PYTHON_GENERATE_NODE
from app.graph.state import AgentState
from app.graph.streaming import emit_node_stream
from app.schemas.schema_context import build_schema_prompt

async def python_generation_node(state: AgentState) -> AgentState:

    plan = state.get("plan", {})
    step = plan.get("execution_plan", [])[state.get("current_step", 1) - 1]
    instruction = step.get("instruction") or step.get("parameters", {}).get("instruction") or ""
    sample_input = state.get("sql_execution_result", {}).get("data", [])
    prompt = render_prompt(
        "python_generate.md",
        {
            "python_memory": "512",
            "python_timeout": "30",
            "database_schema": build_schema_prompt(state.get("schema_context"), state.get("database_id", "")),
            "sample_input": json.dumps(sample_input[:20], ensure_ascii=False),
            "plan_description": json.dumps(step.get("parameters") or step.get("tool_parameters") or {}, ensure_ascii=False),
        },
    )
    chunks: list[str] = []
    ## TODO have a close look later
    async for chunk in chat_text_stream(prompt):
        chunks.append(chunk)
        await emit_node_stream(PYTHON_GENERATE_NODE, chunk)
    response = "".join(chunks)
    code = strip_markdown_code(response)
    return {"python_generation_result": {"code": code, "explanation": f"Python 分析步骤：{instruction}"}}
