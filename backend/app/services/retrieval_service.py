from app.core.config import TOP_K
from app.services.embedding_service import embed_texts
from app.services.indexing_service import runtime


def retrieve(question: str) -> list[dict]:
    if runtime.active_collection is None or not runtime.embedding_model:
        return []
    query_vector = embed_texts([question], runtime.embedding_model)[0]
    result = runtime.active_collection.query(query_embeddings=[query_vector], n_results=min(TOP_K, len(runtime.chunks)))
    ids = result.get("ids", [[]])[0]
    docs = result.get("documents", [[]])[0]
    metadata = result.get("metadatas", [[]])[0]
    return [
        {"id": item_id, "text": docs[i], "article": metadata[i].get("article", ""), "source": metadata[i].get("source", "")}
        for i, item_id in enumerate(ids)
    ]
