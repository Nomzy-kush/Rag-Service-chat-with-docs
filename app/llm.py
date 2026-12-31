from anthropic import AsyncAnthropic

from app import models
from app.config import settings

SYSTEM_PROMPT = (
    "You answer questions using only the provided context. "
    "If the context does not contain the answer, say you don't know based on "
    "the source rather than guessing. Do not use outside knowledge. Be concise."
)

_client: AsyncAnthropic | None = None


def _get_client() -> AsyncAnthropic:
    # Built on first use, so the app can start (and /healthz works) even before
    # the Anthropic key is set.
    global _client
    if _client is None:
        _client = AsyncAnthropic(api_key=settings.anthropic_api_key)
    return _client


def _build_context(chunks: list[models.Chunk]) -> str:
    return "\n\n".join(
        f"[{i}] {chunk.content}" for i, chunk in enumerate(chunks, start=1)
    )


async def answer_question(question: str, chunks: list[models.Chunk]) -> str:
    """Ask Claude to answer the question using only the retrieved chunks."""
    context = _build_context(chunks)
    user_message = (
        f"Context:\n{context}\n\n"
        f"Question: {question}\n\n"
        "Answer using only the context above, and cite the chunk numbers you "
        "used, like [1] or [2]."
    )

    response = await _get_client().messages.create(
        model=settings.answer_model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    return response.content[0].text