from typing import Any, TypedDict

class AgentState(TypedDict, total=False):

    input:str
    database_id:str
    message: list[dict[str, Any]]
    multi_turn_context: str
    rewrite_query: str
    evidence: str
