import json
from pathlib import Path

from src.research_assistant.embeddings import embed_texts
from src.research_assistant.vector_store import (
    index_visual_descriptions,
)


DESCRIPTIONS_DIRECTORY = Path("data/image_metadata")
BATCH_SIZE = 10


def main():
    files = sorted(DESCRIPTIONS_DIRECTORY.glob("*.json"))

    if not files:
        print("No saved visual descriptions were found.")
        return

    records = [
        json.loads(file_path.read_text(encoding="utf-8"))
        for file_path in files
    ]

    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]

        descriptions = [
            record["description"]
            for record in batch
        ]

        embeddings = embed_texts(descriptions)

        index_visual_descriptions(
            batch,
            embeddings,
        )

        completed = min(start + BATCH_SIZE, len(records))
        print(f"Indexed {completed}/{len(records)} descriptions.")

    print("Visual descriptions added to text retrieval.")


if __name__ == "__main__":
    main()