from pathlib import Path

import chromadb

from .image_embeddings import IMAGE_EMBEDDING_MODEL


VECTOR_DATABASE_DIRECTORY = Path("data/vector_db")
IMAGE_COLLECTION_NAME = "research_page_images"


def get_image_collection():
    client = chromadb.PersistentClient(
        path=str(VECTOR_DATABASE_DIRECTORY)
    )

    return client.get_or_create_collection(
        name=IMAGE_COLLECTION_NAME,
        metadata={
            "hnsw:space": "cosine",
            "embedding_model": IMAGE_EMBEDDING_MODEL,
        },
    )


def index_page_images(
    page_images: list[dict],
    embeddings: list[list[float]],
    paper_title: str,
) -> None:
    if len(page_images) != len(embeddings):
        raise ValueError(
            "Each rendered page must have one image embedding."
        )

    collection = get_image_collection()

    collection.upsert(
        ids=[page["image_id"] for page in page_images],
        embeddings=embeddings,
        documents=[
            f"Rendered page {page['page_number']} from {paper_title}"
            for page in page_images
        ],
        metadatas=[
            {
                "document_id": page["document_id"],
                "paper_title": paper_title,
                "page_number": page["page_number"],
                "image_path": page["image_path"],
                "dpi": page["dpi"],
                "content_type": "rendered_pdf_page",
                "embedding_model": IMAGE_EMBEDDING_MODEL,
            }
            for page in page_images
        ],
    )