import re
from datetime import datetime
from pathlib import Path

from .models import ResearchRecord


REPORTS_DIRECTORY = Path("reports")


def markdown_list(items: list[str]) -> str:
    if not items:
        return "- Not reported in the abstract."

    return "\n".join(f"- {item}" for item in items)


def safe_filename(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()

    if not cleaned:
        return "research_report"

    return cleaned[:60]


def build_report(
    research_question: str,
    records: list[ResearchRecord],
) -> str:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    sections = [
        "# Research Report",
        "",
        f"**Research question:** {research_question}",
        f"**Generated:** {created_at}",
        f"**Papers included:** {len(records)}",
        "",
        "## Scope and evidence policy",
        "",
        (
            "This report is based on paper metadata and available abstracts. "
            "Claims not reported in an abstract are marked as unavailable. "
            "Evidence excerpts are retained only when they match the source abstract."
        ),
        "",
        "## Paper analyses",
    ]

    for number, record in enumerate(records, start=1):
        paper = record.paper
        analysis = record.analysis

        sections.extend(
            [
                "",
                f"### {number}. {paper.paper_title}",
                "",
                f"**Authors:** {', '.join(paper.authors) or 'Unknown'}",
                f"**Year:** {paper.publication_year or 'Unknown'}",
                f"**Source:** {paper.source_url or 'Unavailable'}",
            ]
        )

        if analysis is None:
            sections.extend(
                [
                    "",
                    "No structured analysis was saved for this paper.",
                ]
            )
            continue

        sections.extend(
            [
                "",
                "#### Methodology",
                markdown_list(analysis.methodology),
                "",
                "#### Findings",
                markdown_list(analysis.findings),
                "",
                "#### Limitations",
                markdown_list(analysis.limitations),
                "",
                "#### Verified evidence excerpts",
            ]
        )

        if not analysis.evidence:
            sections.append("- No verified excerpt was retained.")
        else:
            for item in analysis.evidence:
                sections.extend(
                    [
                        f"**{item.label}**",
                        f"> {item.excerpt}",
                        f"> Source: {item.source_location}",
                        "",
                    ]
                )

    sections.extend(
        [
            "## Comparison note",
            "",
            (
                "This report presents papers side by side without inferring "
                "causation, ranking methods, or resolving disagreements. "
                "Those require full-text evidence and a dedicated synthesis step."
            ),
        ]
    )

    return "\n".join(sections)


def save_report(
    report: str,
    research_question: str,
    directory: Path = REPORTS_DIRECTORY,
) -> Path:
    directory.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{safe_filename(research_question)}.md"
    file_path = directory / filename

    file_path.write_text(report, encoding="utf-8")

    return file_path