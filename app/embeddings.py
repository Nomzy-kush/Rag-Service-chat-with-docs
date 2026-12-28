import httpx

from app.config import settings

VOYAGE_URL = "https://api.voyageai.com/v1/embeddings"

# Voyage accepts up to 1000 inputs per call; we stay well under that.
BATCH_SIZE = 128


async def embed_texts(
    texts: list[str], input_type: str = "document"
) -> list[list[float]]:
    """Turn a list of texts into embedding vectors using Voyage AI.

    input_type is "document" when indexing and "query" when searching —
    Voyage uses it to tune the embedding for each side of the retrieval.
    """
    if not texts:
        return []

    headers = {"Authorization": f"Bearer {settings.voyage_api_key}"}
    vectors: list[list[float]] = []

    async with httpx.AsyncClient(timeout=60) as client:
        for start in range(0, len(texts), BATCH_SIZE):
            batch = texts[start : start + BATCH_SIZE]
            payload = {
                "model": settings.embedding_model,
                "input": batch,
                "input_type": input_type,
                "output_dimension": settings.embedding_dim,
            }
            response = await client.post(VOYAGE_URL, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            # Voyage returns embeddings in the same order as the input.
            vectors.extend(item["embedding"] for item in data["data"])

    return vectors