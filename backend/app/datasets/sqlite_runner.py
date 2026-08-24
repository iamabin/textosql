import sqlite3
from pathlib import Path
from typing import Any


def run_sqlite_query(path: Path, sql: str, limit: int = 1000) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Database file not found: {path}")
    with sqlite3.connect(path) as connection:
        cursor = connection.execute(sql)
        columns = [description[0] for description in cursor.description or []]
        rows = cursor.fetchmany(limit)

    row_objects = []

    for row in rows:
        row_object = {}

        for index, value in enumerate(row):
            column_name = columns[index].replace("`", "").replace('"', "")

            if value is None:
                row_object[column_name] = ""
            else:
                row_object[column_name] = str(value)

        row_objects.append(row_object)
    return {
        "columns": [column.replace("`", "").replace('"', "") for column in columns],
        "rows": [list(row.values()) for row in row_objects],
        "data": row_objects,
    }
