import json
import urllib.request
from urllib.error import HTTPError, URLError
from .config import EMBEDDING_MODEL, OLLAMA_EMBED_URL, OLLAMA_TIMEOUT_SECONDS


class EmbeddingError(RuntimeError):
    pass


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    payload = json.dumps({
        "model": EMBEDDING_MODEL,
        "input": texts
    }).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_EMBED_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=OLLAMA_TIMEOUT_SECONDS) as response:
            data = json.load(response)
    except HTTPError as e:
        raise EmbeddingError(f"Ollama HTTP {e.code}: {e.read().decode()}")
    except URLError as e:
        raise EmbeddingError(f"Connection error: {e}")

    if "embeddings" not in data:
        raise EmbeddingError(
            "Ollama did not return embeddings. Ensure you are using an embedding model like nomic-embed-text.")

    return data["embeddings"]