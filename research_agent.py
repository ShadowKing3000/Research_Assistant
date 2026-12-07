import json
from urllib.request import Request, urlopen

from src.research_assistant.agent_tools import run_tool


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_papers",
            "description": "Search OpenAlex for research papers.",
            "parameters": {
                "type": "object",
                "required": ["query"],
                "properties": {
                    "query": {"type": "string"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_documents",
            "description": "List locally indexed papers and document IDs.",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "retrieve_evidence",
            "description": "Retrieve cited chunks from local paper evidence.",
            "parameters": {
                "type": "object",
                "required": ["question"],
                "properties": {
                    "question": {"type": "string"},
                    "document_id": {"type": "string"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "compare_papers",
            "description": "Compare indexed papers using retrieved evidence.",
            "parameters": {
                "type": "object",
                "required": ["question", "document_ids"],
                "properties": {
                    "question": {"type": "string"},
                    "document_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_report",
            "description": "Generate a cited Markdown comparison report.",
            "parameters": {
                "type": "object",
                "required": ["question", "document_ids"],
                "properties": {
                    "question": {"type": "string"},
                    "document_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
        },
    },
]


def call_model(messages: list[dict]) -> dict:
    payload = json.dumps(
        {
            "model": "llama3.2:latest",
            "messages": messages,
            "tools": TOOLS,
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
        return json.load(response)


def run_research_agent(question: str) -> str:
    messages = [
        {
            "role": "system",
            "content": """
You are a local research assistant.

Rules:
- Use only allowlisted tools.
- Retrieve evidence before factual answers.
- Cite paper title and page number.
- Call list_documents before comparing if IDs are unknown.
- Do not use outside knowledge.
- Stop after the user request is complete.
""",
        },
        {"role": "user", "content": question},
    ]

    for _ in range(4):
        response = call_model(messages)
        message = response["message"]

        messages.append(message)

        tool_calls = message.get("tool_calls", [])

        if not tool_calls:
            return message.get("content", "No final answer returned.")

        for tool_call in tool_calls:
            function = tool_call["function"]
            arguments = function["arguments"]

            if isinstance(arguments, str):
                arguments = json.loads(arguments)

            try:
                result = run_tool(
                    function["name"],
                    arguments,
                )
            except Exception as error:
                result = json.dumps({"error": str(error)})

            messages.append(
                {
                    "role": "tool",
                    "tool_name": function["name"],
                    "content": result,
                }
            )

    return "Stopped: maximum of four tool loops reached."


if __name__ == "__main__":
    question = input("Research request: ").strip()
    print(run_research_agent(question))