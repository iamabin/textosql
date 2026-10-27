from typing import Any

# TODO need review seems not used yet
def build_schema_prompt(
        schema_context: dict[str, Any] | None,
        database_id: str = "",
) -> str:
    if not schema_context:
        return f"[DB_ID] {database_id}\n[Tables]\n(Cannot recall  table structure)"
    tables = schema_context.get("tables", [])
    columns = schema_context.get("columns", [])
    if not columns:
        columns = []

        for table in tables:
            table_columns = table.get("columns", [])

            for column in table_columns:
                columns.append(column)

    foreign_keys = schema_context.get("foreign_keys", [])
    columns_by_table: dict[str, list[dict[str, Any]]] = {}
    for column in columns:
        table_name = str(
            column.get("table_name") or column.get("tableName") or ""
        )
        columns_by_table.setdefault(table_name, []).append(column)
    lines = [f"[DB_ID] {schema_context.get('database_id') or database_id}"]

    for table in tables:
        table_name = str(
            table.get("table_name")
            or table.get("name")
            or table.get("tableName")
            or ""
        )
        if not table_name:
            continue
        lines.append(f"# Table: {table_name}")
        lines.append("[")
        for column in columns_by_table.get(table_name, []):
            column_name = (
                    column.get("column_name")
                    or column.get("name")
                    or column.get("columnName")
            )
            column_type = column.get("data_type") or column.get("type") or ""
            description = (
                    column.get("description") or column.get("comment") or ""
            )
            lines.append(
                f'(name="{column_name}", type="{column_type}", '
                f'description="{description}"),'
            )
        lines.append("]")
    lines.append("[Foreign keys]")
    if foreign_keys:
        for foreign_key in foreign_keys:
            source_table = (
                    foreign_key.get("source_table")
                    or foreign_key.get("sourceTable")
            )
            source_column = (
                    foreign_key.get("source_column")
                    or foreign_key.get("sourceColumn")
            )
            target_table = (
                    foreign_key.get("target_table")
                    or foreign_key.get("targetTable")
            )
            target_column = (
                    foreign_key.get("target_column")
                    or foreign_key.get("targetColumn")
            )
            lines.append(
                f"{source_table}.{source_column} = {target_table}.{target_column}"
            )
    else:
        lines.append("(None)")
    return "\n".join(lines)

