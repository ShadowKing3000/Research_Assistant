import json
from urllib.request import Request, urlopen

from .retrieval import retrieve_text_evidence
import re

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "citations": {
            "type": "array",
            "items": {"type": "string"},
        },
        "uncertainty": {"type": "string"},
    },
    "required": ["answer", "citations", "uncertainty"],
}


def answer_question(
    question: str,
    evidence: list[dict],
) -> dict:
    sources = []

    for number, item in enumerate(evidence, start=1):
        sources.append(
            f"[E{number}] {item['paper_title']}, "
            f"page {item['page_start']}\n"
            f"{item['text']}"
        )

    prompt = f"""
Answer this question using only the evidence below.

Question:
{question}

Rules:
- Do not use outside knowledge.
- Cite every factual claim using [E1], [E2], and so on.
- If evidence is missing, say so.
- Put every used evidence ID in the citations list.

Evidence:
{chr(10).join(sources)}
"""

    payload = json.dumps(
        {
            "model": "llama3.2:latest",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "format": ANSWER_SCHEMA,
            "options": {"temperature": 0},
        }
    ).encode("utf-8")

    request = Request(
        "http://127.0.0.1:11434/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=180) as response:
        data = json.load(response)

    result = json.loads(data["message"]["content"])
    allowed = {
        f"E{number}"
        for number in range(1, len(evidence) + 1)
    }

    inline_citations = [
        citation.strip("[]")
        for citation in re.findall(
            r"\[E\d+\]",
            result["answer"],
        )
    ]

    declared_citations = [
        citation.strip("[]")
        for citation in result.get("citations", [])
    ]

    result["citations"] = [
        f"[{citation}]"
        for citation in dict.fromkeys(
            declared_citations + inline_citations
        )
        if citation in allowed
    ]

    allowed_citations = {
        f"E{number}"
        for number in range(1, len(evidence) + 1)
    }

    result["citations"] = [
        citation
        for citation in result["citations"]
        if citation.strip("[]") in allowed_citations
    ]

    return result


def retrieve_and_answer(question: str) -> tuple[dict, list[dict]]:
    evidence = retrieve_text_evidence(question)

    if not evidence:
        return (
            {
                "answer": "No indexed evidence was found.",
                "citations": [],
                "uncertainty": "No retrieval results.",
            },
            [],
        )

    return answer_question(question, evidence), evidence