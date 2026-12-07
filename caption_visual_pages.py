import argparse
import json
from datetime import datetime
from pathlib import Path

from src.research_assistant.vision import (
    VisionError,
    describe_visual_page,
)


PAGE_IMAGES_DIRECTORY = Path("data/page_images")
DESCRIPTIONS_DIRECTORY = Path("data/image_metadata")


def pages_needing_visual_description(
    extracted_document: dict,
    minimum_characters: int,
) -> list[dict]:
    return [
        page
        for page in extracted_document["pages"]
        if page["character_count"] < minimum_characters
        or page["extraction_method"] != "native_text"
    ]


def main():
    parser = argparse.ArgumentParser(
        description="Create local vision descriptions for sparse PDF pages."
    )

    parser.add_argument(
        "extraction_path",
        type=Path,
        help="Path to OCR-enhanced extracted JSON.",
    )

    parser.add_argument(
        "--min-chars",
        type=int,
        default=300,
        help="Pages below this character count are described.",
    )

    arguments = parser.parse_args()

    if not arguments.extraction_path.exists():
        print("Extraction JSON was not found.")
        return

    extracted_document = json.loads(
        arguments.extraction_path.read_text(encoding="utf-8")
    )

    document_id = extracted_document["document_id"]
    paper_title = extracted_document["metadata"]["title"]

    question = input(
        "What should the visual descriptions focus on? "
    ).strip()

    if not question:
        question = (
            "Describe tables, graphs, diagrams, captions, "
            "visible labels, and legible numeric values."
        )

    pages = pages_needing_visual_description(
        extracted_document,
        arguments.min_chars,
    )

    if not pages:
        print("No pages need visual descriptions.")
        return

    DESCRIPTIONS_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    print(f"Describing {len(pages)} visual-heavy page(s).")

    for page in pages:
        page_number = page["page_number"]

        image_path = (
            PAGE_IMAGES_DIRECTORY
            / document_id
            / f"page_{page_number:03}.png"
        )

        output_path = (
            DESCRIPTIONS_DIRECTORY
            / f"{document_id}_page_{page_number:03}_description.json"
        )

        if output_path.exists():
            print(f"Skipping page {page_number}; already described.")
            continue

        if not image_path.exists():
            print(
                f"Skipping page {page_number}; "
                "rendered page image was not found."
            )
            continue

        try:
            description = describe_visual_page(
                image_path,
                question,
            )
        except VisionError as error:
            print(f"Page {page_number} failed: {error}")
            continue

        record = {
            "document_id": document_id,
            "image_id": f"{document_id}_page_{page_number:03}",
            "paper_title": paper_title,
            "page_number": page_number,
            "image_path": str(image_path),
            "content_type": "vision_description",
            "source_type": "model_description_of_rendered_page",
            "research_question": question,
            "vision_model": "gemma4",
            "created_at": datetime.now().isoformat(),
            "description": description,
        }

        output_path.write_text(
            json.dumps(record, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        print(f"Saved description for page {page_number}.")

    print("Visual captioning complete.")


if __name__ == "__main__":
    main()