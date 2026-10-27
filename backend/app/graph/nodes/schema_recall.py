from sqlalchemy.dialects.mssql.information_schema import columns

from app.graph.state import AgentState
from app.retrieval.vector_store import vector_store


async def schema_recall_node(state: AgentState) -> AgentState:
    '''
        Retrieve candidate tables and columns using the query
        within the selected database.
    '''

    database_id = state.get("database_id", "california_schools")
    query = state.get("rewrite_query", state.get("input", ""))
    table_candidates = await vector_store.search(
        database_id,
        "table",
        query,
        limit=10,
    )

    column_candidates = await vector_store.search(
        database_id,
        "column",
        query,
        limit=30,
    )

    return {
        "table_candidates": _tidyup_table_docs(table_candidates),
        "column_candidates": _tidyup_column_docs(column_candidates),
    }


def _tidyup_table_docs(docs: list[dict]) -> list[dict]:
    result = []

    for doc in docs:
        metadata = doc.get("metadata", {})

        normalized_doc = {
            "table_id": metadata.get("tableId"),
            "table_name": metadata.get("tableName"),
            "content": doc.get("content"),
            "score": doc.get("score", 0.0),
        }

        result.append(normalized_doc)

    return result


def _tidyup_column_docs(docs: list[dict]) -> list[dict]:
    result = []

    for doc in docs:
        metadata = doc.get("metadata", {})

        normalized_doc = {
            "table_id": metadata.get("tableId"),
            "column_id": metadata.get("columnId"),
            "table_name": metadata.get("tableName"),
            "column_name": metadata.get("columnName"),
            "content": doc.get("content"),
            "score": doc.get("score", 0.0),
        }

        result.append(normalized_doc)

    return result
