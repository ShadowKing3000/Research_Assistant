from pathlib import Path

import chromadb

from .embeddings import EMBEDDING_MODEL


VECTOR_DATABASE_DIRECTORY = Path("data/vector_db")
COLLECTION_NAME = "research_paper_chunks"


def get_collection():
    client = chromadb.PersistentClient(
        path=str(VECTOR_DATABASE_DIRECTORY)
    )

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "hnsw:space": "cosine",
            "embedding_model": EMBEDDING_MODEL,
        },
    )


def chunk_metadata(chunk: dict) -> dict:
    return {
        "document_id": chunk["document_id"],
        "paper_title": chunk["paper_title"],
        "page_start": chunk["page_start"],
        "page_end": chunk["page_end"],
        "section_heading": chunk["section_heading"],
        "extraction_method": chunk["extraction_method"],
        "chunking_version": chunk["chunking_version"],
        "embedding_model": EMBEDDING_MODEL,
    }


def index_chunks(
    chunks: list[dict],
    embeddings: list[list[float]],
) -> None:
    if len(chunks) != len(embeddings):
        raise ValueError(
            "Each chunk must have exactly one embedding."
        )

    collection = get_collection()

    collection.upsert(
        ids=[chunk["chunk_id"] for chunk in chunks],
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[chunk_metadata(chunk) for chunk in chunks],
        embeddings=embeddings,
    )

def index_visual_descriptions(
    records: list[dict],
    embeddings: list[list[float]],
) -> None:
    if len(records) != len(embeddings):
        raise ValueError(
            "Each visual description needs one embedding."
        )

    collection = get_collection()

    collection.upsert(
        ids=[
            f"visual_{record['image_id']}"
            for record in records
        ],
        documents=[
            record["description"]
            for record in records
        ],
        metadatas=[
            {
                "document_id": record["document_id"],
                "paper_title": record["paper_title"],
                "page_start": record["page_number"],
                "page_end": record["page_number"],
                "section_heading": "Visual page description",
                "extraction_method": record["source_type"],
                "chunking_version": "vision_description_v1",
                "embedding_model": EMBEDDING_MODEL,
                "content_type": "vision_description",
                "image_path": record["image_path"],
                "vision_model": record["vision_model"],
            }
            for record in records
        ],
        embeddings=embeddings,
    )