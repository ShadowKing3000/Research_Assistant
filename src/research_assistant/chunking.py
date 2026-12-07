import json
import re
from pathlib import Path


def normalize_text(text: str) -> str:
    text = text.replace("-\n", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def preferred_page_text(page: dict) -> str:
    native_text = page.get("text", "")
    ocr_text = page.get("ocr_text", "")

    if len(ocr_text) > len(native_text):
        return ocr_text

    return native_text


def split_into_chunks(
    text: str,
    chunk_size_words: int = 350,
    overlap_words: int = 60,
) -> list[str]:
    words = text.split()

    if not words:
        return []

    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size_words
        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        if end >= len(words):
            break

        start = end - overlap_words

    return chunks


def detect_section_heading(text: str) -> str:
    known_headings = [
        "abstract",
        "introduction",
        "results",
        "discussion",
        "methods",
        "conclusion",
        "references",
        "acknowledgements",
    ]

    text_lower = text.lower()

    for heading in known_headings:
        if re.search(rf"\b{heading}\b", text_lower):
            return heading.title()

    return "Unknown"


def create_chunks(
    extracted_document: dict,
    chunk_size_words: int = 350,
    overlap_words: int = 60,
) -> list[dict]:
    document_id = extracted_document["document_id"]
    title = extracted_document["metadata"]["title"]

    chunks = []

    for page in extracted_document["pages"]:
        page_text = normalize_text(preferred_page_text(page))

        if not page_text:
            continue

        page_chunks = split_into_chunks(
            page_text,
            chunk_size_words,
            overlap_words,
        )

        for chunk_number, chunk_text in enumerate(page_chunks, start=1):
            chunks.append(
                {
                    "chunk_id": (
                        f"{document_id}_p{page['page_number']}"
                        f"_c{chunk_number}"
                    ),
                    "document_id": document_id,
                    "paper_title": title,
                    "page_start": page["page_number"],
                    "page_end": page["page_number"],
                    "section_heading": detect_section_heading(chunk_text),
                    "text": chunk_text,
                    "word_count": len(chunk_text.split()),
                    "extraction_method": page["extraction_method"],
                    "chunking_version": "v1_page_preserving",
                }
            )

    return chunks


def save_chunks(
    extracted_document: dict,
    chunks: list[dict],
    output_path: Path,
) -> None:
    payload = {
        "document_id": extracted_document["document_id"],
        "source_file": extracted_document["source_file"],
        "chunking_config": {
            "chunk_size_words": 350,
            "overlap_words": 60,
            "version": "v1_page_preserving",
        },
        "chunks": chunks,
    }

    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )