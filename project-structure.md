# 프로젝트 구조 설계서

## 1. 기준과 범위

| 항목 | 내용 |
| --- | --- |
| 기준 문서 | [requirements.md](requirements.md), [function-breakdown.md](function-breakdown.md), [사내규정_한결브릿지인베스트먼트_초안.md](사내규정_한결브릿지인베스트먼트_초안.md) |
| 기존 구조 | 문서·실습 템플릿은 있으나 애플리케이션 프론트엔드·백엔드 폴더는 없음 |
| 이번 작업 | 사전 생성한 디렉터리 구조에 1차 MVP 소스·실행 설정을 채움. 실제 비밀값은 소스·문서에 기록하지 않음 |
| 기술 스택 | React + Vite + TypeScript, Python + FastAPI, LangGraph, 메모리 ChromaDB, OpenAI `gpt-6-luna` |
| 상태 | 채팅과 관리자 두 화면. 관리자 색인 요청은 완료·실패까지 기다리며, 처리 중에는 채팅을 중단한다. 메모리 색인은 백엔드 종료 시 사라진다. |

## 2. 기능과 모듈

| F-ID / R-ID | 모듈·파일 | 책임 | 의존성 | T-ID |
| --- | --- | --- | --- | --- |
| F-01 / R-01, R-07, R-09 | `backend/app/services/document_service.py`, `chunking_service.py`, `embedding_service.py`, `indexing_service.py` | 고정 Markdown 로딩, 청크 분할·미리보기, 선택 모델 임베딩 및 색인 준비 | FastAPI 관리자 API, OpenAI Embeddings API, ChromaDB | T-01, T-07, T-09 |
| F-01 / R-01 | `backend/app/vectorstores/chroma_store.py` | 프로세스 메모리 안의 ChromaDB 컬렉션 저장·검색·상태 조회 | `chromadb` 메모리 모드 | T-01, T-11 |
| F-02 / R-02, R-06, R-10 | `backend/app/api/routes/chat.py`, `backend/app/services/retrieval_service.py` | 질문 검증, 활성 모델로 질문 임베딩, 관련 청크 검색 | FastAPI, LangGraph, Embeddings API, ChromaDB | T-02, T-06, T-10 |
| F-03 / R-03, R-05 | `backend/app/agents/rag_graph.py`, `backend/app/services/answer_service.py` | 검색 근거를 구성하고 LLM 답변·출처 연결 | LangGraph, OpenAI `gpt-6-luna` | T-03, T-05 |
| F-04 / R-04 | `backend/app/agents/rag_graph.py` | 검색 근거가 부족한 경우 답변 보류 상태로 종료 | Retriever 결과, LangGraph 분기 | T-04 |
| F-05 / R-06 | `backend/app/api/routes/`, `backend/app/api/schemas/` | 입력·처리 오류를 사용자 응답으로 변환 | FastAPI, Pydantic | T-06 |
| F-06 / R-08, R-09 | `frontend/src/pages/AdminPage.tsx`, `backend/app/api/routes/admin_documents.py` | 지정 문서 제공, 청크 미리보기 | React UI, Admin API, Document Loader·Chunking | T-08, T-09 |
| F-07 / R-07, R-10, R-11, R-12 | `frontend/src/pages/AdminPage.tsx`, `backend/app/api/routes/admin_index.py`, `backend/app/services/indexing_service.py` | 임베딩 모델 선택, 색인 상태 표시, 색인·재색인 완료 대기 | FastAPI, OpenAI Embeddings API, 메모리 ChromaDB | T-07, T-10, T-11, T-12 |
| F-02, F-03 / R-02, R-03 | `frontend/src/pages/ChatPage.tsx`, `frontend/src/services/api.ts` | 질문 제출, 답변·출처·보류·오류 표시 | React UI, Chat API | T-02, T-03, T-04, T-05, T-06 |

## 3. 폴더와 파일 구조

아래 파일 구조에 사용자 채팅, 관리자 문서·색인 관리 및 RAG 처리 코드가 들어 있다.

