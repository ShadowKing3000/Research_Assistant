from src.research_assistant.openalex import search_openalex


papers = search_openalex("reinforcement learning robotics", limit=3)

for paper in papers:
    print(f"\nTitle: {paper.paper_title}")
    print(f"Authors: {', '.join(paper.authors)}")
    print(f"Year: {paper.publication_year}")
    print(f"Source: {paper.source_url}")