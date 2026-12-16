import json

from app.core.llm import chat_text
from app.core.prompt_loader import render_prompt
from app.graph.constants import REPORT_GENERATOR_NODE
from app.graph.state import AgentState


async def report_generation_node(state: AgentState) -> AgentState:
    prompt = render_prompt(
        "report_generate.md",
        {
            "json_example": json.dumps(
                {
                    "title": {"text": "SQL execution results"},
                    "tooltip": {"trigger": "axis"},
                    "xAxis": {"type": "category", "data": ["A", "B"]},
                    "yAxis": {"type": "value"},
                    "series": [{"type": "bar", "data": [1, 2]}],
                },
                ensure_ascii=False,
            ),
            "user_requirements_and_plan": _build_user_requirements_and_plan(state),
            "analysis_steps_and_data": _build_analysis_steps_and_data(state),
            "summary_and_recommendations": _current_report_instruction(state),
            "optimization_section": "",
        },
    )

    report = (await chat_text(prompt, temperature=0.2)).strip()
    outputs = dict(state.get("execution_outputs", {}))
    outputs[f"step_{state.get('current_step', 1)}"] = {"type": "report", "result": report}
    return {"report": report, "execution_outputs": outputs, "current_step": state.get("current_step", 1) + 1}



def _build_user_requirements_and_plan(state: AgentState) -> str:
    plan = state.get("plan", {})

    lines = [
        "## User Request",
        state.get("rewrite_query", state.get("input", "")),
        "",
        "## Execution Plan Overview",
        plan.get("thought_process", ""),
        "",
        "## Detailed Execution Steps",
    ]

    for index, step in enumerate(plan.get("execution_plan", []), start=1):
        params = step.get("tool_parameters", {})
        instruction = (
            params.get("instruction")
            or params.get("summary_and_recommendations")
            or ""
        )

        lines.extend([
            f"### Step {step.get('step', index)}",
            f"**Tool**: {step.get('tool_to_use', '')}",
            f"**Instruction**: {instruction}",
            "",
        ])

    return "\n".join(lines)


def _build_analysis_steps_and_data(state: AgentState) -> str:
    outputs = state.get("execution_outputs", {})
    if not outputs:
        return "No execution results available."
    lines = ["## Execution Results"]
    for key, value in outputs.items():
        lines.append(f"### {key}")
        lines.append("```json")
        lines.append(json.dumps(value, ensure_ascii=False, indent=2))
        lines.append("```")
    return "\n".join(lines)



def _current_report_instruction(state: AgentState) -> str:
    plan = state.get("plan", {})
    steps = plan.get("execution_plan", [])
    current_step = state.get("current_step", 1)
    if not 1 <= current_step <= len(steps):
        return "Summarize the analysis results."

    step = steps[current_step - 1]
    params = step.get("tool_parameters", {})

    return (
        params.get("summary_and_recommendations")
        or params.get("instruction")
        or "Summarize the analysis results."
    )