import hashlib
import json
from pathlib import Path

import pymupdf


EXTRACTED_TEXT_DIRECTORY = Path("data/extracted_text")


def calculate_file_hash(file_path: Path) -> str:
    hasher = hashlib.sha256()

    with file_path.open("rb") as pdf_file:
        while chunk := pdf_file.read(8192):
            hasher.update(chunk)

    return hasher.hexdigest()


def extract_pdf(pdf_path: Path) -> dict:
    file_hash = calculate_file_hash(pdf_path)
    document_id = file_hash[:16]

    with pymupdf.open(pdf_path) as document:
        pages = []

        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text", sort=True).strip()

            extraction_method = "native_text"

            if len(text) < 50:
                extraction_method = "needs_ocr_review"

            pages.append(
                {
                    "page_number": page_number,
                    "text": text,
                    "character_count": len(text),
                    "extraction_method": extraction_method,
                }
            )

        metadata = document.metadata or {}

        return {
            "document_id": document_id,
            "source_file": pdf_path.name,
            "file_hash_sha256": file_hash,
            "page_count": document.page_count,
            "metadata": {
                "title": metadata.get("title") or pdf_path.stem,
                "author": metadata.get("author") or None,
                "creation_date": metadata.get("creationDate") or None,
            },
            "pages": pages,
        }


def save_extracted_document(
    document_data: dict,
    output_directory: Path = EXTRACTED_TEXT_DIRECTORY,
) -> Path:
    output_directory.mkdir(parents=True, exist_ok=True)

    output_path = (
        output_directory
        / f"{document_data['document_id']}_extracted.json"
    )

    if output_path.exists():
        raise FileExistsError(
            f"{output_path} already exists. "
            "This PDF may already have been ingested."
        )

    output_path.write_text(
        json.dumps(document_data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return output_path