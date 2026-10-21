import asyncio
from typing import Any
from functools import lru_cache
from langchain_postgres import PGVector

from app.core.config import get_settings
from app.retrieval.embeddings import get_embeddings

COLLECTION_NAME = "bird_metadata"


@lru_cache
def get_pgvector() -> PGVector:
    return PGVector(
        embeddings=get_embeddings(),
        collection_name=COLLECTION_NAME,
        connection=get_settings().postgres_dsn,
        use_jsonb=True,
    )


class VectorStore:
    async def search(self,
                     database_id: str,
                     vector_type: str,
                     query: str,
                     limit: int = 5
                     ) -> list[dict[str, Any]]:
       store = get_pgvector()
       metadata_filter ={"vectorType":vector_type, "databaseId": database_id}

       def similarity_search_with_score():
           return store.similarity_search_with_score(
               query,
               k=limit,
               filter=metadata_filter,
           )
       # handover to thread and do the rest while waiting
       results = await asyncio.to_thread(similarity_search_with_score)
       output = []

       for doc, distance in results:
           item = {
               "id": getattr(doc, "id", None) or "",
               "content": doc.page_content,
               "metadata": doc.metadata or {},
               "score": 1.0 - float(distance),
           }

           output.append(item)

       return output
vector_store = VectorStore()
