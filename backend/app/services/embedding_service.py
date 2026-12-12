import asyncio
import time
from collections.abc import Callable

from openai import AsyncOpenAI, OpenAI

from app.core.config import openai_api_key
from app.core.index_logger import get_index_logger, safe_error_detail

logger = get_index_logger()


def embed_texts(texts: list[str], model: str) -> list[list[float]]:
    client = OpenAI(api_key=openai_api_key())
    vectors: list[list[float]] = []
    for offset in range(0, len(texts), 128):
        response = client.embeddings.create(model=model, input=texts[offset : offset + 128])
        vectors.extend(item.embedding for item in response.data)
    return vectors


async def embed_texts_for_index(
    texts: list[str],
    model: str,
    on_batch_complete: Callable[[int, int], None] | None = None,
) -> list[list[float]]:
    batch_size = 128
    batches = [texts[offset : offset + batch_size] for offset in range(0, len(texts), batch_size)]
    if not batches:
        return []

    client = AsyncOpenAI(api_key=openai_api_key(), timeout=45.0, max_retries=1)
    semaphore = asyncio.Semaphore(3)
    batch_vectors: list[list[list[float]] | None] = [None] * len(batches)
    completed = 0

    async def embed_batch(index: int, batch: list[str]) -> None:
        nonlocal completed
        started_at = time.perf_counter()
        logger.info("embedding.batch.started batch=%d/%d input_count=%d", index + 1, len(batches), len(batch))
        try:
            async with semaphore:
                response = await client.embeddings.create(model=model, input=batch)
        except Exception as exc:
            logger.error(
                "embedding.batch.failed batch=%d/%d error_type=%s detail=%s",
                index + 1,
                len(batches),
                type(exc).__name__,
                safe_error_detail(exc),
            )
            raise
        ordered_data = sorted(response.data, key=lambda item: item.index)
        batch_vectors[index] = [item.embedding for item in ordered_data]
        completed += 1
        logger.info(
            "embedding.batch.completed batch=%d/%d completed=%d/%d elapsed_seconds=%.2f",
            index + 1,
            len(batches),
            completed,
            len(batches),
            time.perf_counter() - started_at,
        )
        if on_batch_complete is not None:
            on_batch_complete(completed, len(batches))

    tasks = [asyncio.create_task(embed_batch(i, batch)) for i, batch in enumerate(batches)]
    try:
        await asyncio.gather(*tasks)
    except BaseException:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise
    finally:
        await client.close()

    return [vector for batch in batch_vectors if batch is not None for vector in batch]
