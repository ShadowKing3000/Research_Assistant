import json
from pathlib import Path

from src.research_assistant.chunking import create_chunks, save_chunks


def main():
    extraction_path = Path(
        input("Path to extracted PDF JSON: ").strip()
    )

    if not extraction_path.exists():
        print("Extraction JSON was not found.")
        return

    extracted_document = json.loads(
        extraction_path.read_text(encoding="utf-8")
    )

    chunks = create_chunks(extracted_document)

    output_path = extraction_path.with_name(
        f"{extraction_path.stem}_chunks.json"
    )

    save_chunks(extracted_document, chunks, output_path)

    print(f"Created {len(chunks)} chunks.")
    print(f"Saved chunks to: {output_path}")


if __name__ == "__main__":
    main()