from typing_extensions import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from .grounded_answer import answer_question
from .retrieval import retrieve_text_evidence


class ResearchState(TypedDict):
    question: str
    evidence: list[dict]
    answer: str
    citations: list[str]
    uncertainty: str
    error: str | None
    document_id: str | None


def retrieve_node(state: ResearchState) -> dict:
    evidence = retrieve_text_evidence(
        state["question"],
        result_count=3,
        document_id=state["document_id"],
    )

    if not evidence:
        return {
            "evidence": [],
            "error": "No indexed evidence was found.",
        }

    return {
        "evidence": evidence,
        "error": None,
    }


def answer_node(state: ResearchState) -> dict:
    if state["error"]:
        return {}

    result = answer_question(
        state["question"],
        state["evidence"],
    )

    return {
        "answer": result["answer"],
        "citations": result["citations"],
        "uncertainty": result["uncertainty"],
    }


builder = StateGraph(ResearchState)

builder.add_node("retrieve", retrieve_node)
builder.add_node("answer", answer_node)

builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "answer")
builder.add_edge("answer", END)

research_graph = builder.compile(
    checkpointer=MemorySaver()
)