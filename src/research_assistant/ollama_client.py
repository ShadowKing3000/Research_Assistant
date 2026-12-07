import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .models import EvidenceItem, Paper, PaperAnalysis


OLLAMA_CHAT_URL = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "llama3.2:latest"

ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "methodology": {
            "type": "array",
            "items": {"type": "string"},
        },
        "findings": {
            "type": "array",
            "items": {"type": "string"},
        },
        "limitations": {
            "type": "array",
            "items": {"type": "string"},
        },
        "evidence": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "label": {"type": "string"},
                    "excerpt": {"type": "string"},
                },
                "required": ["label", "excerpt"],
            },
        },
    },
    "required": ["methodology", "findings", "limitations", "evidence"],
}


class OllamaError(RuntimeError):
    """Raised when the local Ollama service cannot return usable analysis."""


def _string_list(data: dict, field_name: str) -> list[str]:
    value = data.get(field_name)

    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise OllamaError(f"The model returned an invalid '{field_name}' field.")

    return value


def parse_analysis(content: str, abstract: str) -> PaperAnalysis:
    try:
        data = json.loads(content)
    except json.JSONDecodeError as error:
        raise OllamaError("The model response was not valid JSON.") from error

    if not isinstance(data, dict):
        raise OllamaError("The model response must be a JSON object.")

    evidence = []
    for item in data.get("evidence", []):
        if not isinstance(item, dict):
            continue

        label = item.get("label")
        excerpt = item.get("excerpt")

        if (
            isinstance(label, str)
            and isinstance(excerpt, str)
            and excerpt in abstract
        ):
            evidence.append(
                EvidenceItem(
                    label=label,
                    excerpt=excerpt,
                    source_location="Abstract",
                )
            )

    return PaperAnalysis(
        methodology=_string_list(data, "methodology"),
        findings=_string_list(data, "findings"),
        limitations=_string_list(data, "limitations"),
        evidence=evidence,
    )


def analyze_paper(
    paper: Paper,
    research_question: str,
    model: str = DEFAULT_MODEL,
) -> PaperAnalysis:
    if not paper.abstract:
        raise ValueError("This paper has no abstract to analyze.")

    prompt = f"""Analyze only the paper abstract below for this research question:
{research_question}

Paper title: {paper.paper_title}
Abstract: {paper.abstract}

Return methodology, findings, limitations, and evidence.
Use an empty list when the abstract does not provide the information.
Do not use outside knowledge. Every evidence excerpt must be copied exactly from the abstract.
JSON schema: {json.dumps(ANALYSIS_SCHEMA)}
"""

    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "format": ANALYSIS_SCHEMA,
            "options": {"temperature": 0},
        }
    ).encode("utf-8")

    request = Request(
        OLLAMA_CHAT_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            response_data = json.load(response)
    except HTTPError as error:
        raise OllamaError(f"Ollama returned HTTP {error.code}.") from error
    except URLError as error:
        raise OllamaError("Could not connect to the local Ollama service.") from error

    try:
        content = response_data["message"]["content"]
    except (KeyError, TypeError) as error:
        raise OllamaError("Ollama returned an unexpected response shape.") from error

    return parse_analysis(content, paper.abstract)
