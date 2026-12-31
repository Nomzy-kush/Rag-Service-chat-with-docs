from datetime import datetime

from pydantic import BaseModel


class SourceCreate(BaseModel):
    url: str


class SourceRead(BaseModel):
    id: int
    name: str
    status: str
    created_at: datetime
    chunk_count: int


class QueryRequest(BaseModel):
    question: str


class Citation(BaseModel):
    number: int
    document_title: str | None
    source_url: str
    snippet: str


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]