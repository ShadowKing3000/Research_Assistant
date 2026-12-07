import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import os

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434",
).rstrip("/")
OLLAMA_CHAT_URL = f"{OLLAMA_BASE_URL}/api/chat"
OLLAMA_EMBED_URL = f"{OLLAMA_BASE_URL}/api/embed"
EMBEDDING_MODEL = "nomic-embed-text"


class EmbeddingError(RuntimeError):
    pass


def embed_texts(
    texts: list[str],
    model: str = EMBEDDING_MODEL,
) -> list[list[float]]:
    if not texts:
        return []

    payload = json.dumps(
        {
            "model": model,
            "input": texts,
        }
    ).encode("utf-8")

    request = Request(
        OLLAMA_EMBED_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            data = json.load(response)
    except HTTPError as error:
        details = error.read().decode("utf-8")

        raise EmbeddingError(
            f"Ollama embedding request failed: "
            f"HTTP {error.code} - {details}"
        ) from error
    except URLError as error:
        raise EmbeddingError(
            "Could not connect to local Ollama."
        ) from error

    embeddings = data.get("embeddings")

    if not isinstance(embeddings, list):
        raise EmbeddingError("Ollama returned no embeddings.")

    if len(embeddings) != len(texts):
        raise EmbeddingError(
            "Ollama returned a different number of embeddings than texts."
        )

    return embeddings