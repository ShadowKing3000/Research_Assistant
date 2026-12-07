from __future__ import annotations
import hashlib, re, subprocess, sys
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
    return re.sub(r"[^a-zA-Z0-9._-]", "_", Path(filename).name)


def save_uploaded_pdf(uploaded_file) -> tuple[Path, str]:
    content = uploaded_file.getvalue()
    if not content.startswith(b"%PDF"): raise ValueError("Invalid PDF.")
    document_id = hashlib.sha256(content).hexdigest()[:16]
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = PDF_DIR / f"{document_id}_{safe_filename(uploaded_file.name)}"
    if not pdf_path.exists(): pdf_path.write_bytes(content)
    return pdf_path, document_id


def run_script(script_name: str, arguments: list[str] | None = None, user_input: str | None = None) -> str:
    command = [sys.executable, str(PROJECT_ROOT / script_name)]
    if arguments: command.extend(arguments)
    result = subprocess.run(command, input=f"{user_input}\n" if user_input else None, text=True, capture_output=True,
                            cwd=PROJECT_ROOT)
    output = (result.stdout or "") + "\n" + (result.stderr or "")
    if result.returncode != 0: raise RuntimeError(f"{script_name} failed:\n{output}")
    return output.strip()


def ingest_uploaded_pdf(uploaded_file, use_ocr: bool = False) -> IngestionResult:
    logs = []
    pdf_path, document_id = save_uploaded_pdf(uploaded_file)
    logs.append(f"PDF saved: {pdf_path}")

    logs.append("Extracting text...")
    logs.append(run_script("ingest_pdf.py", arguments=[str(pdf_path)]))
    extracted_path = EXTRACTED_DIR / f"{document_id}_extracted.json"
    if not extracted_path.exists(): raise FileNotFoundError("Extraction failed.")

    source_for_chunking = extracted_path
    if use_ocr:
        logs.append("Running OCR...")
        logs.append(run_script("selective_ocr.py", arguments=[str(pdf_path), str(extracted_path)]))
        ocr_path = EXTRACTED_DIR / f"{document_id}_extracted_with_ocr.json"
        if ocr_path.exists(): source_for_chunking = ocr_path

    logs.append("Chunking...")
    logs.append(run_script("chunk_document.py", user_input=str(source_for_chunking)))
    chunk_path = source_for_chunking.with_name(f"{source_for_chunking.stem}_chunks.json")
    if not chunk_path.exists(): raise FileNotFoundError("Chunking failed.")

    logs.append("Indexing...")
    logs.append(run_script("index_chunks.py", user_input=str(chunk_path)))

    return IngestionResult(document_id=document_id, pdf_path=pdf_path, chunk_path=chunk_path, logs=logs)