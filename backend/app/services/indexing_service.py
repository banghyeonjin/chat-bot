import asyncio
import time
import uuid
from dataclasses import dataclass, field

from app.core.config import EMBEDDING_MODELS
from app.core.index_logger import get_index_logger, safe_error_detail
from app.services.chunking_service import Chunk, chunk_document
from app.services.embedding_service import embed_texts_for_index
from app.vectorstores.chroma_store import create_collection, delete_collection

logger = get_index_logger()


def _timestamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _index_error_message(exc: Exception) -> str:
    error_type = type(exc).__name__
    if error_type == "APIConnectionError":
        return "OpenAI API에 연결할 수 없습니다. 네트워크 연결을 확인한 뒤 다시 시도해 주세요."
    if error_type == "APITimeoutError":
        return "OpenAI 임베딩 요청 시간이 초과됐습니다. 잠시 후 다시 시도해 주세요."
    if error_type == "AuthenticationError":
        return "OpenAI API 인증에 실패했습니다. 프로젝트 루트 .env의 API 키를 확인해 주세요."
    if error_type == "RateLimitError":
        return "OpenAI API 요청 한도에 도달했습니다. 잠시 후 다시 시도해 주세요."
    if error_type == "RuntimeError" and "OPENAI_API_KEY" in str(exc):
        return "OPENAI_API_KEY가 설정되지 않았습니다. 프로젝트 루트 .env를 확인해 주세요."
    return f"색인 처리에 실패했습니다 ({error_type})."


@dataclass
class Runtime:
    source_text: str | None = None
    chunks: list[Chunk] = field(default_factory=list)
    active_collection: object | None = None
    active_collection_name: str | None = None
    embedding_model: str | None = None
    status: str = "not_registered"
    step: str = "문서가 등록되지 않았습니다."
    error: str | None = None
    indexed_at: str | None = None
    progress_current: int = 0
    progress_total: int = 0
    job_id: str | None = None
    updated_at: str | None = None
    index_task: asyncio.Task[None] | None = field(default=None, repr=False)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def status_payload(self) -> dict:
        return {
            "status": self.status,
            "step": self.step,
            "error": self.error,
            "embedding_model": self.embedding_model,
            "chunk_count": len(self.chunks) if self.active_collection is not None else 0,
            "document_registered": self.source_text is not None,
            "indexed_at": self.indexed_at,
            "progress_current": self.progress_current,
            "progress_total": self.progress_total,
            "job_id": self.job_id,
            "updated_at": self.updated_at,
            "vector_db": "ChromaDB EphemeralClient (백엔드 메모리)",
        }


runtime = Runtime()


async def preview_document(source_text: str) -> list[Chunk]:
    return await asyncio.to_thread(chunk_document, source_text)


async def index_document(source_text: str, model: str) -> None:
    if model not in EMBEDDING_MODELS:
        raise ValueError("지원하지 않는 임베딩 모델입니다.")
    async with runtime.lock:
        job_id = runtime.job_id or uuid.uuid4().hex[:10]
        started_at = time.perf_counter()
        old_collection_name = runtime.active_collection_name
        old_status = "ready" if runtime.active_collection is not None else "uploaded"
        runtime.status, runtime.step, runtime.error = "processing", "문서 청크 생성", None
        runtime.progress_current, runtime.progress_total = 0, 0
        runtime.updated_at = _timestamp()
        logger.info("index.started job_id=%s model=%s", job_id, model)
        candidate_name = f"regulations_{uuid.uuid4().hex[:12]}"
        candidate = None
        try:
            chunks = await preview_document(source_text)
            if not chunks:
                raise ValueError("색인할 텍스트가 없습니다.")
            logger.info("index.chunking.completed job_id=%s chunk_count=%d", job_id, len(chunks))
            runtime.updated_at = _timestamp()
            runtime.progress_current = 0
            runtime.progress_total = (len(chunks) + 127) // 128

            def update_embedding_progress(current: int, total: int) -> None:
                runtime.progress_current = current
                runtime.progress_total = total
                runtime.step = f"청크 임베딩 생성 ({current}/{total} 배치)"
                runtime.updated_at = _timestamp()

            runtime.step = f"청크 임베딩 생성 (0/{runtime.progress_total} 배치)"
            runtime.updated_at = _timestamp()
            embeddings = await embed_texts_for_index(
                [c.text for c in chunks],
                model,
                on_batch_complete=update_embedding_progress,
            )
            runtime.step = "새 ChromaDB 색인 저장"
            runtime.updated_at = _timestamp()
            logger.info("index.vectordb_save.started job_id=%s vector_count=%d", job_id, len(embeddings))
            save_started_at = time.perf_counter()
            candidate = await asyncio.to_thread(create_collection, candidate_name)
            await asyncio.to_thread(
                candidate.add,
                ids=[c.id for c in chunks],
                documents=[c.text for c in chunks],
                embeddings=embeddings,
                metadatas=[{"article": c.article, "source": c.source, "token_count": c.token_count} for c in chunks],
            )
            logger.info(
                "index.vectordb_save.completed job_id=%s vector_count=%d elapsed_seconds=%.2f",
                job_id,
                len(embeddings),
                time.perf_counter() - save_started_at,
            )
            # Publish the new index only after every vector has been stored.
            runtime.active_collection = candidate
            runtime.active_collection_name = candidate_name
            runtime.embedding_model = model
            runtime.chunks = chunks
            runtime.source_text = source_text
            runtime.indexed_at = time.strftime("%Y-%m-%d %H:%M:%S")
            runtime.status, runtime.step, runtime.error = "ready", "색인 완료", None
            runtime.updated_at = _timestamp()
            logger.info(
                "index.completed job_id=%s chunk_count=%d elapsed_seconds=%.2f",
                job_id,
                len(chunks),
                time.perf_counter() - started_at,
            )
            if old_collection_name:
                await asyncio.to_thread(delete_collection, old_collection_name)
        except Exception as exc:
            failed_stage = runtime.step
            if candidate is not None:
                await asyncio.to_thread(delete_collection, candidate_name)
            runtime.status = old_status if runtime.active_collection is not None else "failed"
            runtime.step = "색인 실패"
            runtime.error = _index_error_message(exc)
            runtime.updated_at = _timestamp()
            logger.error(
                "index.failed job_id=%s stage=%s error_type=%s detail=%s",
                job_id,
                failed_stage,
                type(exc).__name__,
                safe_error_detail(exc),
            )
            raise


def get_chunks() -> list[Chunk]:
    return runtime.chunks


def active_models() -> list[str]:
    return EMBEDDING_MODELS
