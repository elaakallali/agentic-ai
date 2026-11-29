
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.zone_retriever import ZoneRetriever

retriever = ZoneRetriever()

print("=== DALILA ZONE RETRIEVER TEST ===")

try:
    search_term = input("Enter a zone name or code: ")

    results = retriever.search_zones(search_term)

    print(f"\nZones found: {len(results)}")

    for index, zone in enumerate(results, start=1):
        print(f"\n--- Result {index} ---")
        print(f"Code: {zone['code']}")
        print(f"French name: {zone['name_fr']}")
        print(f"Arabic name: {zone['name_ar']}")
        print(f"Governorate code: {zone['governorate_code']}")
        print(f"Total area: {zone['total_area']}")
        print(f"Developed area: {zone['developed_area']}")

    if results:
        print("\nSUCCESS: Zone retrieval works.")
    else:
        print("\nNo matching zones found.")

except Exception as error:
    print("\nZONE RETRIEVAL FAILED:")
    print(error)

finally:
    retriever.close()
