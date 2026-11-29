
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.commodity_retriever import CommodityRetriever

retriever = CommodityRetriever()

print("=== DALILA COMMODITY RETRIEVER TEST ===")

try:
    zone_code = input("Enter industrial zone code: ")

    commodities = retriever.get_commodities_by_zone(zone_code)

    print(f"\nCommodities retrieved: {len(commodities)}")

    for index, item in enumerate(commodities, start=1):
        print(f"\n--- Commodity {index} ---")
        print(f"Record ID: {item['record_id']}")
        print(f"Code: {item['commodity_code']}")
        print(f"French name: {item['name_fr']}")
        print(f"Arabic name: {item['name_ar']}")
        print(f"Distance: {item['distance']}")
        print(f"Distance unit: {item['distance_unit']}")
        print(f"Display value: {item['display_value']}")

    if commodities:
        print("\nSUCCESS: Commodity retrieval works.")
    else:
        print("\nNo commodities found for this zone.")

except Exception as error:
    print("\nCOMMODITY RETRIEVAL FAILED:")
    print(error)

finally:
    retriever.close()
