from .models import Paper


def search_papers(papers: list[Paper], query: str) -> list[Paper]:
    query = query.lower()
    matches = []

    for paper in papers:
        searchable_text = " ".join(
            [
                paper.paper_title,
                paper.domain or "",
                paper.abstract or "",
                " ".join(paper.methods),
            ]
        ).lower()

        if query in searchable_text:
            matches.append(paper)

    return matches