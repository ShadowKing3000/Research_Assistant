# 🧠 Research Assistant: System Architecture

This document visually explains how the Research Assistant processes complex academic papers and retrieves grounded evidence using local LLMs.

## 1. The Ingestion Pipeline

When a PDF is uploaded, it goes through a multi-stage deterministic pipeline to ensure high-quality text extraction without losing context.

```mermaid
flowchart LR
    subgraph Upload
    A[PDF Upload] --> B[SHA256 Hash ID]
    end
    
    subgraph Extraction
    B --> C{PyMuPDF Native}
    C --> D{Page Text < 300 chars?}
    D -- Yes --> E[Selective Tesseract OCR]
    D -- No --> F[Keep Native Text]
    E --> G[Merge OCR + Native]
    end
    
    subgraph Chunking
    G --> H[Page-Aware Splitting]
    H --> I[350 words / 60 overlap]
    end
    
    subgraph Indexing
    I --> J[Nomic-Embed-Text]
    J --> K[(Chroma Vector DB)]
    end
```

**Key Design Choice:** We never mix CLIP image embeddings and text embeddings in the same Chroma collection. Visuals are stored in a separate metadata index to prevent vector space contamination.

---

## 2. The RAG Retrieval & Answer Graph

We use **LangGraph** to enforce a strict, deterministic retrieval process. The LLM is never allowed to "guess" citations.

```mermaid
stateDiagram-v2
    [*] --> RetrieveEvidence: User Question + Doc ID
    RetrieveEvidence --> ValidateContext: Top-3 Chunks
    ValidateContext --> GenerateAnswer: Context is relevant
    ValidateContext --> ReturnUncertainty: Context is missing/irrelevant
    GenerateAnswer --> FormatCitations: Map claims to chunks
    FormatCitations --> [*]: Final Grounded Answer
    ReturnUncertainty --> [*]: "I don't know"
```

### How Citations are Validated
1. The retriever fetches chunks containing `document_id`, `page_number`, and `chunk_text`.
2. The local LLM (`llama3.2`) is prompted to answer **only** using the provided context.
3. The LLM must output bracketed citations (e.g., `[E1]`, `[E2]`).
4. The Python backend maps `[E1]` back to the exact page number and paper title from the vector database metadata before rendering it in the UI.

---

## 3. Visual Evidence Search

For pages that are mostly diagrams, charts, or complex tables, text extraction fails. We use a secondary visual pipeline:

```mermaid
graph TD
    A[PDF Page] --> B[Render to Image]
    B --> C[CLIP Embedding]
    C --> D[(Visual Vector DB)]
    E[User Query: 'Benchmark Table'] --> F[CLIP Text Embedding]
    F --> G[Cosine Similarity Search]
    D --> G
    G --> H[Return Page Image]
```

---

## 4. Paper Comparison Engine

When comparing two papers, the system performs isolated retrievals to prevent cross-contamination of evidence.

```mermaid
sequenceDiagram
    participant User
    participant System
    participant VectorDB
    participant LLM

    User->>System: Compare Paper A and Paper B on "Methodology"
    System->>VectorDB: Retrieve Top-3 chunks for Paper A
    VectorDB-->>System: Evidence A
    System->>VectorDB: Retrieve Top-3 chunks for Paper B
    VectorDB-->>System: Evidence B
    System->>LLM: Synthesize differences using Evidence A & B
    LLM-->>User: Structured Comparison (Agreements, Differences, Limitations)
```