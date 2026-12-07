import json
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from .models import EvidenceItem, Paper, PaperAnalysis
from .config import GENERATION_MODEL, OLLAMA_CHAT_URL, OLLAMA_TIMEOUT_SECONDS

ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "methodology": {"type": "array", "items": {"type": "string"}},
        "findings": {"type": "array", "items": {"type": "string"}},
        "limitations": {"type": "array", "items": {"type": "string"}},
        "evidence": {"type": "array", "items": {"type": "object", "properties": {"label": {"type": "string"},
                                                                                 "excerpt": {"type": "string"}},
                                                "required": ["label", "excerpt"]}},
    },
    "required": ["methodology", "findings", "limitations", "evidence"],
}


class OllamaError(RuntimeError): pass


def _string_list(data: dict, field_name: str) -> list[str]:
    value = data.get(field_name)
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise OllamaError(f"Invalid '{field_name}' field.")
    return value


def parse_analysis(content: str, abstract: str) -> PaperAnalysis:
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        raise OllamaError("Invalid JSON.")

    evidence = [EvidenceItem(label=item["label"], excerpt=item["excerpt"], source_location="Abstract")
                for item in data.get("evidence", []) if isinstance(item, dict) and item.get("excerpt") in abstract]

    return PaperAnalysis(methodology=_string_list(data, "methodology"), findings=_string_list(data, "findings"),
                         limitations=_string_list(data, "limitations"), evidence=evidence)


def analyze_paper(paper: Paper, research_question: str, model: str = GENERATION_MODEL) -> PaperAnalysis:
    if not paper.abstract: raise ValueError("No abstract.")
    prompt = f"""Analyze only the paper abstract below for this research question: {research_question}\nPaper title: {paper.paper_title}\nAbstract: {paper.abstract}\nReturn methodology, findings, limitations, and evidence. JSON schema: {json.dumps(ANALYSIS_SCHEMA)}"""

    payload = json.dumps(
        {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False, "format": ANALYSIS_SCHEMA,
         "options": {"temperature": 0}}).encode("utf-8")
    request = Request(OLLAMA_CHAT_URL, data=payload, headers={"Content-Type": "application/json"}, method="POST")

    try:
        with urlopen(request, timeout=OLLAMA_TIMEOUT_SECONDS) as response:
            response_data = json.load(response)
    except (socket.timeout, TimeoutError):
        raise OllamaError("Timeout.")
    except HTTPError as e:
        raise OllamaError(f"HTTP {e.code}")
    except URLError:
        raise OllamaError("Connection failed.")

    return parse_analysis(response_data["message"]["content"], paper.abstract)