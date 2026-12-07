from urllib.error import HTTPError, URLError
from src.research_assistant.extract import extract_relevant_sentences
from src.research_assistant.models import Paper
from src.research_assistant.openalex import search_openalex


def display_results(papers: list[Paper]) -> None:
    print(f"\nFound {len(papers)} paper(s):\n")

    for number, paper in enumerate(papers, start=1):
        authors = ", ".join(paper.authors[:3]) or "Unknown authors"
        year = paper.publication_year or "Unknown year"

        print(f"{number}. {paper.paper_title}")
        print(f"   {authors} ({year})")


def choose_paper(papers: list[Paper]) -> Paper | None:
    choice = input("\nEnter a paper number to inspect, or q to quit: ").strip()

    if choice.lower() == "q":
        return None

    try:
        number = int(choice)
    except ValueError:
        print("Please enter a valid number.")
        return None

    if number < 1 or number > len(papers):
        print("That number is outside the results list.")
        return None

    return papers[number - 1]


def display_paper(paper: Paper) -> None:
    print("\n" + "=" * 60)
    print(f"Title: {paper.paper_title}")
    print(f"Authors: {', '.join(paper.authors) or 'Unknown'}")
    print(f"Year: {paper.publication_year or 'Unknown'}")
    print(f"Source: {paper.source_url or 'Unavailable'}")
    print("\nAbstract:")

    if paper.abstract:
        print(paper.abstract)
    else:
        print("No abstract was available from this source.")


def main():
    print("Research Assistant")
    print("-" * 18)

    query = input("What topic should I search for? ").strip()

    if not query:
        print("Please enter a research topic.")
        return

    try:
        papers = search_openalex(query, limit=5)
    except HTTPError as error:
        print(f"The paper service returned an HTTP error: {error.code}")
        return
    except URLError:
        print("Could not connect to OpenAlex. Check your internet connection.")
        return

    if not papers:
        print("No papers found.")
        return

    display_results(papers)

    selected_paper = choose_paper(papers)

    if selected_paper:
        display_paper(selected_paper)

        evidence_items = extract_relevant_sentences(
            selected_paper,
            query,
        )

        print("\nRelevant evidence from the abstract:")

        if not evidence_items:
            print("No matching evidence was found.")
            return

        for item in evidence_items:
            print(f"\n[{item.label}]")
            print(item.excerpt)
            print(f"Source: {item.source_location}")


if __name__ == "__main__":
    main()