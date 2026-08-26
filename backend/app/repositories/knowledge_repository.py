from typing import Any
from uuid import UUID
from sqlalchemy import select
from app.db.models import QuestionKnowledge
from app.db.session import SessionLocal



class KnowledgeRepository:
    def find_questions_by_ids(self, ids: list[str]) -> list[dict[str, Any]]:
        if not ids:
            return[]
        stmt = select(QuestionKnowledge).where(QuestionKnowledge.id.in_(_uuid_values(ids)))
        with SessionLocal() as session:
            rows = session.execute(stmt).scalars().all()
        return [
            {
                "id": str(row.id),
                "database_id": row.database_id,
                "question": row.question,
                "answer": row.answer,
            }
            for row in rows
        ]
def _uuid_values(values: list[str]) -> list[UUID]:
    return [value if isinstance(value, UUID) else UUID(str(value)) for value in values]


knowledge_repository = KnowledgeRepository()
