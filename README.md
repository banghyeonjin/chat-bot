# 사내규정 안내 챗봇

가상 회사 한결브릿지인베스트먼트의 고정 사내규정 Markdown을 검색해 근거 조항과 함께 안내하는 1차 MVP입니다. 채팅 화면과 관리자 페이지는 React/Vite/TypeScript 프론트엔드, FastAPI 백엔드로 구성됩니다. LangGraph가 검색과 답변 단계를 연결합니다.

## 기능

- `/` 채팅 화면: 질문을 보내고 등록된 규정 근거와 출처 조항을 확인합니다.
- `/admin` 관리자 화면: 정해진 Markdown 원문 제공, 30토큰 청크 미리보기(2토큰 겹침), 임베딩 모델 선택, 색인 상태 확인을 제공합니다.
- OpenAI Embeddings API로 문서와 질문을 같은 모델로 임베딩합니다. 선택지는 `text-embedding-3-small`, `text-embedding-3-large`입니다.
- 답변 생성 모델 기본값은 `gpt-6-luna`입니다.
- ChromaDB는 EphemeralClient 메모리 저장을 사용합니다. 백엔드가 종료되면 색인이 사라집니다.
- 질문 기록을 서버에 저장하지 않습니다. 모델 요청 처리를 위해 문서 청크, 질문, 검색 Context가 OpenAI API로 전송됩니다.

## 사전 준비

- Python 3.10 이상
- Node.js와 npm
- OpenAI API 키 및 해당 API 모델 사용 권한

프로젝트 루트의 `.env` 파일에 `OPENAI_API_KEY`를 설정합니다. 이 파일은 Git에서 제외되며 실제 키를 README나 코드에 넣지 마세요. 변수 예시는 `.env.example`을 참고하세요. 답변 모델을 바꾸려면 `OPENAI_CHAT_MODEL`을 설정할 수 있습니다.

## 실행

### 1. 백엔드

PowerShell 터미널에서:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

API 문서는 `http://localhost:8000/docs`에서 볼 수 있습니다.

### 2. 프론트엔드

별도의 PowerShell 터미널에서:

```powershell
cd C:\Users\User\multi-agent-5\Chat-Bot\frontend
npm.cmd install
npm.cmd run dev
```

PowerShell에서는 `npm` 대신 `npm.cmd`를 사용하면 `npm.ps1` 실행 정책 오류를 피할 수 있습니다. PowerShell 실행 정책을 변경할 필요가 없습니다.

Vite가 출력하는 주소(기본 `http://localhost:5173`)를 열고, `데이터 관리자`에서 `사내규정_한결브릿지인베스트먼트_초안.md` 파일을 선택한 뒤 색인을 완료하세요. 그 다음 채팅 화면에서 규정에 관한 질문을 입력합니다.

## 동작 한계

- 초기 시연용으로 로그인과 관리자 접근 제한이 없습니다.
- 관리자 문서 선택은 프로젝트에 포함된 지정 파일에 한정됩니다.
- 관리자 색인 요청은 완료 또는 실패할 때까지 기다립니다. 처리 중 채팅 API는 일시 중단됩니다.
- 임베딩 모델 재색인은 새 색인을 완성한 다음 활성화하며 실패 시 기존 색인을 유지합니다.
- 패키지 버전은 아직 고정하지 않았습니다.
- 이 MVP는 법률 검토 전 가상 규정 초안을 사용합니다.
