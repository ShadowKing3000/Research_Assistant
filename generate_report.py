from src.research_assistant.report import build_report, save_report
from src.research_assistant.storage import list_records


def main():
    records = list_records()

    if not records:
        print("No saved research records found.")
        return

    research_question = input("Research question for this report: ").strip()

    if not research_question:
        print("Please enter a research question.")
        return

    report = build_report(research_question, records)
    saved_path = save_report(report, research_question)

    print(f"Report saved to: {saved_path}")


if __name__ == "__main__":
    main()