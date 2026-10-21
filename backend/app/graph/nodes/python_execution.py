import json
from app.graph.state import AgentState
from app.sandbox.python_executor import execute_python


async def python_execution_node(state: AgentState) -> AgentState:
    code = state.get("python_generation_result", {}).get("code", "")
    input_data = state.get("sql_execution_result", {}).get("data", [])
    result = execute_python(code, json.dumps(input_data, ensure_ascii=False))
    return {
        "python_execution_result": result
    }
