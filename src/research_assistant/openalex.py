import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .models import Paper


def rebuild_abstract(inverted_index: dict[str, list[int]] | None) -> str | None:
    if not inverted_index:
        return None

    words_by_position = {}

    for word, positions in inverted_index.items():
        for position in positions:
            words_by_position[position] = word

    return " ".join(
        words_by_position[position]
        for position in sorted(words_by_position)
    )


def search_openalex(query: str, limit: int = 5) -> list[Paper]:
    parameters = urlencode(
        {
            "search": query,
            "per-page": limit,
        }
    )

    url = f"https://api.openalex.org/works?{parameters}"
    request = Request(
        url,
        headers={"User-Agent": "ResearchAssistantLearningProject/0.1"},
    )

    with urlopen(request, timeout=20) as response:
        data = json.load(response)

    papers = []

    for work in data["results"]:
        authors = [
            authorship["author"]["display_name"]
            for authorship in work.get("authorships", [])
            if authorship.get("author")
        ]

        papers.append(
            Paper(
                paper_title=work["title"],
                authors=authors,
                publication_year=work.get("publication_year"),
                abstract=rebuild_abstract(work.get("abstract_inverted_index")),
                source_url=work.get("doi") or work.get("id"),
            )
        )

    return papers