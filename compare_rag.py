import json
from urllib.request import Request, urlopen

from src.research_assistant.retrieval import retrieve_text_evidence


SCHEMA = {
    "type": "object",
    "properties": {
        "comparison": {"type": "string"},
        "agreements": {
            "type": "array",
            "items": {"type": "string"},
        },
        "differences": {
            "type": "array",
            "items": {"type": "string"},
        },
        "limitations": {
            "type": "array",
            "items": {"type": "string"},
        },
        "citations": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": [
        "comparison",
        "agreements",
        "differences",
        "limitations",
        "citations",
    ],
}


def compare(question: str, document_ids: list[str]) -> tuple[dict, list[dict]]:
    evidence = []

    for document_id in document_ids:
        evidence.extend(
            retrieve_text_evidence(
                question,
                result_count=1,
                document_id=document_id,
            )
        )

    if not evidence:
        return {"comparison": "No evidence found."}, []

    source_text = []

    for number, item in enumerate(evidence, start=1):
        source_text.append(
            f"[E{number}] {item['paper_title']}, "
            f"page {item['page_start']}\n"
            f"{item['text'][:1200]}"
        )

    prompt = f"""
Compare the papers only using the evidence below.

Question:
{question}

Rules:
- Do not use outside knowledge.
- Separate agreements, differences, and limitations.
- Cite factual claims using [E1], [E2], and so on.
- Mention missing evidence instead of guessing.
- Add every used evidence ID to citations.

Evidence:
{chr(10).join(source_text)}
"""

    payload = json.dumps(
        {
            "model": "llama3.2:latest",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "format": SCHEMA,
            "stream": False,
            "options": {"temperature": 0},
        }
    ).encode("utf-8")

    request = Request(
        "http://127.0.0.1:11434/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=300) as response:
        result = json.load(response)

    comparison = json.loads(result["message"]["content"])

    return comparison, evidence


def show_list(title: str, items: list[str]):
    print(f"\n{title}")

    for item in items:
        print(f"- {item}")


def main():
    question = input("Comparison question: ").strip()

    raw_ids = input(
        "Document IDs, separated by commas: "
    ).strip()

    document_ids = [
        item.strip()
        for item in raw_ids.split(",")
        if item.strip()
    ]

    if len(document_ids) < 2:
        print("Enter at least two document IDs.")
        return

    result, evidence = compare(question, document_ids)

    print("\nComparison")
    print("=" * 60)
    print(result["comparison"])

    show_list("Agreements", result["agreements"])
    show_list("Differences", result["differences"])
    show_list("Limitations", result["limitations"])

    print("\nSources")

    for citation in result["citations"]:
        index = int(citation.strip("[]")[1:]) - 1

        if 0 <= index < len(evidence):
            source = evidence[index]

            print(
                f"[{citation}] {source['paper_title']}, "
                f"page {source['page_start']}"
            )


if __name__ == "__main__":
    main()