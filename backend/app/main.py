from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin_documents, admin_index, chat

app = FastAPI(title="사내규정 안내 챗봇 API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(chat.router)
app.include_router(admin_documents.router)
app.include_router(admin_index.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
