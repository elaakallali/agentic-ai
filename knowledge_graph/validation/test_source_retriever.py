
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.source_retriever import SourceRetriever

retriever = SourceRetriever()

print("=== DALILA SOURCE RETRIEVER TEST ===")

try:
    search_term = input("Enter a search term (or leave empty for all): ")
    source_type = input("Enter source type (or leave empty): ")

    sources = retriever.search_sources(
        search_term=search_term or None,
        source_type=source_type or None,
        limit=20
    )

    print(f"\nSources retrieved: {len(sources)}")

    for index, source in enumerate(sources, start=1):
        print(f"\n--- Source {index} ---")
        print(f"Record ID: {source['record_id']}")
        print(f"Type: {source['type']}")
        print(f"Title: {source['title']}")
        print(f"URL: {source['url']}")

        content = source["content"] or ""
        print(f"Content: {content[:300]}")

    if sources:
        print("\nSUCCESS: Source retrieval works.")
    else:
        print("\nNo matching sources found.")

except Exception as error:
    print("\nSOURCE RETRIEVAL FAILED:")
    print(error)

finally:
    retriever.close()