```text
Chat-Bot/
├── README.md                         # 설치·실행 안내
├── .gitignore                        # 비밀 키·캐시·빌드 산출물 제외
├── .env.example                      # 환경 변수 예시(실제 키 없음)
├── project-structure.md              # 현재 구조 계약 문서
├── 사내규정_한결브릿지인베스트먼트_초안.md  # 기존 고정 데이터 원문
├── backend/
│   ├── requirements.txt              # 백엔드 의존성 목록
│   └── app/
│       ├── __init__.py               # 빈 Python 패키지 표식
│       ├── main.py                   # FastAPI 진입점
│       ├── core/
│       │   ├── __init__.py           # 빈 Python 패키지 표식
│       │   └── config.py              # 설정·환경 변수 읽기
│       ├── api/
│       │   ├── __init__.py           # 빈 Python 패키지 표식
│       │   ├── routes/
│       │   │   ├── __init__.py       # 빈 Python 패키지 표식
│       │   │   ├── chat.py            # 채팅 API
│       │   │   ├── admin_documents.py # 문서 제공·청크 API
│       │   │   └── admin_index.py     # 모델·색인 작업·상태 API
│       │   └── schemas/
│       │       ├── __init__.py       # 빈 Python 패키지 표식
│       │       ├── chat.py            # 채팅 요청·응답 형식
│       │       └── admin.py           # 관리자 요청·응답 형식
│       ├── agents/
│       │   ├── __init__.py           # 빈 Python 패키지 표식
│       │   └── rag_graph.py           # LangGraph RAG 흐름
│       ├── services/
│       │   ├── __init__.py           # 빈 Python 패키지 표식
│       │   ├── document_service.py    # 고정 원문 로딩
│       │   ├── chunking_service.py    # 30토큰 청크·2토큰 겹침
│       │   ├── embedding_service.py   # OpenAI Embeddings 호출
│       │   ├── indexing_service.py   # 색인·재색인 및 완료 대기 상태
│       │   ├── retrieval_service.py  # 관련 청크 검색
│       │   └── answer_service.py     # LLM 답변·출처 조립
│       └── vectorstores/
│           ├── __init__.py           # 빈 Python 패키지 표식
│           └── chroma_store.py        # 메모리 ChromaDB 연결
└── frontend/
    ├── package.json                  # 프론트엔드 의존성·실행 스크립트
    ├── index.html                    # 빈 파일: Vite HTML 진입 파일
    ├── vite.config.ts                # 빈 파일: Vite 설정
    ├── tsconfig.json                 # 빈 파일: TypeScript 설정
    └── src/
        ├── main.tsx                  # React 진입 파일
        ├── App.tsx                   # 두 화면 연결
        ├── pages/
        │   ├── ChatPage.tsx          # 채팅 화면
        │   └── AdminPage.tsx         # 관리자 화면
        ├── components/
        │   ├── ChatPanel.tsx         # 질문·답변 UI
        │   ├── CitationList.tsx      # 출처 표시
        │   ├── ChunkPreview.tsx      # 청크 미리보기
        │   └── IndexStatus.tsx       # 색인 상태·모델·청크 수 표시
        ├── services/
        │   └── api.ts                # 백엔드 API 호출 경계
        ├── types/
        │   ├── chat.ts               # 채팅 자료 형식
        │   └── admin.ts              # 관리자 자료 형식
        └── styles/
            └── global.css            # 공통 스타일
```

## 4. 데이터와 API 계약

아래 API 계약은 구현된 경로와 데이터 흐름을 요약한다. 관리자 색인 요청은 완료 또는 실패 응답까지 기다린다.

| 호출자 → 수신자 | 입력 필드·타입 | 출력 필드·타입 | 실패 코드·응답 | 계약 문서 |
| --- | --- | --- | --- | --- |
| Chat UI → FastAPI `POST /api/chat` | `question: string` | `status`, `answer`, `citations`, `message` | `invalid_input`, `insufficient_evidence`, `service_error`; 성공처럼 보이는 답을 내지 않음 | `requirements.md` R-02~R-06, `function-breakdown.md` Chat API 초안 |
| Admin UI → `POST /api/admin/document` | 지정된 Markdown 파일 | 파일·청크 미리보기 | 잘못된 파일명·다른 원문·빈 파일 | `requirements.md` R-01, R-08, R-09 |
| Admin UI → `GET /api/admin/models`, `POST /api/admin/index` | 지원 임베딩 모델 ID, 색인 실행 요청 | 처리 상태·활성 모델·메모리 색인 청크 수 | 임베딩·저장 실패, 이전 활성 모델 유지 | `requirements.md` R-07, R-10~R-12 |
| Admin UI → `GET /api/admin/status`, `GET /api/admin/chunks` | 상태·청크 조회 | 등록·처리 상태, 활성 모델, 청크 수·텍스트 | 문서 미등록·상태 조회 실패 안내 | `requirements.md` R-09, R-11 |

