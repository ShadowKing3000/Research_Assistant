import json
from pathlib import Path

from src.research_assistant.embeddings import (
    EmbeddingError,
    embed_texts,
)
from src.research_assistant.vector_store import index_chunks


BATCH_SIZE = 20


def main():
    chunks_path = Path(
        input("Path to chunk JSON: ").strip()
    )

    if not chunks_path.exists():
        print("Chunk JSON was not found.")
        return

    chunk_data = json.loads(
        chunks_path.read_text(encoding="utf-8")
    )

    chunks = chunk_data["chunks"]

    if not chunks:
        print("No chunks were found.")
        return

    print(f"Preparing to index {len(chunks)} chunks.")

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        texts = [chunk["text"] for chunk in batch]

        try:
            embeddings = embed_texts(texts)
            index_chunks(batch, embeddings)
        except EmbeddingError as error:
            print(f"Embedding failed: {error}")
            return

        completed = min(start + BATCH_SIZE, len(chunks))
        print(f"Indexed {completed}/{len(chunks)} chunks.")

    print("Vector indexing complete.")


if __name__ == "__main__":
    main()