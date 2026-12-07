from __future__ import annotations
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = PROJECT_ROOT / "data" / "pdfs"
EXTRACTED_DIR = PROJECT_ROOT / "data" / "extracted_text"


def _safe_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def list_ingested_documents() -> list[dict]:
    documents = {}
    if EXTRACTED_DIR.exists():
        for chunk_path in sorted(EXTRACTED_DIR.glob("*_chunks.json")):
            doc_id = chunk_path.name.split("_", 1)[0]
            if len(doc_id) != 16: continue

            data = _safe_json(chunk_path)
            title = None
            if isinstance(data, dict):
                title = data.get("paper_title") or data.get("metadata", {}).get("paper_title")

            documents[doc_id] = {
                "document_id": doc_id,
                "paper_title": title or doc_id,
                "chunk_count": len(data.get("chunks", [])) if isinstance(data, dict) else 0,
                "uses_ocr": "_with_ocr" in chunk_path.name
            }

    if PDF_DIR.exists():
        for pdf_path in sorted(PDF_DIR.glob("*.pdf")):
            doc_id = pdf_path.name.split("_", 1)[0]
            if doc_id in documents and documents[doc_id]["paper_title"] == doc_id:
                documents[doc_id]["paper_title"] = pdf_path.name.split("_", 1)[1].replace(".pdf", "")

    return sorted(documents.values(), key=lambda x: x["paper_title"].lower())