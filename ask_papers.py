from src.research_assistant.grounded_answer import (
    retrieve_and_answer,
)


def main():
    question = input("Research question: ").strip()

    if not question:
        print("Please enter a question.")
        return

    answer, evidence = retrieve_and_answer(question)

    print("\nAnswer")
    print("=" * 60)
    print(answer["answer"])

    print("\nUncertainty")
    print(answer["uncertainty"])

    print("\nSources")

    for citation in answer["citations"]:
        index = int(citation.strip("[]")[1:]) - 1

        if 0 <= index < len(evidence):
            source = evidence[index]

            print(
                f"\n[{citation}] "
                f"{source['paper_title']}, "
                f"page {source['page_start']}"
            )


if __name__ == "__main__":
    main()