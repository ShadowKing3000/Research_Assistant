from src.research_assistant.vector_store import get_collection


collection = get_collection()

results = collection.get(include=["metadatas"])

documents = {}

for metadata in results["metadatas"]:
    documents[metadata["document_id"]] = metadata["paper_title"]

for document_id, title in documents.items():
    print(f"{document_id} | {title}")