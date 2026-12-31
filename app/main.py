from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app import models
from app.db import get_session
from app.ingest import ingest_source
from app.llm import answer_question
from app.retrieval import search_chunks
from app.schemas import (
    Citation,
    QueryRequest,
    QueryResponse,
    SourceCreate,
    SourceRead,
)

app = FastAPI(title="rag-service")


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.post("/sources", response_model=SourceRead)
async def create_source(
    body: SourceCreate, session: AsyncSession = Depends(get_session)
):
    source = models.Source(name=body.url, status="pending")
    session.add(source)
    await session.commit()
    await session.refresh(source)
    source_id = source.id

    # Synchronous for now: we scrape, chunk, embed and store before responding.
    # This moves to a background worker in a later step.
    try:
        await ingest_source(session, source)
    except Exception as exc:
        await session.rollback()
        failed = await session.get(models.Source, source_id)
        if failed is not None:
            failed.status = "error"
            await session.commit()
        raise HTTPException(status_code=502, detail=f"Ingestion failed: {exc}") from exc

    return await _source_read(session, source)


@app.get("/sources/{source_id}", response_model=SourceRead)
async def get_source(source_id: int, session: AsyncSession = Depends(get_session)):
    source = await session.get(models.Source, source_id)
    if source is None:
        raise HTTPException(status_code=404, detail="Source not found")
    return await _source_read(session, source)


@app.post("/query", response_model=QueryResponse)
async def query(body: QueryRequest, session: AsyncSession = Depends(get_session)):
    chunks = await search_chunks(session, body.question)
    if not chunks:
        return QueryResponse(
            answer="There's nothing indexed yet to answer from. Add a source first.",
            citations=[],
        )

    try:
        answer = await answer_question(body.question, chunks)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Answer generation failed: {exc}") from exc

    citations = [
        Citation(
            number=i,
            document_title=chunk.document.title,
            source_url=chunk.document.uri or "",
            snippet=chunk.content[:200],
        )
        for i, chunk in enumerate(chunks, start=1)
    ]
    return QueryResponse(answer=answer, citations=citations)


async def _source_read(session: AsyncSession, source: models.Source) -> SourceRead:
    chunk_count = await session.scalar(
        select(func.count(models.Chunk.id))
        .join(models.Document, models.Chunk.document_id == models.Document.id)
        .where(models.Document.source_id == source.id)
    )
    return SourceRead(
        id=source.id,
        name=source.name,
        status=source.status,
        created_at=source.created_at,
        chunk_count=chunk_count or 0,
    )