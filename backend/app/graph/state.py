from typing import Any, Literal, TypedDict


class AgentState(TypedDict, total=False):
    input: str
    database_id: str
    thread_id: str
    messages: list[dict[str, Any]]
    multi_turn_context: str
    rewrite_query: str
    evidence: str
    table_candidates: list[dict[str, Any]]
    column_candidates: list[dict[str, Any]]
    table_relation: dict[str, Any]
    schema_context: dict[str, Any]
    feasibility: dict[str, Any]
    plan: dict[str, Any]
    current_step: int
    repair_count: int
    next_node: str
    execution_outputs: dict[str, Any]
    ## Human node use
    confirmation_approved: bool | None
    confirmation_feedback: str
    human_next_node: str
    sql_generation_result: dict[str, Any]
    sql_execution_result: dict[str, Any]
    python_generation_result: dict[str, Any]
    python_execution_result: dict[str, Any]
    python_result: dict[str, Any]
    report: str
    errors: list[dict[str, Any]]


NodeStatus = Literal["pending", "running", "success", "error", "input_required"]

