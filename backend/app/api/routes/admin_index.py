import asyncio
import time
import uuid

from fastapi import APIRouter, HTTPException

from app.api.schemas.admin import IndexRequest
from app.core.index_logger import get_index_logger
from app.services.indexing_service import active_models, index_document, runtime

router = APIRouter(prefix="/api/admin", tags=["admin"])
logger = get_index_logger()


async def _run_index_job(source_text: str, model: str) -> None:
    try:
        await index_document(source_text, model)
    except Exception as exc:
        logger.error("index.background_task_failed job_id=%s error_type=%s", runtime.job_id, type(exc).__name__)


@router.get("/models")
async def models():
    return {"models": [{"id": value, "label": value} for value in active_models()], "default": "text-embedding-3-small"}


@router.get("/status")
async def status():
    return runtime.status_payload()


@router.post("/index", status_code=202)
async def index(request: IndexRequest):
    source_text = runtime.source_text
    if source_text is None:
        raise HTTPException(409, "먼저 지정 문서를 제공해 주세요.")
    if request.embedding_model not in active_models():
        raise HTTPException(422, "지원하지 않는 임베딩 모델입니다.")

    if runtime.status == "processing" or (runtime.index_task is not None and not runtime.index_task.done()):
        raise HTTPException(409, "이미 색인 작업이 진행 중입니다.")

    runtime.status = "processing"
    runtime.step = "색인 작업 시작"
    runtime.error = None
    runtime.progress_current = 0
    runtime.progress_total = 0
    runtime.job_id = uuid.uuid4().hex[:10]
    runtime.updated_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    logger.info("index.requested job_id=%s model=%s", runtime.job_id, request.embedding_model)
    runtime.index_task = asyncio.create_task(_run_index_job(source_text, request.embedding_model))
    return runtime.status_payload()
