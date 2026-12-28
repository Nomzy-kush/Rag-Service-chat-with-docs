def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    """Split text into overlapping chunks.

    chunk_size and overlap are counted in words. The overlap repeats a few words
    from the end of one chunk at the start of the next, so an idea isn't cut
    cleanly in half at a boundary. Word counts are a rough stand-in for tokens —
    good enough here, and it keeps us off a heavier tokenizer dependency.
    """
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        chunk = words[start : start + chunk_size]
        chunks.append(" ".join(chunk))
        if start + chunk_size >= len(words):
            break
    return chunks