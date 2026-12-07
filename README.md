# 🔬 Research Assistant

A local, open-source **Retrieval-Augmented Generation (RAG)** system for analyzing research papers. Upload PDFs, ask grounded questions with page-level citations, compare multiple papers, search visual evidence, and download reports — all running locally through Ollama. No API keys, no cloud costs, no data leaving your machine.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-red.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-Workflow-green.svg)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-orange.svg)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-purple.svg)

📖 **Visual methodology documentation:** [shadowking3000.github.io/Research_Assistant](https://shadowking3000.github.io/Research_Assistant/)

---

## ✨ Features

| Feature | Description |
|---|---|
| 📤 **PDF Ingestion** | One-click upload → extract → chunk → embed → index |
| 🔍 **Selective OCR** | Optional Tesseract OCR only for sparse/image-heavy pages |
| 📚 **Document Library** | Lists every ingested paper with its Document ID |
| 💬 **Grounded Q&A** | Answers strictly from retrieved evidence with `[E1]`-style citations |
| ⚖️ **Paper Comparison** | Agreements, differences, and limitations across selected papers |
| 🖼️ **Visual Search** | CLIP-based retrieval of tables, figures, and diagrams |
| 📄 **Reports** | Preview and download generated Markdown reports |
| 🐳 **Docker Ready** | Containerized app + Ollama with persistent volumes |

---

## 🏗️ Architecture

```mermaid
graph TD
    A[Upload PDF] --> B[SHA-256 Document ID]
    B --> C[Native PyMuPDF Extraction]
    C --> D{Sparse page?}
    D -->|Yes| E[Selective Tesseract OCR]
    D -->|No| F[Page-Aware Chunking]
    E --> F
    F --> G[nomic-embed-text Embeddings]
    G --> H[(ChromaDB Vector Store)]

    I[User Question] --> J[Embed Query]
    J --> K[Filtered Retrieval by Document ID]
    H --> K
    K --> L[Truncate Evidence]
    L --> M[llama3.2 Local LLM]
    M --> N[Answer + Citations + Uncertainty]
```

---

## 📋 Prerequisites

Before you begin, install:

1. **Python 3.11 or newer** → [python.org/downloads](https://www.python.org/downloads/)
   - ⚠️ On Windows, check **"Add Python to PATH"** during installation.
2. **Git** → [git-scm.com/downloads](https://git-scm.com/downloads)
3. **Ollama** → [ollama.com/download](https://ollama.com/download)
4. *(Optional)* **Tesseract OCR** — only needed if you want OCR for scanned papers.
   - Windows: [UB-Mannheim installer](https://github.com/UB-Mannheim/tesseract/wiki)
   - macOS: `brew install tesseract`
   - Ubuntu/Debian: `sudo apt install tesseract-ocr`
5. *(Optional)* **Docker Desktop** — only if you prefer the containerized setup.

**Hardware recommendation:** 8 GB RAM minimum, 16 GB recommended. A GPU is not required; `llama3.2` runs on CPU.

---

## 🚀 Run Locally (Step by Step)

### Step 1 — Clone the repository

```bash
git clone https://github.com/ShadowKing3000/Research_Assistant.git
cd Research_Assistant
```

> If your path contains spaces (e.g. on Windows), wrap it in quotes:
> ```powershell
> cd "C:\My Projects\Research_Assistant"
> ```

---

### Step 2 — Create a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

You should now see `(.venv)` at the start of your terminal prompt.

---

### Step 3 — Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

<details>
<summary><b>Don't have a requirements.txt? Click here.</b></summary>

Create a file named `requirements.txt` in the project root with:

```text
streamlit
pymupdf
chromadb
langgraph
langchain-core
requests
pillow
pytesseract
```

Then run `pip install -r requirements.txt` again.

For **visual search** (CLIP), additionally install:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install open_clip_torch
```
</details>

---

### Step 4 — Start Ollama and pull the models

Make sure the Ollama application is **running** in the background, then:

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

Verify both models are available:

```bash
ollama list
```

You should see:
```text
NAME                       ID              SIZE
llama3.2:latest            ...             2.0 GB
nomic-embed-text:latest    ...             274 MB
```

Confirm the Ollama server is reachable:
```bash
curl http://127.0.0.1:11434/api/tags
```

> ⚠️ **Important:** `llama3.2` is a *generation* model and **cannot** create embeddings. `nomic-embed-text` is a *embedding* model. Both are required — using the wrong one causes `HTTP 500: this model does not support embeddings`.

---

### Step 5 — Create the data folders

The app creates these automatically, but you can pre-create them:

**Windows (PowerShell):**
```powershell
mkdir data\pdfs, data\extracted_text, data\vector_db, data\page_images, reports -Force
```

**macOS / Linux:**
```bash
mkdir -p data/{pdfs,extracted_text,vector_db,page_images} reports
```

---

### Step 6 — Launch the app

```bash
streamlit run streamlit_app.py
```

Your browser will open automatically at:

```text
http://localhost:8501
```

If it doesn't, open that URL manually.

---

## 📖 How to Use the App

### 1️⃣ Upload paper tab
1. Click **Browse files** and select a research-paper PDF.
2. Leave **"Use OCR"** *unchecked* for normal digital PDFs (much faster).
3. Check **"Use OCR"** only for scanned papers or figure/table-heavy documents.
4. Click **Ingest and index paper**.
5. Wait for the success message and note the **Document ID**.
6. Expand **Pipeline logs** if you want to inspect each stage.

> ⏱️ First-time ingestion of a large paper may take a few minutes while embeddings are generated on CPU.

### 2️⃣ Library tab
- See every ingested paper with its **Document ID**, chunk count, and OCR status.
- Click **Refresh library** after new uploads.

### 3️⃣ Ask assistant tab
1. Type your research question.
2. **Select your paper** in the **Document filter** dropdown.
   > 🔴 This is important. Leaving it on *"All indexed papers"* may retrieve chunks from unrelated papers and produce unhelpful answers.
3. Click **Retrieve and answer**.
4. Read the **Answer**, **Uncertainty**, and **Sources** sections.
5. Expand **Retrieved evidence** to see exactly what text the LLM was given.

### 4️⃣ Compare papers tab
1. Enter a comparison question.
2. Select **at least two** papers from the multiselect.
3. Click **Compare papers** to get agreements, differences, and limitations.

### 5️⃣ Visual evidence tab
- Search for things like `benchmark results table` or `architecture diagram`.
- Requires CLIP dependencies and a built visual index (optional feature).

### 6️⃣ Reports tab
- Preview and download any generated Markdown reports from the `reports/` folder.

---

## 🐳 Run with Docker (Alternative)

If you'd rather not install Python dependencies manually:

### Step 1 — Create your `.env` file

**Windows:**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

Or create `.env` manually with:
```env
APP_PORT=8501
OLLAMA_PORT=11434
OLLAMA_BASE_URL=http://ollama:11434
EMBEDDING_MODEL=nomic-embed-text
GENERATION_MODEL=llama3.2:latest
OLLAMA_TIMEOUT_SECONDS=300
```

### Step 2 — Start Ollama

```bash
docker compose up -d ollama
```

### Step 3 — Pull models into the container

```bash
docker compose --profile init run --rm model-init
```

### Step 4 — Start the app

```bash
docker compose up -d app
```

### Step 5 — Verify

```bash
docker compose ps
docker compose logs -f app
```

Open **http://localhost:8501**.

Confirm the app can reach Ollama:
```bash
docker compose exec app curl -s http://ollama:11434/api/tags
```

### Stopping

```bash
docker compose down
```

Your PDFs, chunks, vector database, and reports persist in `./data` and `./reports`. Downloaded models persist in the `ollama_models` Docker volume.

> ⚠️ Only run `docker compose down -v` if you deliberately want to **delete downloaded models**.

---

## ⚙️ Configuration

All settings are read from environment variables (see `src/research_assistant/config.py`):

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama server address. Use `http://ollama:11434` in Docker. |
| `GENERATION_MODEL` | `llama3.2:latest` | Model used for answers and comparisons. |
| `EMBEDDING_MODEL` | `nomic-embed-text` | Model used for vector embeddings. |
| `OLLAMA_TIMEOUT_SECONDS` | `300` | Max wait time for a local model response. |

---

## 📂 Project Structure

```text
Research_Assistant/
├── streamlit_app.py              # Main Streamlit UI (entry point)
├── ingest_pdf.py                 # CLI: native PDF text extraction
├── selective_ocr.py              # CLI: OCR for sparse pages
├── chunk_document.py             # CLI: page-aware chunking
├── index_chunks.py               # CLI: embeddings + ChromaDB indexing
├── compare_rag.py                # Multi-paper comparison logic
├── search_visuals.py             # CLIP-based visual page search
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── docs/                         # GitHub Pages methodology site
│   ├── index.html
│   └── .nojekyll
├── src/research_assistant/
│   ├── config.py                 # Env-based configuration
│   ├── models.py                 # Dataclasses (Paper, EvidenceItem, ...)
│   ├── pdf_ingest.py             # PyMuPDF extraction helpers
│   ├── chunking.py               # Chunk creation + saving
│   ├── embeddings.py             # Ollama embedding client
│   ├── vector_store.py           # ChromaDB integration
│   ├── retrieval.py              # Top-K filtered retrieval
│   ├── grounded_answer.py        # Citation-validated answer generation
│   ├── ollama_client.py          # Structured paper analysis
│   ├── research_graph.py         # LangGraph RAG workflow
│   ├── library.py                # Lists ingested documents
│   └── ui_ingestion.py           # Pipeline orchestrator for the UI
├── data/                         # Gitignored — local storage
│   ├── pdfs/
│   ├── extracted_text/
│   ├── vector_db/
│   └── page_images/
└── reports/                      # Generated Markdown reports
```

---

## 🛠️ Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `HTTP 500: this model does not support embeddings` | Using `llama3.2` for embeddings | Run `ollama pull nomic-embed-text` and set `EMBEDDING_MODEL=nomic-embed-text` |
| `Could not connect to the local Ollama service` | Ollama isn't running | Start the Ollama app, then check `curl http://127.0.0.1:11434/api/tags` |
| Ingestion hangs for 10+ minutes | OCR enabled on a large PDF | Uncheck **Use OCR** and retry |
| `the following arguments are required` | Script called with wrong input style | `ingest_pdf.py` / `selective_ocr.py` use CLI args; `chunk_document.py` / `index_chunks.py` read from stdin |
| Answer says *"documents do not contain the information"* | Wrong paper retrieved | Set the **Document filter** dropdown to your specific paper |
| Answer is very slow | Too much context for a small model | Retrieval is capped at 3 chunks × 1500 chars; ask a more specific question |
| `Checkpointer requires ... thread_id` | Missing LangGraph config | Ensure `research_graph.invoke(..., config={"configurable": {"thread_id": ...}})` |
| `ModuleNotFoundError: src` | Running from wrong directory | Run `streamlit run streamlit_app.py` from the project root |
| Visual tab errors | CLIP dependencies missing | `pip install torch torchvision open_clip_torch` |
| Port 8501 already in use | Another Streamlit instance | `streamlit run streamlit_app.py --server.port 8502` |

### Resetting the index

To start completely fresh, stop the app and delete the vector store:

**Windows:**
```powershell
Remove-Item -Recurse -Force data\vector_db
```

**macOS / Linux:**
```bash
rm -rf data/vector_db
```

Then re-ingest your PDFs.

---

## 🧪 Running Tests

```bash
python -m unittest discover -s Tests
```

---

## 🗺️ Roadmap

- [x] Native PDF extraction with page metadata
- [x] Selective OCR for sparse pages
- [x] Page-aware chunking + ChromaDB indexing
- [x] Grounded answers with validated citations
- [x] Document library and filter dropdowns
- [x] Multi-paper comparison
- [x] Docker deployment
- [x] GitHub Pages methodology site
- [ ] Full CLIP visual index build pipeline
- [ ] Vision-model figure descriptions
- [ ] Automated report generation from the UI
- [ ] Evaluation harness for retrieval quality

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "Add my feature"`
4. Push: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

This project is open source. Add a `LICENSE` file (e.g. MIT) to specify terms.

---

## 🙏 Acknowledgements

Built with [Streamlit](https://streamlit.io/), [Ollama](https://ollama.com/), [ChromaDB](https://www.trychroma.com/), [LangGraph](https://langchain-ai.github.io/langgraph/), and [PyMuPDF](https://pymupdf.readthedocs.io/).