from fastapi import APIRouter, File, HTTPException, UploadFile

from app.api.schemas.admin import ChunkItem
from app.services.chunking_service import Chunk
from app.services.document_service import validate_uploaded_document
from app.services.indexing_service import preview_document, runtime

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/document")
async def upload_document(file: UploadFile = File(...)):
    try:
        content = await validate_uploaded_document(file)
        text = content.decode("utf-8")
        chunks = await preview_document(text)
    except (ValueError, OSError) as exc:
        raise HTTPException(400, str(exc)) from exc
    runtime.source_text = text
    if runtime.active_collection is None:
        runtime.status, runtime.step, runtime.error = "uploaded", "문서 등록 및 청크 미리보기 완료", None
    return {"filename": file.filename, "chunk_count": len(chunks), "chunks": [ChunkItem(id=c.id, text=c.text, article=c.article, source=c.source, token_count=c.token_count) for c in chunks]}


@router.get("/chunks", response_model=list[ChunkItem])
async def chunks():
    source_text = runtime.source_text
    if source_text is None:
        raise HTTPException(404, "먼저 지정 문서를 제공해 주세요.")
    preview: list[Chunk] = await preview_document(source_text)
    return [ChunkItem(id=c.id, text=c.text, article=c.article, source=c.source, token_count=c.token_count) for c in preview]
