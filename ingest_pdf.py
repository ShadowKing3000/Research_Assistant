import argparse
from pathlib import Path

from src.research_assistant.pdf_ingest import (
    extract_pdf,
    save_extracted_document,
)


def main():
    parser = argparse.ArgumentParser(
        description="Extract page-preserving text from a research PDF."
    )
    parser.add_argument(
        "pdf_path",
        type=Path,
        help="Path to the PDF file to ingest.",
    )

    arguments = parser.parse_args()
    pdf_path = arguments.pdf_path

    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}")
        return

    if pdf_path.suffix.lower() != ".pdf":
        print("Please provide a PDF file.")
        return

    try:
        document_data = extract_pdf(pdf_path)
        output_path = save_extracted_document(document_data)
    except FileExistsError as error:
        print(error)
        return
    except Exception as error:
        print(f"Could not ingest PDF: {error}")
        return

    print("PDF ingested successfully.")
    print(f"Document ID: {document_data['document_id']}")
    print(f"Pages: {document_data['page_count']}")
    print(f"Saved extraction: {output_path}")

    pages_needing_review = [
        page
        for page in document_data["pages"]
        if page["extraction_method"] == "needs_ocr_review"
    ]

    if pages_needing_review:
        page_numbers = [
            str(page["page_number"])
            for page in pages_needing_review
        ]
        print(
            "OCR review may be needed for pages: "
            + ", ".join(page_numbers)
        )


if __name__ == "__main__":
    main()