from pathlib import Path

from app.core.config import get_settings
from app.datasets.bird_loader import database_path
from app.datasets.sqlite_runner import run_sqlite_query
from app.graph.state import AgentState

# Todo too much splitted logic
async def sql_execution_node(state: AgentState) -> AgentState:
    current_step = state.get("current_step", 1)
    sql = state.get("sql_generation_result", {}).get("sql", "")
    settings = get_settings()
    bird_root = settings.bird_dev_root
    # if not bird_root.is_absolute():
    #     backend_dir = Path(__file__).resolve().parents[3]
    #     bird_root = (backend_dir / bird_root).resolve()
    sqlite_path = database_path(bird_root, state.get("database_id", ""))
    # execute SQL and obtain the database results.
    result_set = run_sqlite_query(sqlite_path, sql)
    result = _build_success_result(sql, result_set)
    outputs = dict(state.get("execution_outputs", {}))
    outputs[f"step_{current_step}"] = _result_set_for_execution_output(result)
    return {
        "sql_execution_result": result,
        "execution_outputs": outputs,
        "current_step": current_step + 1,
    }

# TODO Why design like this?
def _build_success_result(sql: str, result_set: dict) -> dict:
    columns = result_set.get("columns", [])
    data = result_set.get("data", [])
    return {
        "success": True,
        "sql": sql,
        "error": "",
        "resultSet": {
            "column": columns,
            "data": data,
            "errorMsg": None,
        },
        "display": _build_display_spec(columns),
        **result_set,
    }


def _result_set_for_execution_output(result: dict) -> dict:
    return {
        "column": result.get("columns", []),
        "data": result.get("data", []),
        "errorMsg": None,
    }

## TODO not sure if used
def _build_display_spec(columns: list[str]) -> dict:
    if not columns:
        return {
            "type": "table",
            "title": "SQL has been generated; waiting for external execution",
            "x": None,
            "y": [],
        }
    return {
        "type": "table",
        "title": "SQL execution results",
        "x": columns[0],
        "y": columns[1:],
    }