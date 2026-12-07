from pathlib import Path

import pymupdf


PAGE_IMAGES_DIRECTORY = Path("data/page_images")


def render_pdf_pages(
    pdf_path: Path,
    document_id: str,
    dpi: int = 160,
) -> list[dict]:
    output_directory = PAGE_IMAGES_DIRECTORY / document_id
    output_directory.mkdir(parents=True, exist_ok=True)

    scale = dpi / 72
    matrix = pymupdf.Matrix(scale, scale)

    page_images = []

    with pymupdf.open(pdf_path) as document:
        for page_number, page in enumerate(document, start=1):
            output_path = output_directory / f"page_{page_number:03}.png"

            pixmap = page.get_pixmap(
                matrix=matrix,
                alpha=False,
            )

            pixmap.save(str(output_path))

            page_images.append(
                {
                    "image_id": f"{document_id}_page_{page_number:03}",
                    "document_id": document_id,
                    "page_number": page_number,
                    "image_path": str(output_path),
                    "dpi": dpi,
                }
            )

    return page_images