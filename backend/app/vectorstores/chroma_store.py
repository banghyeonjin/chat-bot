import chromadb

client = chromadb.EphemeralClient()


def create_collection(name: str):
    return client.create_collection(name=name, metadata={"hnsw:space": "cosine"})


def delete_collection(name: str) -> None:
    try:
        client.delete_collection(name=name)
    except Exception:
        pass