## 5. 상태와 오류 흐름

- 관리자 색인 상태는 준비 전 → 처리 중 → 완료 또는 실패로 구분한다.
- 관리자 색인·재색인 요청은 작업 완료나 실패가 결정될 때까지 대기 상태를 유지한다. 화면이 먼저 완료로 표시하지 않는다.
- 색인 준비·재색인 중에는 채팅 요청을 받지 않는다.
- 모델 변경 색인은 새 청크·벡터 저장이 전부 끝난 뒤 활성 모델과 색인을 함께 바꾼다. 실패하면 이전 색인·모델을 유지한다.
- ChromaDB는 메모리 모드이므로 백엔드 종료 시 벡터 색인이 사라진다. 재시작 후 고정 원문 파일을 다시 색인하고 완료될 때까지 채팅을 사용할 수 없다.
- 질문·답변 이력은 보관하지 않는다. 원문 문서 외부 전송, 질문 임베딩, 검색 Context의 LLM 전송은 기존 요구사항을 따른다.
- 초기 시연에는 로그인·접근 제한이 없어 관리자 페이지도 제한 없이 접근 가능하다.

## 6. 실행과 검증

| 항목 | 계획 |
| --- | --- |
| 필수 구성 | Python + FastAPI, React + Vite + TypeScript, LangGraph, ChromaDB, OpenAI API |
| 환경 변수 이름 | `OPENAI_API_KEY`, 선택 `OPENAI_CHAT_MODEL`, `OPENAI_EMBEDDING_MODEL`. 실제 키는 이 구조에 기록하지 않는다. |
| 실행 명령 | 백엔드 `uvicorn app.main:app --reload`; 프론트엔드 `npm run dev`. 세부 준비는 `README.md`를 따른다. |
| 검증 기준 | `function-breakdown.md`의 T-01~T-12를 사용한다. 이번 작업에서는 테스트 파일을 만들거나 실행하지 않는다. |
| 구현 상태 | 화면, API, LangGraph, 임베딩·ChromaDB 처리와 실행 설정을 구현했다. |

## 확인 필요 사항과 단계 판정

| 미정 사항 | 담당·확인 방법·시점 | 영향·진행 가능 범위 |
| --- | --- | --- |
| 관리자 임베딩 모델 지원 목록 | 프로젝트 담당자, 기능 구현 전 | 기본값 `text-embedding-3-small` 외 선택 목록 확정 필요 |
| 관리자 파일 제공 UI 방식 | 프로젝트 담당자, 프론트엔드 구현 전 | 파일 업로드와 로컬 파일 선택 중 방식 미정 |
| 관리자 요청 최대 대기 시간·진행 표시 | 프로젝트 담당자, API 구현 전 | 요청은 완료까지 기다리기로 결정됐고 제한·상세 표시 미정 |
| 패키지 버전 및 실행 환경 변수 | 프로젝트 구조·구현 단계 | 코드와 의존성 파일은 비어 있으므로 버전 미확정 |

- 판정: **확인 필요**
- 근거: 요청한 두 화면과 RAG 처리 경로를 구현했다. 사용자가 앞서 요청한 미정사항 답변의 구체 선택 값이 대화에 보이지 않아, 파일 업로드, small·large 임베딩 모델 선택, 제한 없는 완료 대기 기본값을 적용했다.
- 실행 검증: 테스트 스위트는 실행하지 않았다. 실제 OpenAI API 모델 권한과 설치 환경에 따른 실행 확인은 사용자가 실행 시 확인해야 한다.
- 다음 권장 작업: README의 순서대로 백엔드와 프론트엔드를 실행하고 관리자 화면에서 첫 색인을 만든다.
