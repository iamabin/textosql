from functools import lru_cache

from langchain_openai import OpenAIEmbeddings

from app.core.config import get_settings

settings = get_settings()

@lru_cache
def get_embeddings() -> OpenAIEmbeddings:
    settings = get_settings()

    return OpenAIEmbeddings(
        model=settings.embedding_model,
        base_url=settings.embedding_base_url,
        api_key=settings.embedding_api_key,
        check_embedding_ctx_length=False,
        tiktoken_enabled=False,
    )