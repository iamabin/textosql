from typing import Any
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import aliased, selectinload

from app.db.models import DbColumn, DbForeignKey, DbTable
from app.db.session import SessionLocal


class SchemaRepository:
    def find_tables_with_columns(self, database_id: str, table_ids: list[str]) -> list[dict[str, Any]]:
        if not table_ids:
            return []
        stmt = (
            select(DbTable)
            .options(selectinload(DbTable.columns))
            .where(
                DbTable.database_id == database_id,
                DbTable.id.in_(_uuid_values(table_ids)),
            )
            .order_by(DbTable.name)

        )
        with SessionLocal() as session:
            tables = session.execute(stmt).scalars().all()
        return [_table_to_dict(table) for table in tables]

    def find_foreign_keys(self, database_id: str, table_ids: list[str] | None = None )-> list[dict[str, Any]]:
        source_column = aliased(DbColumn)
        target_column = aliased(DbColumn)
        source_table = aliased(DbTable)
        target_table = aliased(DbTable)
        stmt = (
                    select(
                        DbForeignKey,
                        source_column,
                        source_table,
                        target_column,
                        target_table,
                    )
                    .join(source_column, DbForeignKey.source_column_id == source_column.id)
                    .join(source_table, source_column.table_id == source_table.id)
                    .join(target_column, DbForeignKey.target_column_id == target_column.id)
                    .join(target_table, target_column.table_id == target_table.id)
                    .where(source_table.database_id == database_id)
                )

        if table_ids:
                    ids = _uuid_values(table_ids)
                    stmt = stmt.where(
                        or_(
                            source_table.id.in_(ids),
                            target_table.id.in_(ids),
                        )
                    )
        stmt = stmt.order_by(
            source_table.name,
            source_column.name,
            target_table.name,
            target_column.name,
        )
        with SessionLocal() as session:
            rows = session.execute(stmt).all()
        return [
            {
                "source_table_id": str(source_table_row.id),
                "source_table": source_table_row.name,
                "source_column_id": str(source_column_row.id),
                "source_column": source_column_row.name,
                "target_table_id": str(target_table_row.id),
                "target_table": target_table_row.name,
                "target_column_id": str(target_column_row.id),
                "target_column": target_column_row.name,
            }
            for (
                _,
                source_column_row,
                source_table_row,
                target_column_row,
                target_table_row,
            ) in rows
        ]









def _uuid_values(values: list[str]) -> list[UUID]:
    return [value if isinstance(value, UUID) else UUID(str(value)) for value in values]


def _table_to_dict(table: DbTable) -> dict[str, Any]:
    return {
        "table_id": str(table.id),
        "table_name": table.name,
        "description": table.description,
        "columns": [
            {
                "table_id": str(table.id),
                "table_name": table.name,
                "column_id": str(column.id),
                "column_name": column.name,
                "data_type": column.type,
                "description": column.description,
                "is_primary_key": column.is_primary_key,
            }
            for column in table.columns
        ],
    }
schema_repository = SchemaRepository()
