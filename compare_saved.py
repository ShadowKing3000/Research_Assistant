from src.research_assistant.compare import compare_records
from src.research_assistant.storage import list_records


records = list_records()

print(compare_records(records))