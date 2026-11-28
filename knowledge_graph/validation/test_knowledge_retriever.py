
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.knowledge_retriever import KnowledgeRetriever

retriever = KnowledgeRetriever()

print("=== DALILA KNOWLEDGE RETRIEVER TEST ===")

try:
    term = input("Enter a search term (or leave empty for all): ")
    language = input("Enter language (fr, ar, etc.) or leave empty: ")

    results = retriever.search_knowledge(
        search_term=term or None,
        language=language or None,
        limit=20
    )

    print(f"\nKnowledge entries retrieved: {len(results)}")

    for index, entry in enumerate(results, start=1):
        print(f"\n--- Entry {index} ---")
        print(f"ID: {entry['id']}")
        print(f"Question: {entry['question']}")
        print(f"Answer: {entry['answer']}")
        print(f"Language: {entry['language']}")
        print(f"Keywords: {entry['keywords']}")
        print(f"Direct answer: {entry['direct_answer']}")
        print(f"Usage count: {entry['usage_count']}")

    if results:
        print("\nSUCCESS: Knowledge retrieval works.")
    else:
        print("\nNo matching knowledge entries found.")

except Exception as error:
    print("\nKNOWLEDGE RETRIEVAL FAILED:")
    print(error)

finally:
    retriever.close()
