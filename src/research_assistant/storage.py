import json
import re
from dataclasses import asdict
from pathlib import Path

from .models import EvidenceItem, Paper, PaperAnalysis, ResearchRecord


DATA_DIRECTORY = Path("data")


def safe_filename(title: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", title).strip("_").lower()

    if not cleaned:
        return "untitled_paper"

    return cleaned[:80]


def save_record(
    record: ResearchRecord,
    directory: Path = DATA_DIRECTORY,
) -> Path:
    directory.mkdir(parents=True, exist_ok=True)

    base_name = safe_filename(record.paper.paper_title)
    file_path = directory / f"{base_name}.json"
    counter = 2

    while file_path.exists():
        file_path = directory / f"{base_name}_{counter}.json"
        counter += 1

    file_path.write_text(
        json.dumps(asdict(record), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return file_path


def record_from_dict(data: dict) -> ResearchRecord:
    paper = Paper(**data["paper"])

    analysis_data = data.get("analysis")

    if analysis_data is None:
        return ResearchRecord(paper=paper)

    evidence = [
        EvidenceItem(**item)
        for item in analysis_data.get("evidence", [])
    ]

    analysis = PaperAnalysis(
        methodology=analysis_data.get("methodology", []),
        findings=analysis_data.get("findings", []),
        limitations=analysis_data.get("limitations", []),
        evidence=evidence,
    )

    return ResearchRecord(
        paper=paper,
        analysis=analysis,
    )


def load_record(file_path: Path) -> ResearchRecord:
    data = json.loads(file_path.read_text(encoding="utf-8"))
    return record_from_dict(data)


def list_records(
    directory: Path = DATA_DIRECTORY,
) -> list[ResearchRecord]:
    if not directory.exists():
        return []

    return [
        load_record(file_path)
        for file_path in sorted(directory.glob("*.json"))
    ]