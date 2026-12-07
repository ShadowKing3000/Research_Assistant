# Research Assistant

A learning project for building a general research assistant in Python, including RAG.

Current capabilities:

- Search scholarly papers through OpenAlex
- Inspect paper metadata and abstracts
- Extract traceable keyword-matched evidence from abstracts
- Analyze abstracts locally with Ollama and Llama 3.2 structured outputs

## Run

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

Ollama must be running locally and have `llama3.2:latest` installed.

## Development

Run the automated tests with:

```powershell
python -m unittest discover -s Tests
```

API keys and local environments are intentionally excluded from Git.
