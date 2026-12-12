import json

from openai import OpenAI

from app.core.config import CHAT_MODEL, openai_api_key


def generate_answer(question: str, chunks: list[dict]) -> dict:
    context = "\n\n".join(f"[{c['id']}] 출처: {c['source']} / {c['article']}\n{c['text']}" for c in chunks)
    client = OpenAI(api_key=openai_api_key())
    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": '너는 사내규정 안내 챗봇이다. 제공된 Context에 있는 사실만 한국어로 답하라. 근거가 부족하거나 질문이 규정 범위 밖이면 답을 추측하지 말고 등록된 규정에서 확인할 수 없다고 말하라. 아래 JSON 형식으로 출력하라: {"answer": "답변", "citation_ids": ["chunk-id"]}. citation_ids에는 답변에 실제 사용한 Context chunk id만 넣어라.'},
            {"role": "user", "content": f"질문: {question}\n\nContext:\n{context or '(검색된 문서 없음)'}"},
        ],
        response_format={"type": "json_object"},
    )
    raw = response.choices[0].message.content or "{}"
    data = json.loads(raw)
    allowed = {c["id"] for c in chunks}
    cited = [item for item in data.get("citation_ids", []) if item in allowed]
    return {"answer": str(data.get("answer", "등록된 규정에서 답을 확인할 수 없습니다.")), "citation_ids": cited}
