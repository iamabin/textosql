
from app.graph.state import AgentState

from app.repositories.schema_repository import schema_repository

async def table_relation_node(state:AgentState)-> AgentState:
    """
    1. Select tables: Combine table and column relevance scores, keep the highest
       score for each table, and select the top six tables.
    2. Load columns: Retrieve all column definitions for the selected tables.
    3. Expand related tables: Use foreign keys to include tables that may be
       needed for JOINs, and load their column definitions.
    4. Save the schema: Store tables, columns, and foreign-key relationships
       in the state for downstream planning and SQL generation.
    """
    database_id = state.get("database_id", "")
    table_candidates = state.get("table_candidates", [])
    column_candidates = state.get("column_candidates", [])

    all_candidates = table_candidates + column_candidates

    scored: dict[str, float] = {}
    ## de repeat table_id and only keep the highest score
    for candidate in all_candidates:
        table_id = candidate.get("table_id")
        if not table_id:
            continue
        normalized_id = str(table_id)
        score = float(candidate.get("score") or 0.0)
        old_score = scored.get(normalized_id, 0.0)
        scored[normalized_id] = max(old_score, score)


    ranked = sorted(
        scored.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    table_ids = []

    for table_id , score in ranked[:6]:
        table_ids.append(table_id)

    tables_with_columns = schema_repository.find_tables_with_columns(
        database_id,
        table_ids,
    )
    foreign_keys = schema_repository.find_foreign_keys(
        database_id,
        table_ids,
    )
    # Collect the candidate tables and all table IDs involved in the foreign keys
    expanded_table_id_set = set(table_ids)




    for foreign_key in foreign_keys:
        source_table_id = foreign_key.get("source_table_id")
        target_table_id = foreign_key.get("target_table_id")

        if source_table_id is not None:
            expanded_table_id_set.add(source_table_id)

        if target_table_id is not None:
            expanded_table_id_set.add(target_table_id)


    if set(expanded_table_id_set) != set(table_ids):
        tables_with_columns = schema_repository.find_tables_with_columns(
            database_id,
            expanded_table_id_set,
        )
    columns = []

    for table in tables_with_columns:
        table_columns = table.get("columns", [])

        for column in table_columns:
            columns.append(column)
## TODO redundant columns
    relation = {
        "database_id": database_id,
        "tables": tables_with_columns,
        "columns": columns,
        "foreign_keys": foreign_keys,
    }
    ## TODO redundant relation

    return {
        "table_relation": relation,
        "schema_context": relation,
    }
