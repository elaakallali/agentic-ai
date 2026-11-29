
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.investor_need_retriever import (
    InvestorNeedRetriever
)

retriever = InvestorNeedRetriever()

print("=== DALILA INVESTOR NEED RETRIEVER TEST ===")

try:
    language = input(
        "Enter language (fr, ar, etc.) or leave empty for all: "
    )

    needs = retriever.get_investor_needs(
        language=language or None,
        limit=50
    )

    print(f"\nInvestor needs retrieved: {len(needs)}")

    for index, need in enumerate(needs, start=1):
        print(f"\n--- Investor Need {index} ---")
        print(f"Record ID: {need['record_id']}")
        print(f"Questions: {need['number_of_questions']}")
        print(f"Requested area: {need['requested_area']}")
        print(f"Budget: {need['requested_budget']}")
        print(f"Language: {need['language']}")
        print(f"Analysis date: {need['analysis_date']}")
        print(f"Analysis count: {need['analysis_count']}")
        print(f"Last activity: {need['last_activity']}")

    if needs:
        print("\nSUCCESS: Investor need retrieval works.")
    else:
        print("\nNo investor needs found.")

except Exception as error:
    print("\nINVESTOR NEED RETRIEVAL FAILED:")
    print(error)

finally:
    retriever.close()
