import base64
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


OLLAMA_CHAT_URL = "http://127.0.0.1:11434/api/chat"
VISION_MODEL = "gemma4"


class VisionError(RuntimeError):
    pass


def describe_visual_page(
    image_path: Path,
    research_question: str,
    model: str = VISION_MODEL,
) -> str:
    image_base64 = base64.b64encode(
        image_path.read_bytes()
    ).decode("utf-8")

    prompt = f"""
Analyze this rendered page from a research paper.

Research question:
{research_question}

Describe only what is visible on the page.

If the page contains a table:
- identify its title;
- explain columns and rows;
- transcribe only clearly legible values;
- state when a value is uncertain.

If the page contains a graph:
- identify title, axes, legend, and visible trend;
- do not invent values not visible on the graph.

If the page contains a diagram:
- identify visible components and connections.

Do not use outside knowledge.
Do not claim the image proves more than it visibly shows.
"""

    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                    "images": [image_base64],
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0,
            },
        }
    ).encode("utf-8")

    request = Request(
        OLLAMA_CHAT_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=180) as response:
            response_data = json.load(response)
    except HTTPError as error:
        details = error.read().decode("utf-8")
        raise VisionError(
            f"Vision request failed: HTTP {error.code} - {details}"
        ) from error
    except URLError as error:
        raise VisionError(
            "Could not connect to local Ollama."
        ) from error

    try:
        return response_data["message"]["content"]
    except (KeyError, TypeError) as error:
        raise VisionError(
            "Ollama returned an unexpected vision response."
        ) from error