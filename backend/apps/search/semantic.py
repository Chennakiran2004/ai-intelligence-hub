from functools import lru_cache
import os

from django.conf import settings
from dotenv import load_dotenv

load_dotenv(settings.BASE_DIR / ".env")
load_dotenv(settings.BASE_DIR.parent / "ai_engine" / ".env")


@lru_cache(maxsize=1)
def get_collection():
    import chromadb

    from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is required for semantic search.")
    client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
    embedding = OpenAIEmbeddingFunction(api_key=api_key, model_name=settings.CHROMA_EMBEDDING_MODEL)
    return client.get_or_create_collection(name=settings.CHROMA_COLLECTION_NAME, embedding_function=embedding)


def upsert_document(document_id, text, metadata):
    if not text or not text.strip() or not settings.SEMANTIC_SEARCH_ENABLED:
        return
    collection = get_collection()
    collection.upsert(ids=[str(document_id)], documents=[text[:100000]], metadatas=[metadata])


def semantic_search(query, user_id, limit=10):
    if not settings.SEMANTIC_SEARCH_ENABLED:
        return []
    collection = get_collection()
    result = collection.query(
        query_texts=[query],
        n_results=min(limit, 50),
        where={"$or": [{"user_id": str(user_id)}, {"visibility": "global"}]},
    )
    matches = []
    ids = (result.get("ids") or [[]])[0]
    docs = (result.get("documents") or [[]])[0]
    metas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]
    for idx, doc, meta, distance in zip(ids, docs, metas, distances):
        matches.append({"id": idx, "text": doc, "metadata": meta, "distance": distance})
    return matches
