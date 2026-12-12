import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


def get_index_logger() -> logging.Logger:
    logger = logging.getLogger("chatbot.indexing")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.propagate = False
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    log_dir = Path(__file__).resolve().parents[2] / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        log_dir / "indexing.log",
        maxBytes=2_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    return logger


def safe_error_detail(exc: Exception) -> str:
    detail = str(exc)
    secret = os.getenv("OPENAI_API_KEY", "").strip()
    if secret:
        detail = detail.replace(secret, "[REDACTED]")
    return detail[:500]
