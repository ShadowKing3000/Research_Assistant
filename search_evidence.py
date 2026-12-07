from src.research_assistant.retrieval import (
    retrieve_text_evidence,
)


def main():
    question = input("Research question: ").strip()

    if not question:
        print("Please enter a question.")
        return

    evidence = retrieve_text_evidence(question)

    if not evidence:
        print("No indexed evidence was found.")
        return

    for number, item in enumerate(evidence, start=1):
        print("\n" + "=" * 60)
        print(f"{number}. {item['paper_title']}")
        print(
            f"Pages: {item['page_start']}"
            f"-{item['page_end']}"
        )
        print(f"Section: {item['section_heading']}")
        print(f"Type: {item['content_type']}")
        print(f"Distance: {item['distance']:.4f}")
        print("\nEvidence:")
        print(item["text"])


if __name__ == "__main__":
    main()