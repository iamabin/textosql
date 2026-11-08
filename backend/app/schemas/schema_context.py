from typing import Any


# TODO need review seems not used yet used in feasibility node

def build_schema_prompt(
        schema_context: dict[str, Any]|None,
        database_id: str = "",
) -> str:
    """Build schema text directly from tables, their columns, and foreign keys."""
    if schema_context is None:
        return f"[DB_ID] {database_id}\n[Tables]\n(No schema available)"
    tables = schema_context.get("tables", [])
    foreign_keys = schema_context.get("foreign_keys", [])

    lines = [
        f"[DB_ID] {schema_context.get('database_id')}"
    ]
    # Format tables and their columns as schema text for the LLM.
    for table in tables:

        table_name = table.get("table_name")

        lines.append(f"# Table: {table_name}")
        lines.append("[")

        # Read columns directly from their parent table.
        for column in table.get("columns", []):
            column_name = column.get("column_name")

            column_type = column.get("data_type")

            description = column.get("description")

            lines.append(
                f'(name="{column_name}", type="{column_type}", '
                f'description="{description}"),'
            )

        lines.append("]")

    lines.append("[Foreign keys]")

    if foreign_keys:
        for foreign_key in foreign_keys:
            source_table = foreign_key.get("source_table")

            source_column = foreign_key.get("source_column")

            target_table = foreign_key.get("target_table")

            target_column = foreign_key.get("target_column")

            lines.append(
                f"{source_table}.{source_column} = "
                f"{target_table}.{target_column}"
            )
    else:
        lines.append("(None)")
    lines = "\n".join(lines)
    return lines
