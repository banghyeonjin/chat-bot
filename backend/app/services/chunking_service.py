import re
from dataclasses import dataclass

import tiktoken

from app.core.config import CHUNK_OVERLAP, CHUNK_TOKEN_LIMIT, SOURCE_FILENAME

ENCODING = tiktoken.get_encoding("cl100k_base")


@dataclass
class Chunk:
    id: str
    text: str
    article: str
    source: str
    token_count: int


def chunk_document(text: str) -> list[Chunk]:
    token_ids = ENCODING.encode(text)
    if not token_ids:
        return []
    chunks: list[Chunk] = []
    start = 0
    while start < len(token_ids):
        end = min(start + CHUNK_TOKEN_LIMIT, len(token_ids))
        piece = ENCODING.decode(token_ids[start:end]).strip()
        if piece:
            prefix = text[: len(ENCODING.decode(token_ids[:start]))]
            article_matches = re.findall(r"제\s*\d+조(?:\s*\([^\n)]*\))?", prefix)
            heading_matches = re.findall(r"#{1,4}\s+([^\n]+)", prefix)
            article = article_matches[-1] if article_matches else (heading_matches[-1].strip() if heading_matches else "서문")
            chunks.append(Chunk(f"chunk-{len(chunks) + 1:04d}", piece, article, SOURCE_FILENAME, len(token_ids[start:end])))
        if end == len(token_ids):
            break
        start = end - CHUNK_OVERLAP
    return chunks
