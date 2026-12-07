from src.research_assistant.research_graph import research_graph


question = input("Research request: ").strip()
document_id = input(
    "Optional document ID: "
).strip() or None

result = research_graph.invoke(
    {
        "question": question,
        "document_id": document_id,
        "evidence": [],
        "answer": "",
        "citations": [],
        "uncertainty": "",
        "error": None,
    },
    config={
        "configurable": {
            "thread_id": "research-session-1",
        }
    },
)

if result["error"]:
    print(result["error"])
else:
    print("\nAnswer")
    print("=" * 60)
    print(result["answer"])

    print("\nUncertainty")
    print(result["uncertainty"])

    print("\nSources")

    for citation in result["citations"]:
        index = int(citation.strip("[]")[1:]) - 1

        if 0 <= index < len(result["evidence"]):
            source = result["evidence"][index]

            print(
                f"{citation} "
                f"{source['paper_title']}, "
                f"page {source['page_start']}"
            )