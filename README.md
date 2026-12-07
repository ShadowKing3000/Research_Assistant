# 🔬 Research Assistant

A local, open-source Retrieval-Augmented Generation (RAG) system designed specifically for analyzing complex research papers. It ingests PDFs, extracts text and visuals, and allows you to ask grounded questions, compare methodologies, and generate reports—all running locally via Ollama.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-red.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent-green.svg)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-orange.svg)

## ✨ Features
- **Native + Selective OCR Extraction**: Uses PyMuPDF for standard text, falling back to Tesseract OCR only for sparse/image-heavy pages.
- **Page-Aware Chunking**: Preserves document structure, page numbers, and section headings.
- **Local Vector Database**: Uses ChromaDB with `nomic-embed-text` embeddings.
- **Grounded Answers**: LLM answers strictly from retrieved evidence with explicit citations and uncertainty flags.
- **Docker-Ready**: Fully containerized with isolated Ollama and Streamlit services.

## 🏗️ Architecture Pipeline
```mermaid
graph TD
    A[Upload PDF] --> B[Native PyMuPDF Extraction]
    B --> C{Sparse Pages?}
    C -->|Yes| D[Selective Tesseract OCR]
    C -->|No| E[Page-Aware Chunking]
    D --> E
    E --> F[nomic-embed-text]
    F --> G[(ChromaDB Vector Store)]
    H[User Question] --> I[Filtered Retrieval by Doc ID]
    G --> I
    I --> J[llama3.2 Local LLM]
    J --> K[Grounded Answer + Citations]