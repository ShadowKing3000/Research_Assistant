from .models import ResearchRecord


def format_items(items: list[str]) -> str:
    if not items:
        return "Not reported"

    return "\n".join(f"- {item}" for item in items)


def compare_records(records: list[ResearchRecord]) -> str:
    if len(records) < 2:
        return "Save at least two analyzed papers before comparing them."

    sections = [
        "PAPER COMPARISON",
        "=" * 60,
    ]

    for number, record in enumerate(records, start=1):
        paper = record.paper
        analysis = record.analysis

        sections.append(f"\n{number}. {paper.paper_title}")
        sections.append(f"Authors: {', '.join(paper.authors) or 'Unknown'}")
        sections.append(f"Year: {paper.publication_year or 'Unknown'}")
        sections.append(f"Source: {paper.source_url or 'Unavailable'}")

        if analysis is None:
            sections.append("Analysis: Not available")
            continue

        sections.append("\nMethodology:")
        sections.append(format_items(analysis.methodology))

        sections.append("\nFindings:")
        sections.append(format_items(analysis.findings))

        sections.append("\nLimitations:")
        sections.append(format_items(analysis.limitations))

        sections.append(
            f"\nVerified evidence excerpts: {len(analysis.evidence)}"
        )

    return "\n".join(sections)