import re

from .models import EvidenceItem, Paper


def extract_relevant_sentences(
    paper: Paper,
    query: str,
) -> list[EvidenceItem]:
    if not paper.abstract:
        return []

    query_terms = re.findall(r"\b[a-zA-Z]{3,}\b", query.lower())
    sentences = re.split(r"(?<=[.!?])\s+", paper.abstract)

    evidence_items = []

    for sentence in sentences:
        sentence_lower = sentence.lower()

        matching_terms = [
            term
            for term in query_terms
            if term in sentence_lower
        ]

        if matching_terms:
            evidence_items.append(
                EvidenceItem(
                    label=f"Matches: {', '.join(matching_terms)}",
                    excerpt=sentence.strip(),
                    source_location="Abstract",
                )
            )

    return evidence_items