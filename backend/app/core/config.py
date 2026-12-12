import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-6-luna")
DEFAULT_EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
EMBEDDING_MODELS = ["text-embedding-3-small", "text-embedding-3-large"]
CHUNK_TOKEN_LIMIT = 30
CHUNK_OVERLAP = 2
SOURCE_FILENAME = "사내규정_한결브릿지인베스트먼트_초안.md"
SOURCE_PATH = PROJECT_ROOT / SOURCE_FILENAME
TOP_K = 5


def openai_api_key() -> str:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENAI_API_KEY가 설정되지 않았습니다. 프로젝트 루트 .env 파일을 확인하세요.")
    return key
