from app.core.llm import chat_text

from app.core.prompt_loader import render_prompt
from app.graph.constants import PYTHON_ANALYZE_NODE
from app.graph.state import AgentState
from app.graph.streaming import emit_node_stream


async def python_analysis_node(state: AgentState) -> AgentState:
    current_step = state.get("current_step", 1)
    python_output = state.get("python_execution_result", {})
    prompt = render_prompt(
        "python_analyze.md",
        {
            "python_output": python_output,
            "user_query": state.get("rewrite_query", state.get("input", "")),
        },
    )
    summary = (await chat_text(prompt)).strip()
    result = {"summary": summary, "data": python_output}
    outputs = dict(state.get("execution_outputs", {}))
    outputs[f"step_{current_step}_analysis"] = summary
    return {
        "python_result": result,
        "execution_outputs": outputs,
        "current_step": current_step + 1,
    }