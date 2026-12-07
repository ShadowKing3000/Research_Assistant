import json
import socket
import urllib.error
from urllib.request import Request, urlopen
from .retrieval import retrieve_text_evidence
from .config import GENERATION_MODEL, OLLAMA_CHAT_URL, OLLAMA_TIMEOUT_SECONDS
import re

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "citations": {"type": "array", "items": {"type": "string"}},
        "uncertainty": {"type": "string"},
    },
    "required": ["answer", "citations", "uncertainty"],
}

MAX_CHARS_PER_CHUNK = 1500


def answer_question(question: str, evidence: list[dict]) -> dict:
    sources = []
    for number, item in enumerate(evidence, start=1):
        text = item.get("text", "")
        if len(text) > MAX_CHARS_PER_CHUNK:
            text = text[:MAX_CHARS_PER_CHUNK] + "... [truncated]"
        sources.append(f"[E{number}] Paper: {item['paper_title']}, Page: {item['page_start']}\nText: {text}")

    prompt = f"""Answer the question using ONLY the provided evidence chunks.
Question: {question}

Instructions:
1. Synthesize a clear, detailed answer based strictly on the text in the chunks.
2. Cite the chunks using [E1], [E2], etc. at the end of relevant sentences.
3. If the provided chunks DO NOT contain the answer, you MUST write a complete, polite sentence in the "answer" field explaining that the provided documents do not contain the requested information. DO NOT output the word "None" or leave the answer blank.
4. In the "uncertainty" field, briefly explain what specific information is missing. If the answer is fully supported, write "None".

Evidence:
{chr(10).join(sources)}
"""

    payload = json.dumps({
        "model": GENERATION_MODEL,
        "messages": [
            # System message prevents the model from taking shortcuts
            {"role": "system",
             "content": "You are a helpful research assistant. Never output 'None' as an answer; always use full conversational sentences."},
            {"role": "user", "content": prompt}
        ],
        "stream": False,
        "format": ANSWER_SCHEMA,
        "options": {"temperature": 0.1},
    }).encode("utf-8")

    request = Request(OLLAMA_CHAT_URL, data=payload, headers={"Content-Type": "application/json"}, method="POST")

    try:
        with urlopen(request, timeout=OLLAMA_TIMEOUT_SECONDS) as response:
            data = json.load(response)
    except (socket.timeout, TimeoutError, urllib.error.URLError) as error:
        return {"answer": "The local model took too long to process the evidence.", "citations": [],
                "uncertainty": f"Timeout error: {error}"}

    result = json.loads(data["message"]["content"])

    # Python fallback: Catch the literal string "None" or empty answers
    if result.get("answer", "").strip().lower() in ["none", "null", ""]:
        result["answer"] = "The provided documents do not contain the information needed to answer this question."

    allowed = {f"E{number}" for number in range(1, len(evidence) + 1)}

    inline_citations = [c.strip("[]") for c in re.findall(r"\[E\d+\]", result.get("answer", ""))]
    declared_citations = [c.strip("[]") for c in result.get("citations", [])]

    result["citations"] = [f"[{c}]" for c in dict.fromkeys(declared_citations + inline_citations) if c in allowed]
    return result


def retrieve_and_answer(question: str, document_id: str | None = None) -> tuple[dict, list[dict]]:
    evidence = retrieve_text_evidence(question, document_id=document_id)
    if not evidence:
        return ({"answer": "No indexed evidence was found for this query.", "citations": [],
                 "uncertainty": "No retrieval results."}, [])
    return answer_question(question, evidence), evidence