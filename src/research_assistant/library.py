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


def _metadata_value(data, keys):
    """
    Look for metadata fields either at the top level of the JSON
    or inside common metadata containers.
    """
    if not isinstance(data, dict):
        return None

    for key in keys:
        value = data.get(key)
        if value:
            return value

    for container_key in ("metadata", "document", "paper"):
        container = data.get(container_key)
        if isinstance(container, dict):
            for key in keys:
                value = container.get(key)
                if value:
                    return value

    return None


def _chunks_from_data(data):
    """
    Support chunk files saved either as:
    - a list of chunks
    - a dict with "chunks", "items", or "records"
    """
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in ("chunks", "items", "records"):
            value = data.get(key)
            if isinstance(value, list):
                return value

    return []


def _chunk_count(path: Path) -> int:
    data = _safe_json(path)
    return len(_chunks_from_data(data))


def _title_from_chunk_file(path: Path):
    """
    Try to extract a readable paper title from the chunk JSON.
    Falls back later to the saved PDF filename if needed.
    """
    data = _safe_json(path)

    title = _metadata_value(
        data,
        [
            "paper_title",
            "title",
            "document_title",
            "pdf_filename",
            "source_pdf",
            "source_file",
        ],
    )

    if title:
        title = str(title)

        if title.lower().endswith(".pdf"):
            return Path(title).stem

        return title

    chunks = _chunks_from_data(data)

    for chunk in chunks[:5]:
        if isinstance(chunk, dict):
            chunk_title = (
                chunk.get("paper_title")
                or chunk.get("title")
                or chunk.get("document_title")
            )

            if chunk_title:
                return str(chunk_title)

    return None


def list_ingested_documents() -> list[dict]:
    """
    List documents that have been chunked and are therefore ready for RAG.

    This version checks local chunk files. If ingestion completed successfully,
    those documents should also be indexed in Chroma.
    """
    documents: dict[str, dict] = {}

    # --------------------------------------------------
    # Primary source: chunk files
    # --------------------------------------------------
    if EXTRACTED_DIR.exists():
        for chunk_path in sorted(EXTRACTED_DIR.glob("*_chunks.json")):
            document_id = chunk_path.name.split("_", 1)[0]

            # Your document IDs are 16-character SHA256 prefixes.
            if len(document_id) != 16:
                continue

            record = documents.setdefault(
                document_id,
                {
                    "document_id": document_id,
                    "paper_title": None,
                    "pdf_file": None,
                    "chunk_file": None,
                    "chunk_count": 0,
                    "uses_ocr": False,
                },
            )

            if "_with_ocr_chunks.json" in chunk_path.name:
                record["uses_ocr"] = True

            chunk_count = _chunk_count(chunk_path)

            # Prefer the chunk file with more chunks as the representative file.
            if chunk_count >= record["chunk_count"]:
                record["chunk_count"] = chunk_count
                record["chunk_file"] = str(
                    chunk_path.relative_to(PROJECT_ROOT)
                )

            if record["paper_title"] is None:
                record["paper_title"] = _title_from_chunk_file(chunk_path)

    # --------------------------------------------------
    # Secondary source: saved PDF filenames
    # --------------------------------------------------
    if PDF_DIR.exists():
        for pdf_path in sorted(PDF_DIR.glob("*.*")):
            if not pdf_path.is_file():
                continue

            document_id = pdf_path.name.split("_", 1)[0]

            if len(document_id) != 16:
                continue

            record = documents.get(document_id)

            # If there is no chunk file, do not list it as fully ingested.
            if record is None:
                continue

            record["pdf_file"] = pdf_path.name

            if record["paper_title"] is None:
                original_name = (
                    pdf_path.name.split("_", 1)[1]
                    if "_" in pdf_path.name
                    else pdf_path.name
                )
                record["paper_title"] = Path(original_name).stem

    # --------------------------------------------------
    # Final cleanup
    # --------------------------------------------------
    result = []

    for record in documents.values():
        if not record.get("chunk_file"):
            continue

        if not record.get("paper_title"):
            record["paper_title"] = (
                record.get("pdf_file")
                or record["document_id"]
            )

        result.append(record)

    return sorted(
        result,
        key=lambda item: item["paper_title"].lower(),
    )