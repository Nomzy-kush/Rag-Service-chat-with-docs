import httpx
from bs4 import BeautifulSoup

# Tags whose text is navigation or styling, not content worth indexing.
SKIP_TAGS = ["script", "style", "nav", "header", "footer", "noscript"]


async def load_url(url: str) -> tuple[str, str]:
    """Fetch a web page and return its (title, visible text)."""
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        response = await client.get(url, headers={"User-Agent": "rag-service/0.1"})
        response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(SKIP_TAGS):
        tag.decompose()

    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    else:
        title = url

    # Collapse runs of whitespace into single spaces.
    text = " ".join(soup.get_text(separator=" ").split())
    return title, text