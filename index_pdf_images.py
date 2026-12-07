import json
from pathlib import Path

from src.research_assistant.image_embeddings import embed_images
from src.research_assistant.image_vector_store import index_page_images
from src.research_assistant.page_images import render_pdf_pages


BATCH_SIZE = 4


def main():
    pdf_path = Path(input("Path to PDF: ").strip())
    extraction_path = Path(
        input("Path to extracted JSON: ").strip()
    )

    if not pdf_path.exists() or not extraction_path.exists():
        print("The PDF or extracted JSON path was not found.")
        return

    extracted_document = json.loads(
        extraction_path.read_text(encoding="utf-8")
    )

    document_id = extracted_document["document_id"]
    paper_title = extracted_document["metadata"]["title"]

    print("Rendering PDF pages...")
    page_images = render_pdf_pages(pdf_path, document_id)

    print(f"Embedding {len(page_images)} rendered pages...")

    for start in range(0, len(page_images), BATCH_SIZE):
        batch = page_images[start:start + BATCH_SIZE]

        image_paths = [
            Path(page["image_path"])
            for page in batch
        ]

        embeddings = embed_images(image_paths)

        index_page_images(
            batch,
            embeddings,
            paper_title,
        )

        completed = min(start + BATCH_SIZE, len(page_images))
        print(f"Indexed {completed}/{len(page_images)} pages.")

    print("Visual indexing complete.")


if __name__ == "__main__":
    main()