import json
from datetime import datetime
from pathlib import Path

from src.research_assistant.vision import (
    VisionError,
    describe_visual_page,
)


OUTPUT_DIRECTORY = Path("data/image_metadata")


def main():
    image_path = Path(
        input("Path to retrieved page image: ").strip()
    )

    if not image_path.exists():
        print("Image file not found.")
        return

    paper_title = input("Paper title: ").strip()
    page_number = input("PDF page number: ").strip()
    question = input("Research question: ").strip()

    if not question:
        print("A research question is required.")
        return

    try:
        description = describe_visual_page(
            image_path,
            question,
        )
    except VisionError as error:
        print(error)
        return

    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIRECTORY / (
        f"{image_path.parent.name}_{image_path.stem}_description.json"
    )

    record = {
        "document_id": image_path.parent.name,
        "image_id": (
            f"{image_path.parent.name}_{image_path.stem}"
        ),
        "paper_title": paper_title,
        "page_number": int(page_number),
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

    print("\nVisual description:")
    print(description)
    print(f"\nSaved to: {output_path}")


if __name__ == "__main__":
    main()