from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = PROJECT_ROOT / "data" / "pdfs"
EXTRACTED_DIR = PROJECT_ROOT / "data" / "extracted_text"


@dataclass
class IngestionResult:
    document_id: str
    pdf_path: Path
    chunk_path: Path
    logs: list[str]


def safe_filename(filename: str) -> str:
    """
    Sanitize uploaded filename to prevent unsafe paths.
    """
    filename = Path(filename).name
    return re.sub(r"[^a-zA-Z0-9._-]", "_", filename)


def save_uploaded_pdf(uploaded_file) -> tuple[Path, str]:
    """
    Save uploaded PDF and generate a unique document ID.
    Uses SHA256 hash to identify duplicate documents.
    """
    content = uploaded_file.getvalue()

    if not content.startswith(b"%PDF"):
        raise ValueError(
            "The uploaded file does not appear to be a valid PDF."
        )

    document_id = hashlib.sha256(content).hexdigest()[:16]
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    filename = safe_filename(uploaded_file.name)
    pdf_path = PDF_DIR / f"{document_id}_{filename}"

    if not pdf_path.exists():
        pdf_path.write_bytes(content)

    return pdf_path, document_id


def run_script(
    script_name: str,
    arguments: list[str] | None = None,
    user_input: str | None = None,
) -> str:
    """
    Execute a Python script from the project root.

    Use arguments=[...] for scripts that use argparse/sys.argv.
    Use user_input="..." for scripts that wait for input().
    """

    if isinstance(arguments, str):
        arguments = [arguments]

    script_path = PROJECT_ROOT / script_name

    if not script_path.exists():
        raise FileNotFoundError(
            f"Required script not found: {script_path}"
        )

    command = [
        sys.executable,
        str(script_path),
    ]

    if arguments:
        command.extend(arguments)

    print(f"[RUN] {script_name}", flush=True)
    print(f"[CMD] {' '.join(command)}", flush=True)

    if user_input is not None:
        print(f"[STDIN] {user_input}", flush=True)

    result = subprocess.run(
        command,
        input=f"{user_input}\n" if user_input is not None else None,
        text=True,
        capture_output=True,
        cwd=PROJECT_ROOT,
    )

    output = (
        (result.stdout or "")
        + "\n"
        + (result.stderr or "")
    ).strip()

    if result.returncode != 0:
        raise RuntimeError(
            f"\nScript execution failed: {script_name}\n"
            f"Command: {' '.join(command)}\n\n"
            f"Output:\n{output}"
        )

    print(f"[DONE] {script_name}", flush=True)

    return output


def ingest_uploaded_pdf(
    uploaded_file,
    use_ocr: bool = False,
) -> IngestionResult:
    """
    Complete PDF ingestion pipeline:

    1. Save uploaded PDF.
    2. Extract native PDF text.
    3. Optionally perform selective OCR.
    4. Split extracted text into chunks.
    5. Generate embeddings and index in Chroma.
    """

    logs = []

    # --------------------------------------------------
    # STEP 1: SAVE PDF
    # --------------------------------------------------
    pdf_path, document_id = save_uploaded_pdf(uploaded_file)

    logs.append(
        f"PDF saved successfully: {pdf_path}"
    )

    # --------------------------------------------------
    # STEP 2: NATIVE PDF TEXT EXTRACTION
    # --------------------------------------------------
    logs.append("Starting native PDF text extraction...")

    extraction_output = run_script(
        "ingest_pdf.py",
        arguments=[str(pdf_path)],
    )
    logs.append(extraction_output)

    extracted_path = (
        EXTRACTED_DIR / f"{document_id}_extracted.json"
    )

    if not extracted_path.exists():
        raise FileNotFoundError(
            "PDF extraction completed, but expected output "
            f"was not created: {extracted_path}"
        )

    logs.append(
        f"Text extraction completed: {extracted_path}"
    )

    # --------------------------------------------------
    # STEP 3: OPTIONAL OCR
    # --------------------------------------------------
    source_for_chunking = extracted_path

    if use_ocr:
        logs.append("Starting selective OCR...")

        ocr_output = run_script(
            "selective_ocr.py",
            arguments=[
                str(pdf_path),
                str(extracted_path),
            ],
        )
        logs.append(ocr_output)

        ocr_path = (
            EXTRACTED_DIR
            / f"{document_id}_extracted_with_ocr.json"
        )

        if ocr_path.exists():
            source_for_chunking = ocr_path
            logs.append(
                f"OCR output selected: {ocr_path}"
            )
        else:
            logs.append(
                "OCR output not found. "
                "Continuing with native extracted text."
            )

    # --------------------------------------------------
    # STEP 4: DOCUMENT CHUNKING
    # --------------------------------------------------
    logs.append("Starting document chunking...")

    chunking_output = run_script(
        "chunk_document.py",
        user_input=str(source_for_chunking),
    )
    logs.append(chunking_output)

    chunk_path = source_for_chunking.with_name(
        f"{source_for_chunking.stem}_chunks.json"
    )

    if not chunk_path.exists():
        raise FileNotFoundError(
            "Chunking completed, but expected chunk file "
            f"was not created: {chunk_path}"
        )

    logs.append(
        f"Document chunking completed: {chunk_path}"
    )

    # --------------------------------------------------
    # STEP 5: EMBEDDING AND CHROMA INDEXING
    # --------------------------------------------------
    logs.append(
        "Starting embedding generation and Chroma indexing..."
    )

    indexing_output = run_script(
        "index_chunks.py",
        user_input=str(chunk_path),
    )
    logs.append(indexing_output)

    logs.append(
        "PDF ingestion and indexing completed successfully."
    )

    # --------------------------------------------------
    # STEP 6: RETURN RESULT
    # --------------------------------------------------
    return IngestionResult(
        document_id=document_id,
        pdf_path=pdf_path,
        chunk_path=chunk_path,
        logs=logs,
    )