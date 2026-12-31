from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app import models
from app.config import settings
from app.embeddings import embed_texts


async def search_chunks(session: AsyncSession, question: str) -> list[models.Chunk]:
    """Embed the question and return the top-k most similar chunks.

    cosine_distance comes from pgvector: smaller means more similar, so we order
    ascending and take the closest few. The chunk's document is eager-loaded with
    selectinload so we can read its title and URL for citations without a second
    lazy query (which would fail in async code).
    """
    query_vector = (await embed_texts([question], input_type="query"))[0]
    distance = models.Chunk.embedding.cosine_distance(query_vector)

    result = await session.execute(
        select(models.Chunk)
        .options(selectinload(models.Chunk.document))
        .order_by(distance)
        .limit(settings.top_k)
    )
    return list(result.scalars().all())