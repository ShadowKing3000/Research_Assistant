from src.research_assistant.research_graph import research_graph


question = input("Research question: ").strip()
document_id = input("Optional document ID: ").strip() or None

result = research_graph.invoke(
    {
        "question": question,
        "tool_name": "retrieve_evidence",
        "document_id": document_id,
        "tool_result": "",
        "step_count": 0,
        "error": None,
    },
    config={"recursion_limit": 4},
)

print(result["tool_result"])

if result["error"]:
    print(f"Error: {result['error']}")