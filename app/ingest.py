from sqlalchemy.ext.asyncio import AsyncSession

from app import models
from app.chunking import chunk_text
from app.embeddings import embed_texts
from app.loader import load_url


async def ingest_source(session: AsyncSession, source: models.Source) -> int:
    """Load the source URL, chunk it, embed the chunks, and store everything.

    Returns the number of chunks created. The source's `name` holds the URL.
    """
    title, text = await load_url(source.name)

    document = models.Document(source=source, title=title, uri=source.name)
    session.add(document)

    pieces = chunk_text(text)
    vectors = await embed_texts(pieces)

    for content, embedding in zip(pieces, vectors):
        session.add(
            models.Chunk(
                document=document,
                content=content,
                embedding=embedding,
                token_count=len(content.split()),
            )
        )

    source.status = "ready"
    await session.commit()
    return len(pieces)