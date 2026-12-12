from pydantic import BaseModel


class IndexRequest(BaseModel):
    embedding_model: str


class ModelOption(BaseModel):
    id: str
    label: str


class ChunkItem(BaseModel):
    id: str
    text: str
    article: str
    source: str
    token_count: int
