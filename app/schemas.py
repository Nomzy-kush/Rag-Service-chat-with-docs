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