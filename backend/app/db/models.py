import uuid

from sqlalchemy import Boolean, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass

class Base(DeclarativeBase):
    pass


class DbTable(Base):
    __tablename__ = "db_table" # correspond to `db_table` in PostgreSQL

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    database_id: Mapped[str] = mapped_column(String(255), index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str] = mapped_column(Text)
    columns: Mapped[list["DbColumn"]] = relationship(
        back_populates="table",
        order_by="DbColumn.name",
    )


class DbColumn(Base):
    __tablename__ = "db_column"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    table_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("db_table.id"))
    name: Mapped[str] = mapped_column(String(255), index=True)
    type: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    is_primary_key: Mapped[bool] = mapped_column(Boolean)
    table: Mapped[DbTable] = relationship(back_populates="columns")
    source_foreign_keys: Mapped[list["DbForeignKey"]] = relationship(
        back_populates="source_column",
        foreign_keys="DbForeignKey.source_column_id",
    )
    target_foreign_keys: Mapped[list["DbForeignKey"]] = relationship(
        back_populates="target_column",
        foreign_keys="DbForeignKey.target_column_id",
    )


class DbForeignKey(Base):
    __tablename__ = "db_foreign_key"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    source_column_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("db_column.id"))
    target_column_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("db_column.id"))
    source_column: Mapped[DbColumn] = relationship(
        back_populates="source_foreign_keys",
        foreign_keys=[source_column_id],
    )
    target_column: Mapped[DbColumn] = relationship(
        back_populates="target_foreign_keys",
        foreign_keys=[target_column_id],
    )


class QuestionKnowledge(Base):
    __tablename__ = "question_knowledge"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    database_id: Mapped[str] = mapped_column(String(255), index=True)
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)

class GlossaryKnowledge(Base):
    __tablename__ = "glossary_knowledge"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    database_id: Mapped[str] = mapped_column(String(255), index=True)
    term: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    synonyms: Mapped[str | None] = mapped_column(String(255))