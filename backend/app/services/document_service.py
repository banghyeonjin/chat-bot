from pathlib import Path

from fastapi import UploadFile

from app.core.config import SOURCE_FILENAME, SOURCE_PATH


async def validate_uploaded_document(file: UploadFile) -> bytes:
    if Path(file.filename or "").name != SOURCE_FILENAME:
        raise ValueError(f"지정된 파일명 {SOURCE_FILENAME}만 등록할 수 있습니다.")
    content = await file.read()
    if not content.strip():
        raise ValueError("빈 문서는 등록할 수 없습니다.")
    canonical = SOURCE_PATH.read_bytes()
    if content != canonical:
        raise ValueError("프로젝트의 지정 규정 원문과 내용이 다른 파일입니다.")
    try:
        content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("문서는 UTF-8 Markdown이어야 합니다.") from exc
    return content
