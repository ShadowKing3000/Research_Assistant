import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from compare_rag import compare

from .openalex import search_openalex
from .retrieval import retrieve_text_evidence
from .vector_store import get_collection


REPORTS_DIRECTORY = Path("reports")


def search_papers_tool(query: str) -> str:
    papers = search_openalex(query, limit=5)
    return json.dumps(
        [asdict(paper) for paper in papers],
        ensure_ascii=False,
    )


def list_documents_tool() -> str:
    collection = get_collection()
    results = collection.get(include=["metadatas"])

    documents = {}

    for metadata in results["metadatas"]:
        documents[metadata["document_id"]] = metadata["paper_title"]

    return json.dumps(documents, ensure_ascii=False)


def retrieve_evidence_tool(
    question: str,
    document_id: str | None = None,
) -> str:
    results = retrieve_text_evidence(
        question,
        result_count=3,
        document_id=document_id,
    )

    return json.dumps(results, ensure_ascii=False)


def compare_papers_tool(
    question: str,
    document_ids: list[str],
) -> str:
    comparison, evidence = compare(question, document_ids)

    return json.dumps(
        {
            "comparison": comparison,
            "sources": [
                {
                    "paper_title": item["paper_title"],
                    "page": item["page_start"],
                    "content_type": item["content_type"],
                }
                for item in evidence
            ],
        },
        ensure_ascii=False,
    )


def generate_report_tool(
    question: str,
    document_ids: list[str],
) -> str:
    comparison, evidence = compare(question, document_ids)

    REPORTS_DIRECTORY.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = REPORTS_DIRECTORY / f"{timestamp}_agent_report.md"

    sources = "\n".join(
        (
            f"- {item['paper_title']}, "
            f"page {item['page_start']} "
            f"({item['content_type']})"
        )
        for item in evidence
    )

    report = f"""# Research Report

## Question

{question}

## Comparison

{comparison["comparison"]}

## Agreements

""" + "\n".join(
        f"- {item}" for item in comparison["agreements"]
    ) + f"""

## Differences

""" + "\n".join(
        f"- {item}" for item in comparison["differences"]
    ) + f"""

## Limitations

""" + "\n".join(
        f"- {item}" for item in comparison["limitations"]
    ) + f"""

## Retrieved sources

{sources}
"""

    report_path.write_text(report, encoding="utf-8")

    return json.dumps(
        {"report_path": str(report_path)},
        ensure_ascii=False,
    )


TOOLS = {
    "search_papers": search_papers_tool,
    "list_documents": list_documents_tool,
    "retrieve_evidence": retrieve_evidence_tool,
    "compare_papers": compare_papers_tool,
    "generate_report": generate_report_tool,
}


def run_tool(name: str, arguments: dict) -> str:
    if name not in TOOLS:
        raise ValueError(f"Tool is not allowed: {name}")

    return TOOLS[name](**arguments)