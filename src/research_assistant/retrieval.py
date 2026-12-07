from .embeddings import embed_texts
from .vector_store import get_collection


def retrieve_text_evidence(
    question: str,
    result_count: int = 3,  # Reduced from 5 to 3 to speed up local LLM processing
    document_id: str | None = None,
) -> list[dict]:
    collection = get_collection()

    if collection.count() == 0:
        return []

    question_embedding = embed_texts([question])[0]

    query_arguments = {
        "query_embeddings": [question_embedding],
        "n_results": result_count,
        "include": ["documents", "metadatas", "distances"],
    }

    if document_id:
        query_arguments["where"] = {
            "document_id": document_id
        }

    results = collection.query(**query_arguments)

    evidence = []

    for text, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        evidence.append(
            {
                "text": text,
                "paper_title": metadata["paper_title"],
                "page_start": metadata["page_start"],
                "page_end": metadata["page_end"],
                "section_heading": metadata["section_heading"],
                "content_type": metadata.get(
                    "content_type",
                    "text_chunk",
                ),
                "distance": distance,
            }
        )

    return evidence