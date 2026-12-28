# rag-service

A small retrieval-augmented generation service I'm building to learn backend engineering in Python. The idea is a "chat with a website" API: point it at a source, it scrapes and indexes the content, then answers questions about it with citations.

This is a work in progress, built in stages. Right now it's just the foundation — project layout, database, and migrations. The query side comes next.

## What's here so far

- A FastAPI app with a health check
- Postgres with the pgvector extension, running in Docker
- SQLAlchemy models and an Alembic migration for the schema (sources, documents, chunks)

## Requirements

- Python 3.12+
- Docker, for Postgres

## Running it

Start the database:

```
docker compose up -d
```

Set up the environment and install dependencies:

```
cp .env.example .env
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create the tables:

```
alembic upgrade head
```

Start the API:

```
uvicorn app.main:app --reload
```

Then open http://localhost:8000/healthz — it should return `{"status": "ok"}`. The interactive docs are at http://localhost:8000/docs.

## Schema

Three tables:

- `sources` — one row per thing I ingest (a website, a set of documents)
- `documents` — the raw items loaded from a source
- `chunks` — the indexed pieces, each with its text and an embedding vector

## Roadmap

- [x] Project setup, database, migrations
- [ ] Ingestion: scrape a source, chunk it, embed, store
- [ ] Retrieval and a `/query` endpoint
- [ ] Streaming responses with citations
- [ ] Auth, rate limiting, background jobs
- [ ] Evaluation and deployment
