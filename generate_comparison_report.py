from datetime import datetime
from pathlib import Path

from compare_rag import compare


REPORTS_DIRECTORY = Path("reports")


def bullet_list(items: list[str]) -> str:
    if not items:
        return "- No supported evidence found."

    return "\n".join(f"- {item}" for item in items)


def main():
    question = input("Comparison question: ").strip()

    raw_ids = input(
        "Document IDs, separated by commas: "
    ).strip()

    document_ids = [
        item.strip()
        for item in raw_ids.split(",")
        if item.strip()
    ]

    if len(document_ids) < 2:
        print("Enter at least two document IDs.")
        return

    result, evidence = compare(question, document_ids)

    REPORTS_DIRECTORY.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = REPORTS_DIRECTORY / (
        f"{timestamp}_comparison_report.md"
    )

    sources = []

    for number, item in enumerate(evidence, start=1):
        sources.append(
            f"- **[E{number}]** {item['paper_title']}, "
            f"page {item['page_start']} "
            f"({item['content_type']})"
        )

    report = f"""# Research Comparison Report

**Question:** {question}

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M")}

## Comparison

{result["comparison"]}

## Agreements

{bullet_list(result["agreements"])}

## Differences

{bullet_list(result["differences"])}

## Limitations and uncertainty

{bullet_list(result["limitations"])}

## Retrieved evidence sources

{chr(10).join(sources)}

## Evidence policy

This report is based only on retrieved chunks. Citation labels such
as `[E1]` refer to the retrieved paper/page entries above. Visual
descriptions are model-generated and must be checked against the
original PDF page.
"""

    output_path.write_text(report, encoding="utf-8")

    print(f"Report saved to: {output_path}")


if __name__ == "__main__":
    main()