from src.research_assistant.image_embeddings import embed_visual_query
from src.research_assistant.image_vector_store import get_image_collection


def search_visual_pages(
    query: str,
    result_count: int = 5,
) -> list[dict]:
    collection = get_image_collection()

    if collection.count() == 0:
        return []

    query_embedding = embed_visual_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=result_count,
        include=["metadatas", "documents", "distances"],
    )

    matches = []

    for metadata, document, distance in zip(
        results["metadatas"][0],
        results["documents"][0],
        results["distances"][0],
    ):
        matches.append(
            {
                "paper_title": metadata["paper_title"],
                "page_number": metadata["page_number"],
                "image_path": metadata["image_path"],
                "distance": distance,
                "description": document,
            }
        )

    return matches


def main():
    query = input("What visual element are you looking for? ").strip()

    if not query:
        print("Please enter a visual search query.")
        return

    matches = search_visual_pages(query)

    if not matches:
        print("No visual pages were indexed yet.")
        return

    print("\nVisual search results:")
    print("=" * 60)

    for number, match in enumerate(matches, start=1):
        print(f"\n{number}. {match['paper_title']}")
        print(f"Page: {match['page_number']}")
        print(f"Distance: {match['distance']:.4f}")
        print(f"Image: {match['image_path']}")
        print(f"Indexed item: {match['description']}")


if __name__ == "__main__":
    main()