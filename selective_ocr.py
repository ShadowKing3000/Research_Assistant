import argparse
import json
from pathlib import Path

import pymupdf


def pages_needing_ocr(document_data: dict, minimum_characters: int) -> list[dict]:
    return [
        page
        for page in document_data["pages"]
        if page["character_count"] < minimum_characters
    ]


def add_ocr_text(
    pdf_path: Path,
    document_data: dict,
    minimum_characters: int,
) -> dict:
    flagged_pages = pages_needing_ocr(
        document_data,
        minimum_characters,
    )

    if not flagged_pages:
        return document_data

    with pymupdf.open(pdf_path) as pdf_document:
        for page_record in flagged_pages:
            page_index = page_record["page_number"] - 1
            page = pdf_document[page_index]

            try:
                text_page = page.get_textpage_ocr(
                    language="eng",
                    dpi=300,
                    full=True,
                )

                ocr_text = page.get_text(
                    "text",
                    textpage=text_page,
                ).strip()

                page_record["ocr_text"] = ocr_text
                page_record["ocr_character_count"] = len(ocr_text)
                page_record["extraction_method"] = "native_text_plus_ocr"

            except RuntimeError as error:
                page_record["ocr_error"] = str(error)
                page_record["extraction_method"] = "ocr_failed"

    return document_data


def main():
    parser = argparse.ArgumentParser(
        description="Add OCR text to sparse PDF pages."
    )

    parser.add_argument("pdf_path", type=Path)
    parser.add_argument("extraction_path", type=Path)

    parser.add_argument(
        "--min-chars",
        type=int,
        default=300,
        help="Pages below this character count receive OCR.",
    )

    arguments = parser.parse_args()

    document_data = json.loads(
        arguments.extraction_path.read_text(encoding="utf-8")
    )

    updated_data = add_ocr_text(
        arguments.pdf_path,
        document_data,
        arguments.min_chars,
    )

    output_path = arguments.extraction_path.with_name(
        f"{arguments.extraction_path.stem}_with_ocr.json"
    )

    output_path.write_text(
        json.dumps(updated_data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Saved OCR-enhanced extraction: {output_path}")

    for page in updated_data["pages"]:
        if page.get("ocr_text"):
            print(
                f"Page {page['page_number']}: "
                f"{page['ocr_character_count']} OCR characters"
            )


if __name__ == "__main__":
    main()