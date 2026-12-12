import asyncio

from fastapi import APIRouter, HTTPException
from openai import APIConnectionError, APIStatusError, APITimeoutError

from app.agents.rag_graph import rag_graph
from app.api.schemas.chat import ChatRequest, ChatResponse, Citation
from app.services.indexing_service import runtime

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(422, "질문을 입력해 주세요.")
    if runtime.status == "processing":
        raise HTTPException(503, "규정 색인 처리 중입니다. 완료 후 다시 질문해 주세요.")
    if runtime.active_collection is None:
        raise HTTPException(409, "관리자 페이지에서 규정 문서를 등록하고 색인해 주세요.")
    try:
        result = await asyncio.to_thread(rag_graph.invoke, {"question": question})
    except (APIConnectionError, APITimeoutError, APIStatusError) as exc:
        raise HTTPException(502, "OpenAI API 요청을 처리하지 못했습니다. API 키와 연결 상태를 확인해 주세요.") from exc
    except Exception as exc:
        raise HTTPException(502, "질문 처리 중 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.") from exc
    citations = [Citation(chunk_id=c["id"], source=c["source"], article=c["article"], text=c["text"]) for c in result.get("citations", [])]
    status = result.get("status", "insufficient_evidence")
    return ChatResponse(status=status, answer=result.get("answer", "등록된 규정에서 답을 확인할 수 없습니다."), citations=citations,
                        message=None if citations else "답변 근거가 충분하지 않아 출처를 연결하지 못했습니다.")
