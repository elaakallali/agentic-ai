
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.semantic.semantic_search import DalilaSemanticSearch

search_engine = DalilaSemanticSearch()

print("=== DALILA SEMANTIC SEARCH TEST ===")

try:
    question = input("\nEnter your question: ")

    results = search_engine.search(
        question=question,
        top_k=85,
        threshold=0.35
    )

    print(f"\nRelevant entries found: {len(results)}")

    for index, result in enumerate(results, start=1):
        print(f"\n--- Result {index} ---")
        print(f"ID: {result['id']}")
        print(f"Question: {result['question']}")
        print(f"Answer: {result['answer']}")
        print(f"Language: {result['language']}")
        print(f"Similarity: {result['similarity']:.4f}")

    if results:
        print("\nSUCCESS: Semantic search works.")
    else:
        print("\nNo entries passed the similarity threshold.")

except Exception as error:
    print("\nSEMANTIC SEARCH FAILED:")
    print(error)
